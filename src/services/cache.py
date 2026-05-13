"""Redis-backed cache helpers for authenticated users."""

from __future__ import annotations

import json
from datetime import datetime

from redis.asyncio import Redis

from src.config.config import config
from src.database.models import User

_redis_client: Redis | None = None
USER_CACHE_PREFIX = "user:"


def _cache_key(email: str) -> str:
    return f"{USER_CACHE_PREFIX}{email.lower()}"


def _serialize_user(user: User) -> str:
    payload = {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "hashed_password": user.hashed_password,
        "avatar": user.avatar,
        "is_verified": user.is_verified,
        "role": user.role,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }
    return json.dumps(payload)


def _deserialize_user(payload: str) -> User:
    data = json.loads(payload)
    created_at = data.get("created_at")
    if created_at:
        data["created_at"] = datetime.fromisoformat(created_at)
    return User(**data)


async def get_redis_client() -> Redis:
    """Return a shared Redis client instance."""

    global _redis_client
    if _redis_client is None:
        _redis_client = Redis.from_url(
            config.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis_client


async def cache_user(user: User, ttl_seconds: int | None = None) -> None:
    """Store a user payload in Redis for repeated auth lookups."""

    try:
        client = await get_redis_client()
        await client.set(
            _cache_key(user.email),
            _serialize_user(user),
            ex=ttl_seconds,
        )
    except Exception:
        return


async def get_cached_user(email: str) -> User | None:
    """Fetch a user from Redis by email if present."""

    try:
        client = await get_redis_client()
        payload = await client.get(_cache_key(email))
    except Exception:
        return None
    if payload is None:
        return None
    return _deserialize_user(payload)


async def invalidate_cached_user(email: str) -> None:
    """Remove a cached user entry after profile changes."""

    try:
        client = await get_redis_client()
        await client.delete(_cache_key(email))
    except Exception:
        return
