"""Unit tests for the user repository."""

from __future__ import annotations

import pytest

from src.repository.users import UserRepository


@pytest.mark.asyncio
async def test_user_repository_crud(session_factory):
    """Create, fetch, verify, and update a user record."""

    async with session_factory() as session:
        repo = UserRepository(session)
        created = await repo.create_user(
            username="alice",
            email="alice@example.com",
            hashed_password="hashed-password",
            role="admin",
        )

        by_email = await repo.get_user_by_email("alice@example.com")
        by_id = await repo.get_user_by_id(created.id)
        verified = await repo.verify_user(created)
        avatar_user = await repo.update_avatar(
            verified, "https://cdn.example/avatar.png"
        )
        password_user = await repo.update_password(avatar_user, "new-hash")

        assert created.id is not None
        assert by_email is not None
        assert by_email.role == "admin"
        assert by_id is not None
        assert by_id.email == "alice@example.com"
        assert verified.is_verified is True
        assert avatar_user.avatar == "https://cdn.example/avatar.png"
        assert password_user.hashed_password == "new-hash"
