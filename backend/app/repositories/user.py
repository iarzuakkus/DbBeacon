import logging
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User


logger = logging.getLogger("dbbeacon.repositories.user")


class UserRepositoryError(Exception):
    pass


class DuplicateEmailError(UserRepositoryError):
    pass


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    try:
        result = await session.execute(select(User).where(User.email == email))
    except SQLAlchemyError as exc:
        logger.error("User lookup failed: error_type=%s", type(exc).__name__)
        raise UserRepositoryError from exc
    return result.scalar_one_or_none()


async def get_user_by_id(session: AsyncSession, user_id: UUID) -> User | None:
    try:
        return await session.get(User, user_id)
    except SQLAlchemyError as exc:
        logger.error("User lookup failed: error_type=%s", type(exc).__name__)
        raise UserRepositoryError from exc


async def create_user(
    session: AsyncSession,
    *,
    email: str,
    hashed_password: str,
    full_name: str | None,
) -> User:
    user = User(
        email=email,
        hashed_password=hashed_password,
        full_name=full_name,
    )
    session.add(user)

    try:
        await session.commit()
        await session.refresh(user)
    except IntegrityError as exc:
        await session.rollback()
        raise DuplicateEmailError from exc
    except SQLAlchemyError as exc:
        await session.rollback()
        logger.error("User creation failed: error_type=%s", type(exc).__name__)
        raise UserRepositoryError from exc

    return user
