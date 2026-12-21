"""Chat messages per patient per minute, counted in memory (a single server process)."""

import time
from collections import defaultdict, deque

from fastapi import HTTPException

from app.infrastructure.config import settings

WINDOW_SECONDS = 60
sent: defaultdict[int, deque[float]] = defaultdict(deque)


def count_message(user_id: int) -> None:
    now = time.monotonic()
    times = sent[user_id]
    while times and now - times[0] >= WINDOW_SECONDS:
        times.popleft()
    if len(times) >= settings.chat_messages_per_minute:
        raise HTTPException(429, "Too many messages. Please wait a minute and try again.")
    times.append(now)
