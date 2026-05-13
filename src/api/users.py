from fastapi import APIRouter, Depends, UploadFile, File, Request
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import User
from src.schemas.schemas import UserResponse
from src.services.auth import get_current_user, require_roles
from src.services.upload import upload_avatar
from src.services.limiter import limiter  # ✨ імпорт
from src.database.db import get_db
from src.repository.users import UserRepository

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
@limiter.limit("5/minute")
async def get_me(
    request: Request,
    current_user: User = Depends(get_current_user),
):
    """Return the authenticated user's profile."""

    return current_user


@router.patch("/avatar", response_model=UserResponse)
async def update_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    """Allow admins to update their own avatar URL."""

    public_id = f"user_{current_user.id}"
    avatar_url = upload_avatar(file.file, public_id)

    user_repo = UserRepository(db)
    user = await user_repo.update_avatar(current_user, avatar_url)

    from src.services.cache import cache_user
    await cache_user(user)

    return user
