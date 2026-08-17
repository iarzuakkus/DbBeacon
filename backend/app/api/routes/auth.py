from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_user
from app.core.database import get_db_session
from app.models import User
from app.schemas.auth import TokenResponse, UserLogin
from app.schemas.user import UserRegister, UserResponse
from app.services.auth import authenticate_user, register_user


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    data: UserRegister,
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> User:
    return await register_user(session, data)


@router.post("/login", response_model=TokenResponse)
async def login(
    data: UserLogin,
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> TokenResponse:
    return await authenticate_user(session, data)


@router.get("/me", response_model=UserResponse)
async def me(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    return current_user
