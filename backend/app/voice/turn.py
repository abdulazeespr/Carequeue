"""One spoken turn: the same agent, conversation and booking rules as typed chat."""

import logging
from collections.abc import AsyncIterator

from fastapi import HTTPException

from app.agent import conversation
from app.api.rate_limit import count_message
from app.infrastructure.chat_threads import current_thread, run_config
from app.infrastructure.turn_lock import turn_lock

logger = logging.getLogger(__name__)

# A turn the patient interrupted can take a moment to let go of the conversation.
LOCK_WAIT_SECONDS = 5
BUSY = "I am still working on your last message. Please say that again in a moment."
PRESS_BUTTON = "To go ahead, please end the call, then press Confirm or No on the screen."


async def reply(graph, user_id: int, text: str, session_factory) -> AsyncIterator[str]:
    """The words to speak, piece by piece. `user_id` must come from the call's entry pass."""
    try:
        async with session_factory() as db:
            thread_id = await current_thread(db, user_id)
        config = run_config(thread_id, user_id, session_factory)
        config["configurable"]["voice"] = True

        async with turn_lock(thread_id, wait=LOCK_WAIT_SECONDS) as held:
            if not held:
                yield BUSY
                return
            if await conversation.pending_confirmation(graph, config):
                yield PRESS_BUTTON
                return
            try:
                count_message(user_id)
            except HTTPException as refused:
                yield refused.detail
                return
            async for event in conversation.send(graph, config, text):
                if event["type"] == "text":
                    yield event["text"]
                elif event["type"] == "confirm":
                    yield f" {PRESS_BUTTON}"
                elif event["type"] in ("notice", "error"):
                    yield f" {event['text']}"
    except Exception:
        logger.exception("Voice turn failed")
        yield conversation.ERROR_MESSAGE
