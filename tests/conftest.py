"""Shared pytest fixtures for the application test suite."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

os.environ.setdefault("POSTGRES_USER", "test")
os.environ.setdefault("POSTGRES_PASSWORD", "test")
os.environ.setdefault("POSTGRES_DB", "test")
os.environ.setdefault("POSTGRES_HOST", "localhost")
os.environ.setdefault("POSTGRES_PORT", "5432")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key")
os.environ.setdefault("MAIL_USERNAME", "test@example.com")
os.environ.setdefault("MAIL_PASSWORD", "test-password")
os.environ.setdefault("MAIL_FROM", "test@example.com")
os.environ.setdefault("MAIL_SERVER", "localhost")
os.environ.setdefault("MAIL_PORT", "1025")
os.environ.setdefault("CLOUDINARY_NAME", "test")
os.environ.setdefault("CLOUDINARY_API_KEY", "test")
os.environ.setdefault("CLOUDINARY_API_SECRET", "test")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class FakeRedis:
    """Tiny async Redis double used in tests."""

    def __init__(self):
        self.storage: dict[str, str] = {}

    async def set(self, key: str, value: str, ex: int | None = None):
        self.storage[key] = value

    async def get(self, key: str):
        return self.storage.get(key)

    async def delete(self, key: str):
        self.storage.pop(key, None)


@pytest.fixture(scope="session")
def anyio_backend():
    """Force pytest-asyncio/httpx to use asyncio."""

    return "asyncio"


@pytest_asyncio.fixture(scope="session")
async def engine(tmp_path_factory):
    """Create a shared SQLite database for the test session."""

    from src.database.models import Base

    db_path = Path(tmp_path_factory.mktemp("db")) / "tests.sqlite"
    engine = create_async_engine(f"sqlite+aiosqlite:///{db_path}", future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture(scope="session")
def session_factory(engine):
    """Build an async session factory bound to the test database."""

    return async_sessionmaker(
        engine,
        expire_on_commit=False,
        class_=AsyncSession,
    )


@pytest.fixture(autouse=True)
def fake_redis(monkeypatch):
    """Replace Redis access with an in-memory async double."""

    from src.services import cache as cache_module

    fake_client = FakeRedis()

    async def get_fake_client():
        return fake_client

    monkeypatch.setattr(cache_module, "get_redis_client", get_fake_client)
    return fake_client


@pytest.fixture
def app(session_factory):
    """Provide the FastAPI app with a test database dependency override."""

    from main import app as fastapi_app
    from src.database.db import get_db

    async def override_get_db():
        async with session_factory() as session:
            yield session

    fastapi_app.dependency_overrides[get_db] = override_get_db
    yield fastapi_app
    fastapi_app.dependency_overrides.clear()


@pytest_asyncio.fixture(autouse=True)
async def clean_database(session_factory):
    """Clear database tables before and after each test."""

    from src.database.models import Contact, User

    async with session_factory() as session:
        await session.execute(delete(Contact))
        await session.execute(delete(User))
        await session.commit()
    yield
    async with session_factory() as session:
        await session.execute(delete(Contact))
        await session.execute(delete(User))
        await session.commit()


@pytest_asyncio.fixture
async def client(app):
    """Provide an async HTTP client for the FastAPI application."""

    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        yield client
