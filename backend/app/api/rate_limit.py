"""Actions per patient per minute, counted in memory (a single server process)."""

import time
from collections import defaultdict, deque

from fastapi import HTTPException

from app.infrastructure.config import settings

WINDOW_SECONDS = 60
sent: defaultdict[int, deque[float]] = defaultdict(deque)
voice_calls: defaultdict[int, deque[float]] = defaultdict(deque)


def _count(times: deque[float], limit: int, refusal: str) -> None:
    now = time.monotonic()
    while times and now - times[0] >= WINDOW_SECONDS:
        times.popleft()
    if len(times) >= limit:
        raise HTTPException(429, refusal)
    times.append(now)


def count_message(user_id: int) -> None:
    _count(
        sent[user_id],
        settings.chat_messages_per_minute,
        "Too many messages. Please wait a minute and try again.",
    )


def count_voice_call(user_id: int) -> None:
    _count(
        voice_calls[user_id],
        settings.voice_calls_per_minute,
        "Too many calls. Please wait a minute and try again.",
    )
