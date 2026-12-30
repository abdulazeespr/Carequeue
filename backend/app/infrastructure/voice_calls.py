"""Entry passes for LiveKit voice calls. The LiveKit secret never leaves the server."""

import datetime as dt
import uuid

from livekit import api

from app.infrastructure.config import settings
from app.voice import AGENT_NAME

# Time allowed to join. A call that has started is not cut off by this.
JOIN_WITHIN = dt.timedelta(minutes=2)


def is_set_up() -> bool:
    return bool(settings.livekit_url and settings.livekit_api_key and settings.livekit_api_secret)


def patient_identity(user_id: int) -> str:
    return f"patient-{user_id}"


def patient_id(identity: str) -> int:
    """The user id in a caller's identity. FastAPI put it there after checking the login."""
    prefix, _, number = identity.partition("-")
    if prefix != "patient" or not number.isdigit():
        raise ValueError("The caller is not a patient")
    return int(number)


def create_pass(user_id: int) -> str:
    """A token for one new private room, which the voice worker is asked to join."""
    room = f"voice-{uuid.uuid4().hex}"
    return (
        api.AccessToken(settings.livekit_api_key, settings.livekit_api_secret)
        .with_identity(patient_identity(user_id))
        .with_ttl(JOIN_WITHIN)
        .with_grants(
            api.VideoGrants(
                room_join=True,
                room=room,
                can_publish_sources=["microphone"],
                can_publish_data=True,  # carries the tap on Confirm
            )
        )
        .with_room_config(
            api.RoomConfiguration(
                max_participants=2,  # the patient and the assistant
                agents=[api.RoomAgentDispatch(agent_name=AGENT_NAME)],
            )
        )
        .to_jwt()
    )
