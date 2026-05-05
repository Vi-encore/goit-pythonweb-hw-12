from sqlalchemy.ext.asyncio import AsyncSession

from src.repository.contacts import ContactRepository
from src.schemas.schemas import ContactModel, ContactUpdate


class ContactService:
    def __init__(self, db: AsyncSession):
        self.contact_repository = ContactRepository(db)

    async def create_contact(self, body: ContactModel, user_id: int):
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
        return await self.contact_repository.get_contacts(
            skip, limit, user_id, first_name, last_name, email
        )

    async def get_upcoming_birthdays(self, user_id: int, days: int = 7):
        return await self.contact_repository.get_upcoming_birthdays(user_id, days)

    async def get_contact(self, contact_id: int, user_id: int):
        return await self.contact_repository.get_contact_by_id(contact_id, user_id)

    async def replace_contact(self, contact_id: int, body: ContactModel, user_id: int):
        return await self.contact_repository.replace_contact(contact_id, body, user_id)

    async def patch_contact(self, contact_id: int, body: ContactUpdate, user_id: int):
        return await self.contact_repository.patch_contact(contact_id, body, user_id)

    async def remove_contact(self, contact_id: int, user_id: int):
        return await self.contact_repository.remove_contact(contact_id, user_id)
