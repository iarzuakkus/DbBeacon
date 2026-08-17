from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import create_access_token, hash_password, verify_password
from app.models import User
from app.repositories.user import (
    DuplicateEmailError,
    UserRepositoryError,
    create_user,
    get_user_by_email,
)
from app.schemas.auth import TokenResponse, UserLogin
from app.schemas.user import UserRegister, normalize_email


def service_unavailable_exception() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Authentication service unavailable.",
    )


async def register_user(session: AsyncSession, data: UserRegister) -> User:
    email = normalize_email(str(data.email))
    try:
        existing_user = await get_user_by_email(session, email)
    except UserRepositoryError:
        raise service_unavailable_exception() from None

    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    try:
        return await create_user(
            session,
            email=email,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
        )
    except DuplicateEmailError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        ) from exc
    except UserRepositoryError:
        raise service_unavailable_exception() from None


async def authenticate_user(
    session: AsyncSession,
    data: UserLogin,
) -> TokenResponse:
    email = normalize_email(str(data.email))
    try:
        user = await get_user_by_email(session, email)
    except UserRepositoryError:
        raise service_unavailable_exception() from None
    if user is None or not verify_password(data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user.",
        )

    return TokenResponse(
        access_token=create_access_token(user.id),
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
