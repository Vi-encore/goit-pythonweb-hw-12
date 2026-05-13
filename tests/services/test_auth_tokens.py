"""Unit tests for auth token helpers."""

from __future__ import annotations

from fastapi import HTTPException
import pytest

from src.services.auth import (
    create_email_token,
    decode_email_token,
    create_access_token,
)


def test_email_token_roundtrip():
    token = create_email_token({"sub": "me@example.com"})
    email = decode_email_token(token)
    assert email == "me@example.com"


def test_decode_invalid_raises():
    with pytest.raises(HTTPException):
        decode_email_token("not-a-valid-token")


def test_create_access_token_returns_string():
    token = create_access_token({"sub": "me@example.com"})
    assert isinstance(token, str)
