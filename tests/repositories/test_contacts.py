"""Unit tests for the contact repository."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from src.repository.contacts import ContactRepository
from src.repository.users import UserRepository
from src.schemas.schemas import ContactModel, ContactUpdate


@pytest.mark.asyncio
async def test_contact_repository_filters_and_mutations(session_factory):
    """Exercise the main contact repository operations."""

    async with session_factory() as session:
        user_repo = UserRepository(session)
        owner = await user_repo.create_user(
            username="owner",
            email="owner@example.com",
            hashed_password="hash",
        )
        other = await user_repo.create_user(
            username="other",
            email="other@example.com",
            hashed_password="hash",
        )

        repo = ContactRepository(session)
        contact = await repo.create_contact(
            ContactModel(
                first_name="John",
                last_name="Doe",
                email="john@example.com",
                phone="123456789",
                birthday=date.today() + timedelta(days=2),
                additional_data="notes",
            ),
            owner.id,
        )
        await repo.create_contact(
            ContactModel(
                first_name="Jane",
                last_name="Other",
                email="jane@example.com",
                phone="987654321",
                birthday=date.today() + timedelta(days=10),
            ),
            other.id,
        )

        contacts = await repo.get_contacts(0, 100, owner.id)
        birthdays = await repo.get_upcoming_birthdays(owner.id, days=7)
        fetched = await repo.get_contact_by_id(contact.id, owner.id)
        updated = await repo.patch_contact(
            contact.id,
            ContactUpdate(first_name="Johnny"),
            owner.id,
        )
        assert updated is not None
        assert updated.first_name == "Johnny"

        replaced = await repo.replace_contact(
            contact.id,
            ContactModel(
                first_name="Jack",
                last_name="Doe",
                email="jack@example.com",
                phone="111222333",
                birthday=date.today() + timedelta(days=3),
                additional_data=None,
            ),
            owner.id,
        )
        removed = await repo.remove_contact(contact.id, owner.id)

        assert len(contacts) == 1
        assert birthdays[0].id == contact.id
        assert fetched is not None
        assert replaced is not None
        assert replaced.email == "jack@example.com"
        assert removed is not None
