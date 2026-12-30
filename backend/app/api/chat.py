import json
from collections.abc import AsyncIterator

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent import conversation
from app.api.deps import require_patient
from app.api.schemas import ChatIn, ConfirmIn
from app.domain.entities import User
from app.infrastructure.chat_threads import current_thread, new_thread, run_config
from app.infrastructure.database import get_db_session, get_session_factory
from app.infrastructure.turn_lock import turn_lock
from app.infrastructure.usage import count_message

router = APIRouter(prefix="/chat", tags=["chat"])

def get_graph(request: Request):
    graph = getattr(request.app.state, "graph", None)
    if graph is None:
        raise HTTPException(503, "The chat assistant is not set up. Add GOOGLE_API_KEY.")
    return graph


async def chat_config(
    user: User = Depends(require_patient),
    db: AsyncSession = Depends(get_db_session),
    session_factory=Depends(get_session_factory),
) -> dict:
    return run_config(await current_thread(db, user.id), user.id, session_factory)


async def turn(config: dict = Depends(chat_config)):
    """Holds the conversation until the reply has been streamed."""
    async with turn_lock(config["configurable"]["thread_id"]) as held:
        if not held:
            raise HTTPException(409, "Please wait for the current reply")
        yield config


def stream(events: AsyncIterator[dict]) -> StreamingResponse:
    async def body():
        async for event in events:
            yield f"data: {json.dumps(event)}\n\n"

    return StreamingResponse(
        body(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no"},
    )


@router.post("")
async def send(body: ChatIn, config: dict = Depends(turn), graph=Depends(get_graph)):
    if await conversation.pending_confirmation(graph, config):
        raise HTTPException(409, "Please press Confirm or No first")
    values = config["configurable"]
    if refused := await count_message(values["session_factory"], values["user_id"]):
        raise HTTPException(429, refused)
    return stream(conversation.send(graph, config, body.message))


@router.post("/confirm")
async def confirm(body: ConfirmIn, config: dict = Depends(turn), graph=Depends(get_graph)):
    waiting = await conversation.pending_confirmation(graph, config)
    # The id stops an old card from approving a newer request.
    if not waiting or waiting["id"] != body.id:
        raise HTTPException(409, "This request is no longer waiting")
    return stream(conversation.answer(graph, config, body.approved))


@router.get("/history")
async def history(config: dict = Depends(chat_config), graph=Depends(get_graph)) -> dict:
    return {
        "messages": await conversation.history(graph, config),
        "confirm": await conversation.pending_confirmation(graph, config),
    }


@router.post("/new", status_code=204)
async def new_chat(
    user: User = Depends(require_patient), db: AsyncSession = Depends(get_db_session)
) -> None:
    await new_thread(db, user.id)
