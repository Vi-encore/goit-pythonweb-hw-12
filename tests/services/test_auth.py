"""Unit tests for authentication helpers."""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from src.database.models import User
from src.repository.users import UserRepository
from src.services.auth import (
    create_access_token,
    get_current_user,
    hash_password,
)


@pytest.mark.asyncio
async def test_get_current_user_uses_cache(monkeypatch, session_factory):
    """Resolve the current user from cache without hitting the repository."""

    async with session_factory() as session:
        repo = UserRepository(session)
        user = await repo.create_user(
            username="cached",
            email="cached@example.com",
            hashed_password=hash_password("password"),
            role="admin",
        )
        token = create_access_token({"sub": user.email})

    cached_user = User(
        id=user.id,
        username=user.username,
        email=user.email,
        hashed_password=user.hashed_password,
        avatar=user.avatar,
        is_verified=user.is_verified,
        role=user.role,
    )
    get_user_by_email = AsyncMock(
        side_effect=AssertionError("DB should not be used"),
    )
    monkeypatch.setattr(
        "src.services.auth.get_cached_user",
        AsyncMock(return_value=cached_user),
    )
    monkeypatch.setattr(UserRepository, "get_user_by_email", get_user_by_email)

    resolved = await get_current_user(token=token, db=AsyncMock())

    assert resolved.email == "cached@example.com"
    get_user_by_email.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_current_user_falls_back_to_database(
    monkeypatch,
    session_factory,
):
    """Resolve the current user from the database when cache is empty."""

    async with session_factory() as session:
        repo = UserRepository(session)
        user = await repo.create_user(
            username="db-user",
            email="db-user@example.com",
            hashed_password=hash_password("password"),
        )
        token = create_access_token({"sub": user.email})

        monkeypatch.setattr(
            "src.services.auth.get_cached_user",
            AsyncMock(return_value=None),
        )
        monkeypatch.setattr("src.services.auth.cache_user", AsyncMock())

        resolved = await get_current_user(token=token, db=session)

        assert resolved.email == "db-user@example.com"
