from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import require_patient
from app.api.schemas import VoicePass
from app.domain.entities import User
from app.infrastructure import voice_calls
from app.infrastructure.config import settings
from app.infrastructure.database import get_session_factory
from app.infrastructure.usage import count_voice_call

router = APIRouter(prefix="/voice", tags=["voice"])


@router.post("/token")
async def token(
    user: User = Depends(require_patient), session_factory=Depends(get_session_factory)
) -> VoicePass:
    if not voice_calls.is_set_up():
        raise HTTPException(503, "Voice is not set up. Please type your message instead.")
    if refused := await count_voice_call(session_factory, user.id):
        raise HTTPException(429, refused)
    return VoicePass(url=settings.livekit_url, token=voice_calls.create_pass(user.id))
