"""Integration tests for user routes."""

from __future__ import annotations

import pytest

from src.repository.users import UserRepository
from src.services.auth import create_access_token, hash_password


@pytest.mark.asyncio
async def test_users_me_and_admin_avatar_rules(
    client,
    session_factory,
    monkeypatch,
):
    """Ensure profile lookup works and avatar updates stay admin-only."""

    monkeypatch.setattr(
        "src.api.users.upload_avatar",
        lambda file, public_id: "https://cdn.example/avatar.png",
    )

    async with session_factory() as session:
        repo = UserRepository(session)
        user = await repo.create_user(
            username="regular",
            email="regular@example.com",
            hashed_password=hash_password("password123"),
        )
        await repo.verify_user(user)
        admin = await repo.create_user(
            username="admin",
            email="admin@example.com",
            hashed_password=hash_password("password123"),
            role="admin",
        )
        await repo.verify_user(admin)

    user_token = create_access_token({"sub": "regular@example.com"})
    admin_token = create_access_token({"sub": "admin@example.com"})

    profile_response = await client.get(
        "/api/users/me",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert profile_response.status_code == 200
    assert profile_response.json()["role"] == "user"

    forbidden_response = await client.patch(
        "/api/users/avatar",
        headers={"Authorization": f"Bearer {user_token}"},
        files={"file": ("avatar.png", b"fake-image", "image/png")},
    )
    assert forbidden_response.status_code == 403

    allowed_response = await client.patch(
        "/api/users/avatar",
        headers={"Authorization": f"Bearer {admin_token}"},
        files={"file": ("avatar.png", b"fake-image", "image/png")},
    )
    assert allowed_response.status_code == 200
    assert allowed_response.json()["avatar"] == ("https://cdn.example/avatar.png")


@pytest.mark.asyncio
async def test_healthchecker(client):
    """Return a successful health response."""

    response = await client.get("/api/healthchecker")
    assert response.status_code == 200
    assert response.json()["message"] == "Welcome to FastAPI!"
