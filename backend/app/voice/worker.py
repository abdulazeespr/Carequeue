"""Voice worker: speech to text, the CareQueue agent, text to speech (docs/VOICE.md)."""

from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    TurnHandlingOptions,
    cli,
    inference,
    llm,
)

from app.agent.graph import build_graph
from app.infrastructure.checkpoints import postgres_checkpointer
from app.infrastructure.config import settings
from app.infrastructure.database import get_session_factory
from app.infrastructure.llm import chat_model
from app.infrastructure.masking import mask_logs
from app.infrastructure.voice_calls import patient_id
from app.voice import AGENT_NAME, turn

GREETING = "Hello, this is the CareQueue voice assistant. How can I help?"
NOT_SET_UP = "The assistant is not set up. Please type your message later."

server = AgentServer(num_idle_processes=1)


class RepliesFromGraph(llm.LLM):
    """LiveKit only replies when a model is set. `llm_node` answers, so this is never called."""

    def chat(self, **kwargs) -> llm.LLMStream:
        raise NotImplementedError


class CareQueueAgent(Agent):
    def __init__(self, graph, user_id: int) -> None:
        super().__init__(instructions="")  # the graph has its own system prompt
        self.graph = graph
        self.user_id = user_id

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
        async for words in turn.reply(self.graph, self.user_id, said, get_session_factory()):
            yield words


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


async def open_graph(ctx: JobContext):
    """The agent graph for this call, or None without a model key."""
    if not settings.google_api_key:
        return None
    checkpoints = postgres_checkpointer()
    checkpointer = await checkpoints.__aenter__()

    async def close() -> None:
        await checkpoints.__aexit__(None, None, None)

    ctx.add_shutdown_callback(close)
    return build_graph(chat_model(), checkpointer)


@server.rtc_session(agent_name=AGENT_NAME)
async def entrypoint(ctx: JobContext) -> None:
    mask_logs()
    graph = await open_graph(ctx)
    await ctx.connect()
    caller = await ctx.wait_for_participant()
    agent = CareQueueAgent(graph, patient_id(caller.identity))
    session = create_session()
    # LiveKit records sessions unless told not to.
    await session.start(agent=agent, room=ctx.room, record=False)
    await session.say(GREETING)


if __name__ == "__main__":
    cli.run_app(server)
