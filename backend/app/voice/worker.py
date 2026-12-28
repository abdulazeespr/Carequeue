"""Voice worker, step 1 of docs/VOICE.md: a simple agent to prove that audio works.

It knows nothing about doctors or bookings yet. Step 3 replaces its model with the
CareQueue agent.
"""

from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    TurnHandlingOptions,
    cli,
    inference,
)

# Rooms ask for the worker by this name; it does not join other rooms in the project.
AGENT_NAME = "carequeue-voice"

INSTRUCTIONS = """You are CareQueue's voice assistant, in an early test version.
You are speaking aloud, so answer in one or two short sentences of plain English.
You cannot look up doctors or make bookings yet. If asked, say that this is coming soon.
Never invent doctors, dates or token numbers, and do not give medical advice.
If the message suggests a medical emergency, tell them to call 108 or 112 now."""

GREETING = "Hello, this is the CareQueue voice assistant. Can you hear me?"

server = AgentServer(num_idle_processes=1)


def create_session() -> AgentSession:
    return AgentSession(
        stt=inference.STT("deepgram/nova-3", language="en-IN"),
        llm=inference.LLM("google/gemma-4-31b-it"),
        tts=inference.TTS("deepgram/aura-2", voice="athena"),
        turn_handling=TurnHandlingOptions(
            # Off so that unfinished speech never reaches the saved chat (step 3).
            preemptive_generation={"enabled": False},
        ),
    )


@server.rtc_session(agent_name=AGENT_NAME)
async def entrypoint(ctx: JobContext) -> None:
    session = create_session()
    # LiveKit records sessions unless told not to.
    await session.start(agent=Agent(instructions=INSTRUCTIONS), room=ctx.room, record=False)
    await session.say(GREETING)


if __name__ == "__main__":
    cli.run_app(server)
