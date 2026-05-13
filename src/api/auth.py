from fastapi import (
    APIRouter,
    HTTPException,
    Depends,
    status,
    Request,
    BackgroundTasks,
)
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.db import get_db
from src.repository.users import UserRepository
from src.schemas.schemas import (
    UserCreate,
    UserResponse,
    TokenResponse,
    RequestEmail,
    PasswordReset,
)
from src.services.auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_email_token,
)
from src.services.cache import cache_user
from src.services.email import (
    send_verification_email,
    send_password_reset_email,
)

router = APIRouter(prefix="/auth", tags=["auth"])
# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    body: UserCreate,
    request: Request,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """Register a new user and trigger email verification."""

    user_repo = UserRepository(db)

    # Перевіряємо, чи існує користувач
    existing_user = await user_repo.get_user_by_email(body.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Account already exists",
        )

    # Хешуємо пароль і створюємо користувача
    hashed_pwd = hash_password(body.password)
    new_user = await user_repo.create_user(
        username=body.username,
        email=body.email,
        hashed_password=hashed_pwd,
    )

    # Відправляємо email верифікацію (у фоні)
    host = str(request.base_url).rstrip("/")
    background_tasks.add_task(send_verification_email, new_user.email, host)

    return new_user


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login",
    description="Use **email** as username to login and get access token.",
)
async def login(
    body: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    """Authenticate a verified user and return a bearer token."""

    user_repo = UserRepository(db)
    user = await user_repo.get_user_by_email(body.username)
    # username = email

    if user is None or not verify_password(body.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email not verified",
        )

    await cache_user(user)
    access_token = create_access_token(data={"sub": user.email})
    return TokenResponse(access_token=access_token, token_type="bearer")


@router.get("/verify-email/{token}")
async def verify_email(token: str, db: AsyncSession = Depends(get_db)):
    """Mark a user as verified from an emailed token."""

    email = decode_email_token(token)
    user_repo = UserRepository(db)
    user = await user_repo.get_user_by_email(email)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification error",
        )

    if user.is_verified:
        return {"message": "Email already verified"}

    await user_repo.verify_user(user)
    await cache_user(user)
    return {"message": "Email verified successfully"}


@router.post("/request-verify-email")
async def request_verify_email(
    body: RequestEmail,
    request: Request,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """Re-send a verification email to a user that has not confirmed yet."""

    user_repo = UserRepository(db)
    user = await user_repo.get_user_by_email(body.email)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User not found",
        )

    if user.is_verified:
        return {"message": "Email already verified"}

    host = str(request.base_url).rstrip("/")
    background_tasks.add_task(send_verification_email, user.email, host)
    return {"message": "Verification email sent"}


@router.post("/request-password-reset")
async def request_password_reset(
    body: RequestEmail,
    request: Request,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """Request a password reset email for an existing account."""

    user_repo = UserRepository(db)
    user = await user_repo.get_user_by_email(body.email)

    if user is not None:
        host = str(request.base_url).rstrip("/")
        background_tasks.add_task(send_password_reset_email, user.email, host)

    return {"message": ("If the account exists, a password reset email has been sent")}


@router.post("/reset-password/{token}")
async def reset_password(
    token: str,
    body: PasswordReset,
    db: AsyncSession = Depends(get_db),
):
    """Reset the password for the account encoded in the reset token."""

    email = decode_email_token(token)
    user_repo = UserRepository(db)
    user = await user_repo.get_user_by_email(email)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reset token is invalid",
        )

    hashed_password = hash_password(body.password)
    updated_user = await user_repo.update_password(user, hashed_password)
    await cache_user(updated_user)
    return {"message": "Password updated successfully"}
