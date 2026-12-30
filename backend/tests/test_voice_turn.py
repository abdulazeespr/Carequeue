"""Spoken turns with a scripted model: no LiveKit and no speech."""

import asyncio

from langchain_core.messages import AIMessage, SystemMessage

from app.api.chat import get_graph
from app.infrastructure.chat_threads import current_thread
from app.infrastructure.config import settings
from app.infrastructure.turn_lock import turn_lock
from app.main import app
from app.voice import turn
from tests.conftest import Session
from tests.test_booking import session_id  # noqa: F401
from tests.test_chat import bookings, calls, model, say  # noqa: F401


def patient(client) -> int:
    return client.get("/auth/me").json()["id"]


def speak(user_id: int, text: str) -> str:
    async def collect():
        graph = app.dependency_overrides[get_graph]()
        return "".join([words async for words in turn.reply(graph, user_id, text, Session)])

    return asyncio.run(collect())


def test_voice_and_typed_chat_share_one_conversation(client, model, session_id):
    model.replies += [AIMessage("Hello."), AIMessage("Dr. Meera.")]
    say(client, "typed hello")
    assert speak(patient(client), "who is free?") == "Dr. Meera."
    history = client.get("/chat/history").json()["messages"]
    assert [m["text"] for m in history] == ["typed hello", "Hello.", "who is free?", "Dr. Meera."]
    [prompt] = [m for m in model.seen[-1] if isinstance(m, SystemMessage)]
    assert "voice call" in prompt.content


def test_a_spoken_booking_waits_for_the_button(client, model, session_id):
    model.replies.append(calls(("book_appointment", {"session_id": session_id})))
    user_id = patient(client)
    assert turn.PRESS_BUTTON in speak(user_id, "book it")
    # Saying yes does not run the agent or save anything.
    assert speak(user_id, "yes, confirm") == turn.PRESS_BUTTON
    assert bookings(client) == []
    assert client.get("/chat/history").json()["confirm"]["action"] == "book"


def tap(user_id: int, card_id: str, approved: bool = True) -> str:
    async def collect():
        graph = app.dependency_overrides[get_graph]()
        words = turn.answer(graph, user_id, card_id, approved, Session)
        return "".join([piece async for piece in words])

    return asyncio.run(collect())


def waiting_card(client) -> dict:
    return client.get("/chat/history").json()["confirm"]


def test_a_tap_books_and_the_result_is_spoken(client, model, session_id):
    model.replies.append(calls(("book_appointment", {"session_id": session_id})))
    user_id = patient(client)
    speak(user_id, "book it")
    card = waiting_card(client)
    model.replies.append(AIMessage("See you there."))
    said = tap(user_id, card["id"])
    assert "Booked. Token 1" in said and said.endswith("See you there.")
    assert [b["token_number"] for b in bookings(client)] == [1]
    assert tap(user_id, card["id"]) == turn.NO_LONGER_WAITING


def test_an_old_card_cannot_approve_a_newer_request(client, model, session_id):
    book = calls(("book_appointment", {"session_id": session_id}))
    user_id = patient(client)
    model.replies.append(book)
    speak(user_id, "book it")
    assert tap(user_id, "old-card") == turn.NO_LONGER_WAITING
    assert bookings(client) == [] and waiting_card(client)
    model.replies.append(AIMessage("Okay."))
    assert tap(user_id, waiting_card(client)["id"], approved=False) == "Okay."
    assert bookings(client) == [] and waiting_card(client) is None


def test_a_booking_can_be_cancelled_by_voice(client, model, session_id):
    user_id = patient(client)
    model.replies.append(calls(("book_appointment", {"session_id": session_id})))
    speak(user_id, "book it")
    model.replies.append(AIMessage("Done."))
    tap(user_id, waiting_card(client)["id"])
    [mine] = bookings(client)
    model.replies.append(calls(("cancel_appointment", {"appointment_id": mine["id"]})))
    speak(user_id, "cancel it")
    model.replies.append(AIMessage("Done."))
    assert "Cancelled your booking" in tap(user_id, waiting_card(client)["id"])
    assert bookings(client)[0]["status"] == "cancelled"


def test_voice_and_typed_messages_share_one_limit(client, model, session_id, monkeypatch):
    monkeypatch.setattr(settings, "chat_messages_per_minute", 2)
    model.replies += [AIMessage("one"), AIMessage("two")]
    say(client)
    user_id = patient(client)
    assert speak(user_id, "again") == "two"
    assert "Too many messages" in speak(user_id, "and again")
    assert client.post("/chat", json={"message": "typed"}).status_code == 429


def test_voice_and_typed_turns_do_not_run_together(client, model, session_id, monkeypatch):
    monkeypatch.setattr(turn, "LOCK_WAIT_SECONDS", 0)
    user_id = patient(client)

    async def while_held():
        async with Session() as db:
            thread_id = await current_thread(db, user_id)
        async with turn_lock(thread_id) as held:
            assert held
            typed = await asyncio.to_thread(client.post, "/chat", json={"message": "hi"})
            spoken = await asyncio.to_thread(speak, user_id, "hi")
        return typed, spoken

    typed, spoken = asyncio.run(while_held())
    assert typed.status_code == 409
    assert spoken == turn.BUSY
    model.replies.append(AIMessage("Free again."))
    assert speak(user_id, "hi") == "Free again."
