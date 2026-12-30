from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import require_patient
from app.api.rate_limit import count_voice_call
from app.api.schemas import VoicePass
from app.domain.entities import User
from app.infrastructure import voice_calls
from app.infrastructure.config import settings

router = APIRouter(prefix="/voice", tags=["voice"])


@router.post("/token")
async def token(user: User = Depends(require_patient)) -> VoicePass:
    if not voice_calls.is_set_up():
        raise HTTPException(503, "Voice is not set up. Please type your message instead.")
    count_voice_call(user.id)
    return VoicePass(url=settings.livekit_url, token=voice_calls.create_pass(user.id))
