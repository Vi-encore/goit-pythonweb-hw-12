"""Integration tests for auth routes."""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from src.repository.users import UserRepository
from src.services.auth import create_email_token, verify_password


@pytest.mark.asyncio
async def test_register_login_and_password_reset_flow(
    client, session_factory, monkeypatch
):
    """Cover register, login, reset request, and password reset endpoints."""

    monkeypatch.setattr("src.api.auth.send_verification_email", AsyncMock())
    monkeypatch.setattr("src.api.auth.send_password_reset_email", AsyncMock())
    monkeypatch.setattr("src.api.auth.cache_user", AsyncMock())

    register_response = await client.post(
        "/api/auth/register",
        json={
            "username": "demo",
            "email": "demo@example.com",
            "password": "password123",
        },
    )
    assert register_response.status_code == 201
    assert register_response.json()["role"] == "user"

    async with session_factory() as session:
        repo = UserRepository(session)
        user = await repo.get_user_by_email("demo@example.com")
        assert user is not None
        await repo.verify_user(user)

    login_response = await client.post(
        "/api/auth/login",
        data={"username": "demo@example.com", "password": "password123"},
    )
    assert login_response.status_code == 200
    assert "access_token" in login_response.json()

    reset_request = await client.post(
        "/api/auth/request-password-reset",
        json={"email": "demo@example.com"},
    )
    assert reset_request.status_code == 200

    reset_token = create_email_token({"sub": "demo@example.com"})
    reset_response = await client.post(
        f"/api/auth/reset-password/{reset_token}",
        json={"password": "new-password123"},
    )
    assert reset_response.status_code == 200

    async with session_factory() as session:
        repo = UserRepository(session)
        updated_user = await repo.get_user_by_email("demo@example.com")
        assert updated_user is not None
        assert verify_password("new-password123", updated_user.hashed_password)
