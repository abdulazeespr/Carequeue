"""Limits per patient, counted in PostgreSQL so the API and the voice worker share them."""

import datetime as dt

from sqlalchemy import delete, func, select

from app.infrastructure.config import settings
from app.infrastructure.models import UsageEventModel

USAGE_LOCKS = 2  # first key of the advisory lock pair; turn_lock uses 1
MINUTE = dt.timedelta(minutes=1)
DAY = dt.timedelta(days=1)  # the longest window, so older rows can go


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.UTC)


async def _count(session_factory, user_id: int, kind: str, limits) -> str | None:
    """Records one action, or returns why it is refused."""
    mine = UsageEventModel.user_id == user_id
    async with session_factory() as db, db.begin():
        # One at a time per patient, so that two requests cannot both take the last place.
        await db.execute(select(func.pg_advisory_xact_lock(USAGE_LOCKS, user_id)))
        now = utc_now()
        await db.execute(delete(UsageEventModel).where(mine, UsageEventModel.created_at <= now - DAY))
        for window, limit, refusal in limits:
            used = await db.scalar(
                select(func.count())
                .select_from(UsageEventModel)
                .where(mine, UsageEventModel.kind == kind, UsageEventModel.created_at > now - window)
            )
            if used >= limit:
                return refusal
        db.add(UsageEventModel(user_id=user_id, kind=kind, created_at=now))
    return None


async def count_message(session_factory, user_id: int) -> str | None:
    """A typed or spoken message."""
    too_many = "Too many messages. Please wait a minute and try again."
    limits = [(MINUTE, settings.chat_messages_per_minute, too_many)]
    return await _count(session_factory, user_id, "message", limits)


async def count_voice_call(session_factory, user_id: int) -> str | None:
    limits = [
        (
            DAY,
            settings.voice_calls_per_day,
            "You have used all your voice calls for today. Please type your message instead.",
        ),
        (
            MINUTE,
            settings.voice_calls_per_minute,
            "Too many calls. Please wait a minute and try again.",
        ),
    ]
    return await _count(session_factory, user_id, "call", limits)
