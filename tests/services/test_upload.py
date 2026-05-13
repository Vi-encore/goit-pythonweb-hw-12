"""Unit tests for upload helpers."""

from __future__ import annotations

from io import BytesIO

from src.services.upload import upload_avatar


class DummyCloudinaryImage:
    """Return a deterministic upload URL in tests."""

    def __init__(self, public_id):
        self.public_id = public_id

    def build_url(self, **kwargs):
        return f"https://cdn.example/{self.public_id}.png"


def test_upload_avatar_returns_transformed_url(monkeypatch):
    """Return the generated Cloudinary URL for the uploaded avatar."""

    monkeypatch.setattr(
        "src.services.upload.cloudinary.uploader.upload",
        lambda file, public_id, overwrite, folder: {"version": 1},
    )
    monkeypatch.setattr(
        "src.services.upload.cloudinary.CloudinaryImage", DummyCloudinaryImage
    )

    result = upload_avatar(BytesIO(b"fake-image"), "user_1")

    assert result == "https://cdn.example/avatars/user_1.png"
