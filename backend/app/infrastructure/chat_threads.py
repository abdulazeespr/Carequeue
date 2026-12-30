from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.clock import hospital_now
from app.infrastructure.models import ChatThreadModel
from app.infrastructure.tracing import tracing_callbacks


def run_config(thread_id: str, user_id: int, session_factory) -> dict:
    """What the agent graph needs for one turn. The same for typed and voice chat."""
    return {
        "configurable": {
            "thread_id": thread_id,
            "user_id": user_id,
            "session_factory": session_factory,
            "now": hospital_now,
        },
        "recursion_limit": 20,
        "callbacks": tracing_callbacks(),
    }


async def new_thread(session: AsyncSession, user_id: int) -> str:
    thread = ChatThreadModel(user_id=user_id)
    session.add(thread)
    await session.commit()
    return str(thread.id)


async def current_thread(session: AsyncSession, user_id: int) -> str:
    query = (
        select(ChatThreadModel.id)
        .where(ChatThreadModel.user_id == user_id)
        .order_by(ChatThreadModel.id.desc())
        .limit(1)
    )
    thread_id = await session.scalar(query)
    return str(thread_id) if thread_id else await new_thread(session, user_id)
