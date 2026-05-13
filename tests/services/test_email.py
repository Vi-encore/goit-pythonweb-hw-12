"""Unit tests for email helper functions."""

from __future__ import annotations

import pytest

from src.services.email import (
    send_password_reset_email,
    send_verification_email,
)


class DummyFastMail:
    """Capture the last email message that would be sent."""

    def __init__(self):
        self.messages = []

    async def send_message(self, message):
        self.messages.append(message)


@pytest.mark.asyncio
async def test_send_verification_email_builds_expected_link(monkeypatch):
    """Compose a verification email with the API reset path."""

    dummy_mail = DummyFastMail()
    monkeypatch.setattr(
        "src.services.email.FastMail",
        lambda config: dummy_mail,
    )

    await send_verification_email("user@example.com", "http://localhost:8000")

    assert len(dummy_mail.messages) == 1
    assert "verify-email" in dummy_mail.messages[0].body


@pytest.mark.asyncio
async def test_send_password_reset_email_builds_expected_link(monkeypatch):
    """Compose a password reset email with the API reset path."""

    dummy_mail = DummyFastMail()
    monkeypatch.setattr(
        "src.services.email.FastMail",
        lambda config: dummy_mail,
    )

    await send_password_reset_email(
        "user@example.com",
        "http://localhost:8000",
    )

    assert len(dummy_mail.messages) == 1
    assert "reset-password" in dummy_mail.messages[0].body
