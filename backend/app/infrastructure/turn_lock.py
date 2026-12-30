"""One turn at a time per conversation, across the API and the voice worker.

A transaction-level advisory lock in PostgreSQL: it is released when the transaction ends,
even if the process dies.
"""

import asyncio
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool

from app.infrastructure.config import settings

TURN_LOCKS = 1  # first key of the pair, so other advisory locks cannot collide
RETRY_SECONDS = 0.2

# Its own connections, so that turns holding a lock cannot use up the query pool.
engine = create_async_engine(settings.database_url, poolclass=NullPool)


@asynccontextmanager
async def turn_lock(thread_id: str, wait: float = 0) -> AsyncIterator[bool]:
    """Yields False if another turn still holds the conversation after `wait` seconds."""
    query = select(func.pg_try_advisory_xact_lock(TURN_LOCKS, int(thread_id)))
    async with engine.connect() as connection, connection.begin():
        deadline = time.monotonic() + wait
        while not (held := await connection.scalar(query)) and time.monotonic() < deadline:
            await asyncio.sleep(RETRY_SECONDS)
        yield held
