from datetime import date, timedelta
from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import Contact
from src.schemas.schemas import ContactModel, ContactUpdate


class ContactRepository:
    """Persistence operations for contacts."""

    def __init__(self, session: AsyncSession):
        self.db = session

    async def get_contacts(
        self,
        skip: int,
        limit: int,
        user_id: int,  # ✨ додано
        first_name: str | None = None,
        last_name: str | None = None,
        email: str | None = None,
    ) -> List[Contact]:
        """
        Return paginated contacts filtered by owner and optional fields.

        Args:
            skip (int): The number of contacts to skip.
            limit (int): The maximum number of contacts to return.
            user_id (int): The ID of the owner.
            first_name (str | None, optional): Filter by first name. Defaults to None.
            last_name (str | None, optional): Filter by last name. Defaults to None.
            email (str | None, optional): Filter by email. Defaults to None.

        Returns:
            List[Contact]: A list of contacts matching the criteria.
        """

        stmt = select(Contact).filter_by(user_id=user_id)  # ✨

        if first_name:
            stmt = stmt.where(Contact.first_name.ilike(f"%{first_name}%"))
        if last_name:
            stmt = stmt.where(Contact.last_name.ilike(f"%{last_name}%"))
        if email:
            stmt = stmt.where(Contact.email.ilike(f"%{email}%"))

        stmt = stmt.offset(skip).limit(limit)
        contacts = await self.db.execute(stmt)
        return contacts.scalars().all()

    async def get_upcoming_birthdays(
        self, user_id: int, days: int = 7
    ) -> List[Contact]:
        """
        Return contacts whose birthdays fall within the requested window.

        Args:
            user_id (int): The ID of the owner.
            days (int, optional): The number of days to check ahead. Defaults to 7.

        Returns:
            List[Contact]: A list of contacts with upcoming birthdays.
        """

        stmt = select(Contact).filter_by(user_id=user_id)  # ✨
        contacts = await self.db.execute(stmt)
        today = date.today()
        end_date = today + timedelta(days=days - 1)

        upcoming_birthdays: List[Contact] = []

        for contact in contacts.scalars().all():
            next_birthday = self._get_next_birthday(contact.birthday, today)
            if today <= next_birthday <= end_date:
                upcoming_birthdays.append(contact)

        return upcoming_birthdays

    @staticmethod
    def _get_next_birthday(birthday: date, today: date) -> date:
        """
        Calculate the next birthday date for a contact.

        Args:
            birthday (date): The contact's date of birth.
            today (date): The current date.

        Returns:
            date: The next occurrence of the contact's birthday.
        """

        year = today.year
        try:
            next_birthday = birthday.replace(year=year)
        except ValueError:
            next_birthday = date(year, 2, 28)
        if next_birthday < today:
            try:
                next_birthday = birthday.replace(year=year + 1)
            except ValueError:
                next_birthday = date(year + 1, 2, 28)
        return next_birthday

    async def get_contact_by_id(self, contact_id: int, user_id: int) -> Contact | None:
        """
        Return a single contact that belongs to the owner.

        Args:
            contact_id (int): The ID of the contact to retrieve.
            user_id (int): The ID of the owner.

        Returns:
            Contact | None: The contact object if found, otherwise None.
        """

        stmt = select(Contact).filter_by(id=contact_id, user_id=user_id)  # ✨
        contact = await self.db.execute(stmt)
        return contact.scalar_one_or_none()

    async def create_contact(
        self,
        body: ContactModel,
        user_id: int,
    ) -> Contact:
        """
        Persist a new contact for the owner.

        Args:
            body (ContactModel): The contact details to create.
            user_id (int): The ID of the owner.

        Returns:
            Contact: The newly created contact object.
        """

        contact = Contact(
            **body.model_dump(exclude_unset=True),
            user_id=user_id,
        )  # ✨
        self.db.add(contact)
        await self.db.commit()
        await self.db.refresh(contact)
        return contact

    async def remove_contact(
        self,
        contact_id: int,
        user_id: int,
    ) -> Contact | None:
        """
        Delete a contact if it belongs to the owner.

        Args:
            contact_id (int): The ID of the contact to delete.
            user_id (int): The ID of the owner.

        Returns:
            Contact | None: The deleted contact object if successful, otherwise None.
        """

        contact = await self.get_contact_by_id(contact_id, user_id)
        if contact:
            await self.db.delete(contact)
            await self.db.commit()
        return contact

    async def replace_contact(
        self, contact_id: int, body: ContactModel, user_id: int
    ) -> Contact | None:
        """
        Fully replace a contact if it belongs to the owner.

        Args:
            contact_id (int): The ID of the contact to replace.
            body (ContactModel): The new contact details.
            user_id (int): The ID of the owner.

        Returns:
            Contact | None: The updated contact object if successful, otherwise None.
        """

        contact = await self.get_contact_by_id(contact_id, user_id)
        if contact:
            for key, value in body.model_dump().items():
                setattr(contact, key, value)
            await self.db.commit()
            await self.db.refresh(contact)
        return contact

    async def patch_contact(
        self, contact_id: int, body: ContactUpdate, user_id: int
    ) -> Contact | None:
        """
        Partially update a contact if it belongs to the owner.

        Args:
            contact_id (int): The ID of the contact to update.
            body (ContactUpdate): The fields to update.
            user_id (int): The ID of the owner.

        Returns:
            Contact | None: The updated contact object if successful, otherwise None.
        """

        contact = await self.get_contact_by_id(contact_id, user_id)
        if contact:
            for key, value in body.model_dump(
                exclude_unset=True, exclude_none=True
            ).items():
                setattr(contact, key, value)
            await self.db.commit()
            await self.db.refresh(contact)
        return contact
