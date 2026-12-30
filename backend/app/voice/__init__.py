# Rooms ask for the voice worker by this name; it does not join other rooms in the project.
AGENT_NAME = "carequeue-voice"

# Also used by frontend/src/features/voice/useVoice.ts.
CONFIRM_METHOD = "carequeue.confirm"  # browser to worker: a tap on the card
CHANGED_TOPIC = "carequeue.chat-changed"  # worker to browser: reload the chat
