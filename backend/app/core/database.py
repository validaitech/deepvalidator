# app/core/database.py
from __future__ import annotations

from typing import AsyncGenerator

from sqlalchemy import MetaData
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import declarative_base

from app.core.config import settings

# ---- SQLAlchemy base/metadata -------------------------------------------------
# Naming convention keeps Alembic happy and avoids constraint-name collisions.
metadata = MetaData(
    naming_convention={
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    }
)
Base = declarative_base(metadata=metadata)

# ---- Engine & Session ---------------------------------------------------------
# Set echo to False to avoid the noisy blue DEBUG SQL logs.
# Flip to True temporarily if you need to see SQL.
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,               # or: settings.DEBUG
    future=True,
    pool_pre_ping=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# ---- Dependencies / lifecycle -------------------------------------------------
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session  # context manager will close the session automatically

async def init_db() -> None:
    """Create tables if they don't exist."""
    # Import models so they register with Base.metadata before create_all
    from app.models.project import Project  # noqa: F401
    from app.models.test_run import TestRun  # noqa: F401
    from app.models.test_result import TestResult  # noqa: F401
    from app.models.validation_rule import ValidationRule  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def close_db() -> None:
    """Dispose engine (close connection pool)."""
    await engine.dispose()
