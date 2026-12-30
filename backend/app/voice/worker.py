"""Voice worker: speech to text, the CareQueue agent, text to speech (docs/VOICE.md)."""

import asyncio
import json
import logging
from collections.abc import AsyncIterator

from livekit import rtc
from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    TurnHandlingOptions,
    cli,
    inference,
    llm,
    room_io,
)

from app.agent.graph import build_graph
from app.infrastructure.checkpoints import postgres_checkpointer
from app.infrastructure.config import settings
from app.infrastructure.database import get_session_factory
from app.infrastructure.llm import chat_model
from app.infrastructure.masking import mask_logs
from app.infrastructure.voice_calls import patient_id
from app.voice import AGENT_NAME, CHANGED_TOPIC, CONFIRM_METHOD, turn

GREETING = "Hello, this is the CareQueue voice assistant. How can I help?"
NOT_SET_UP = "The assistant is not set up. Please type your message later."
TIME_UP = "We have reached the time limit for this call. You can carry on by typing. Goodbye."

server = AgentServer(num_idle_processes=1)
logger = logging.getLogger(__name__)


class Screen:
    """Tells the caller's browser that the chat changed: new messages, or a card."""

    def __init__(self, room: rtc.Room, identity: str) -> None:
        self.room = room
        self.identity = identity
        self.tasks: set[asyncio.Task] = set()

    def run(self, work) -> None:
        """Run work that must finish even if the speech around it is cancelled."""
        task = asyncio.create_task(work)
        self.tasks.add(task)
        task.add_done_callback(self.tasks.discard)

    async def changed(self) -> None:
        try:
            await self.room.local_participant.send_text(
                "", topic=CHANGED_TOPIC, destination_identities=[self.identity]
            )
        except Exception:
            logger.info("The caller has left; the screen was not updated")

    async def finish(self) -> None:
        await asyncio.gather(*self.tasks, return_exceptions=True)


class RepliesFromGraph(llm.LLM):
    """LiveKit only replies when a model is set. `llm_node` answers, so this is never called."""

    def chat(self, **kwargs) -> llm.LLMStream:
        raise NotImplementedError


class CareQueueAgent(Agent):
    def __init__(self, graph, user_id: int, screen: Screen) -> None:
        super().__init__(instructions="")  # the graph has its own system prompt
        self.graph = graph
        self.user_id = user_id
        self.screen = screen

    async def llm_node(self, chat_ctx: llm.ChatContext, tools, model_settings):
        said = next(
            (
                item.text_content
                for item in reversed(chat_ctx.items)
                if item.type == "message" and item.role == "user"
            ),
            None,
        )
        if not said:
            return
        if self.graph is None:
            yield NOT_SET_UP
            return
        try:
            async for words in turn.reply(self.graph, self.user_id, said, get_session_factory()):
                yield words
        finally:
            self.screen.run(self.screen.changed())  # also after an interruption

    def answer(self, card_id: str, approved: bool) -> AsyncIterator[str]:
        """Write in a task of its own, so that cutting off the speech cannot stop a booking."""
        words: asyncio.Queue[str | None] = asyncio.Queue()

        async def write() -> None:
            try:
                async for piece in turn.answer(
                    self.graph, self.user_id, card_id, approved, get_session_factory()
                ):
                    words.put_nowait(piece)
            finally:
                words.put_nowait(None)
                await self.screen.changed()

        async def speak() -> AsyncIterator[str]:
            while (piece := await words.get()) is not None:
                yield piece

        self.screen.run(write())
        return speak()


def create_session() -> AgentSession:
    return AgentSession(
        stt=inference.STT("deepgram/nova-3", language="en-IN"),
        llm=RepliesFromGraph(),
        tts=inference.TTS("deepgram/aura-2", voice="athena"),
        turn_handling=TurnHandlingOptions(
            # Off so that unfinished speech never reaches the saved chat.
            preemptive_generation={"enabled": False},
        ),
    )


async def end_at_time_limit(ctx: JobContext, session: AgentSession) -> None:
    """A call left open would use up the free credit."""
    await asyncio.sleep(settings.voice_call_minutes * 60)
    try:
        session.interrupt()
        await session.say(TIME_UP, allow_interruptions=False)
    finally:
        await ctx.delete_room()


async def open_graph():
    """The agent graph for this call (None without a model key), and how to close it."""
    checkpoints = postgres_checkpointer() if settings.google_api_key else None
    graph = build_graph(chat_model(), await checkpoints.__aenter__()) if checkpoints else None

    async def close() -> None:
        if checkpoints:
            await checkpoints.__aexit__(None, None, None)

    return graph, close


@server.rtc_session(agent_name=AGENT_NAME)
async def entrypoint(ctx: JobContext) -> None:
    mask_logs()
    graph, close_graph = await open_graph()
    await ctx.connect()
    caller = await ctx.wait_for_participant()
    screen = Screen(ctx.room, caller.identity)

    async def shut_down() -> None:
        if timer:
            timer.cancel()
        await screen.finish()  # a booking being saved still needs the database
        await close_graph()

    ctx.add_shutdown_callback(shut_down)
    agent = CareQueueAgent(graph, patient_id(caller.identity), screen)
    session = create_session()
    timer: asyncio.Task | None = None

    async def confirm(data: rtc.RpcInvocationData) -> str:
        if data.caller_identity != caller.identity or graph is None:
            raise rtc.RpcError(1500, "Not allowed")
        tap = json.loads(data.payload)
        session.interrupt()  # stop "please press Confirm" if it is still being said
        # Not interruptible: the patient should hear whether it was saved.
        session.say(agent.answer(str(tap["id"]), tap["approved"] is True), allow_interruptions=False)
        return "ok"

    await session.start(
        agent=agent,
        room=ctx.room,
        room_options=room_io.RoomOptions(text_input=False),  # typed chat goes to the API
        record=False,  # LiveKit records sessions unless told not to
    )
    ctx.room.local_participant.register_rpc_method(CONFIRM_METHOD, confirm)
    timer = asyncio.create_task(end_at_time_limit(ctx, session))
    await session.say(GREETING)


if __name__ == "__main__":
    cli.run_app(server)
