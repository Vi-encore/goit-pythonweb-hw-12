"""Integration tests for contact routes."""

from __future__ import annotations

from datetime import date

import pytest

from src.repository.contacts import ContactRepository
from src.repository.users import UserRepository
from src.schemas.schemas import ContactModel
from src.services.auth import create_access_token, hash_password


@pytest.mark.asyncio
async def test_contacts_routes_are_scoped_to_the_authenticated_user(
    client, session_factory
):
    """Ensure contact routes only expose the owner's data."""

    async with session_factory() as session:
        user_repo = UserRepository(session)
        owner = await user_repo.create_user(
            username="owner",
            email="owner@example.com",
            hashed_password=hash_password("password123"),
        )
        await user_repo.verify_user(owner)
        other = await user_repo.create_user(
            username="other",
            email="other@example.com",
            hashed_password=hash_password("password123"),
        )
        await user_repo.verify_user(other)

        contact_repo = ContactRepository(session)
        await contact_repo.create_contact(
            body=ContactModel(
                first_name="Owner",
                last_name="Contact",
                email="owner-contact@example.com",
                phone="123456789",
                birthday=date.today(),
            ),
            user_id=owner.id,
        )
        await contact_repo.create_contact(
            body=ContactModel(
                first_name="Other",
                last_name="Contact",
                email="other-contact@example.com",
                phone="987654321",
                birthday=date.today(),
            ),
            user_id=other.id,
        )

    token = create_access_token({"sub": "owner@example.com"})

    list_response = await client.get(
        "/api/contacts/",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    create_response = await client.post(
        "/api/contacts/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "first_name": "New",
            "last_name": "Contact",
            "email": "new@example.com",
            "phone": "111222333",
            "birthday": "2000-01-01",
            "additional_data": "created in test",
        },
    )
    assert create_response.status_code == 201
    assert create_response.json()["user_id"] is not None
