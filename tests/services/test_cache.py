"""Unit tests for the Redis-backed cache helpers."""

from __future__ import annotations

from datetime import datetime

import pytest

from src.services import cache as cache_module
from src.database.models import User


@pytest.mark.asyncio
async def test_cache_user_roundtrip(fake_redis):
    """Cache a user, retrieve it and then invalidate the cache."""

    user = User(
        id=999,
        username="cached",
        email="cached@example.com",
        hashed_password="hash",
        avatar=None,
        is_verified=True,
        role="user",
        created_at=datetime.utcnow(),
    )

    await cache_module.cache_user(user)
    cached = await cache_module.get_cached_user("cached@example.com")
    assert cached is not None
    assert cached.email == "cached@example.com"

    await cache_module.invalidate_cached_user("cached@example.com")
    assert await cache_module.get_cached_user("cached@example.com") is None
