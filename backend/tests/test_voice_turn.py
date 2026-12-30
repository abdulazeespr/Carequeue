"""Spoken turns with a scripted model: no LiveKit and no speech."""

import asyncio

from langchain_core.messages import AIMessage, SystemMessage

from app.api.chat import get_graph
from app.infrastructure.chat_threads import current_thread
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
