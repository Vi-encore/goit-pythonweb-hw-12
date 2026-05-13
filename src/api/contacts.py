from typing import List

from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.db import get_db
from src.database.models import User
from src.schemas.schemas import ContactResponse, ContactUpdate, ContactModel
from src.services.contacts import ContactService
from src.services.auth import get_current_user

router = APIRouter(prefix="/contacts", tags=["contacts"])
CONTACT_NOT_FOUND = "Contact not found"


@router.get("/", response_model=List[ContactResponse])
async def read_contacts(
    skip: int = 0,
    limit: int = 100,
    first_name: str | None = None,
    last_name: str | None = None,
    email: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),  # ✨
):
    """List contacts for the authenticated user."""

    contact_service = ContactService(db)
    contacts = await contact_service.get_contacts(
        skip=skip,
        limit=limit,
        user_id=current_user.id,
        first_name=first_name,
        last_name=last_name,
        email=email,
    )
    return contacts


@router.get("/birthdays", response_model=List[ContactResponse])
async def read_upcoming_birthdays(
    days: int = 7,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),  # ✨
):
    """List upcoming birthdays for the authenticated user."""

    contact_service = ContactService(db)
    return await contact_service.get_upcoming_birthdays(current_user.id, days)


@router.get("/{contact_id}", response_model=ContactResponse)
async def read_contact(
    contact_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),  # ✨
):
    """Return one contact owned by the authenticated user."""

    contact_service = ContactService(db)
    contact = await contact_service.get_contact(contact_id, current_user.id)
    if contact is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=CONTACT_NOT_FOUND
        )
    return contact


@router.post(
    "/",
    response_model=ContactResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_contact(
    body: ContactModel,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),  # ✨
):
    """Create a contact for the authenticated user."""

    contact_service = ContactService(db)
    return await contact_service.create_contact(body, current_user.id)


@router.put("/{contact_id}", response_model=ContactResponse)
async def update_contact(
    body: ContactModel,
    contact_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),  # ✨
):
    """Replace a contact owned by the authenticated user."""

    contact_service = ContactService(db)
    contact = await contact_service.replace_contact(contact_id, body, current_user.id)
    if contact is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=CONTACT_NOT_FOUND
        )
    return contact


@router.patch("/{contact_id}", response_model=ContactResponse)
async def patch_contact(
    body: ContactUpdate,
    contact_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),  # ✨
):
    """Partially update a contact owned by the authenticated user."""

    contact_service = ContactService(db)
    contact = await contact_service.patch_contact(contact_id, body, current_user.id)
    if contact is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=CONTACT_NOT_FOUND
        )
    return contact


@router.delete("/{contact_id}", response_model=ContactResponse)
async def remove_contact(
    contact_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),  # ✨
):
    """Delete a contact owned by the authenticated user."""

    contact_service = ContactService(db)
    contact = await contact_service.remove_contact(contact_id, current_user.id)
    if contact is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=CONTACT_NOT_FOUND
        )
    return contact
