from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import User


class UserRepository:
    """Persistence operations for user records."""

    def __init__(self, session: AsyncSession):
        self.db = session

    async def get_user_by_id(self, user_id: int) -> User | None:
        """
        Return a user by primary key.

        Args:
            user_id (int): The primary key of the user.

        Returns:
            User | None: The user object if found, otherwise None.
        """

        stmt = select(User).filter_by(id=user_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_user_by_email(self, email: str) -> User | None:
        """
        Return a user by email address.

        Args:
            email (str): The email address of the user.

        Returns:
            User | None: The user object if found, otherwise None.
        """

        stmt = select(User).filter_by(email=email)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_user(
        self,
        username: str,
        email: str,
        hashed_password: str,
        role: str = "user",
    ) -> User:
        """
        Create and persist a new user.

        Args:
            username (str): The username of the new user.
            email (str): The email address of the new user.
            hashed_password (str): The hashed password.
            role (str, optional): The role of the user. Defaults to "user".

        Returns:
            User: The newly created user object.
        """

        user = User(
            username=username,
            email=email,
            hashed_password=hashed_password,
            role=role,
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def verify_user(self, user: User) -> User:
        """
        Mark a user as email verified.

        Args:
            user (User): The user object to update.

        Returns:
            User: The updated user object with is_verified set to True.
        """

        user.is_verified = True
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def update_avatar(self, user: User, avatar_url: str) -> User:
        """
        Persist a new avatar URL for the user.

        Args:
            user (User): The user object to update.
            avatar_url (str): The new avatar URL.

        Returns:
            User: The updated user object.
        """

        user.avatar = avatar_url
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def update_password(self, user: User, hashed_password: str) -> User:
        """
        Persist a new password hash for the user.

        Args:
            user (User): The user object to update.
            hashed_password (str): The new hashed password.

        Returns:
            User: The updated user object.
        """

        user.hashed_password = hashed_password
        await self.db.commit()
        await self.db.refresh(user)
        return user
