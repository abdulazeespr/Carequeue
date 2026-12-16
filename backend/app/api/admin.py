from fastapi import APIRouter, Depends

from app.api.auth import to_out
from app.api.deps import require_admin
from app.api.schemas import UserOut
from app.domain.entities import User

# Every route added here requires the admin role.
router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])


@router.get("/me")
async def admin_me(user: User = Depends(require_admin)) -> UserOut:
    return to_out(user)
