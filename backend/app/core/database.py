import logging
from collections.abc import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings


logger = logging.getLogger("dbbeacon.database")

engine = create_async_engine(settings.DATABASE_URL)
async_session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    # Keep loaded attributes available after commits in async request handlers.
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


async def check_database_connection() -> bool:
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
    except Exception as exc:
        logger.warning(
            "Database connection check failed: error_type=%s",
            type(exc).__name__,
        )
        return False

    return True
