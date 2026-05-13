from sqlalchemy.ext.asyncio import AsyncSession

from src.repository.contacts import ContactRepository
from src.schemas.schemas import ContactModel, ContactUpdate


class ContactService:
    """Service layer for contact operations."""

    def __init__(self, db: AsyncSession):
        self.contact_repository = ContactRepository(db)

    async def create_contact(self, body: ContactModel, user_id: int):
        """Create a contact for the given user."""

        return await self.contact_repository.create_contact(body, user_id)

    async def get_contacts(
        self,
        skip: int,
        limit: int,
        user_id: int,
        first_name: str | None = None,
        last_name: str | None = None,
        email: str | None = None,
    ):
        """Return filtered contacts for the given user."""

        return await self.contact_repository.get_contacts(
            skip, limit, user_id, first_name, last_name, email
        )

    async def get_upcoming_birthdays(self, user_id: int, days: int = 7):
        """Return user contacts with birthdays in the next N days."""

        return await self.contact_repository.get_upcoming_birthdays(
            user_id,
            days,
        )

    async def get_contact(self, contact_id: int, user_id: int):
        """Return a single contact if it belongs to the user."""

        return await self.contact_repository.get_contact_by_id(
            contact_id,
            user_id,
        )

    async def replace_contact(
        self,
        contact_id: int,
        body: ContactModel,
        user_id: int,
    ):
        """Replace an existing contact."""

        return await self.contact_repository.replace_contact(
            contact_id,
            body,
            user_id,
        )

    async def patch_contact(
        self,
        contact_id: int,
        body: ContactUpdate,
        user_id: int,
    ):
        """Partially update an existing contact."""

        return await self.contact_repository.patch_contact(
            contact_id,
            body,
            user_id,
        )

    async def remove_contact(self, contact_id: int, user_id: int):
        """Delete a contact owned by the user."""

        return await self.contact_repository.remove_contact(
            contact_id,
            user_id,
        )
