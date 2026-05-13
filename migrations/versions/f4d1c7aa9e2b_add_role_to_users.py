"""Add role to users

Revision ID: f4d1c7aa9e2b
Revises: c08b968315d2
Create Date: 2026-05-13 00:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "f4d1c7aa9e2b"
down_revision: Union[str, Sequence[str], None] = "c08b968315d2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "role", sa.String(length=20), nullable=False, server_default="user"
            )
        )


def downgrade() -> None:
    """Downgrade schema."""

    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.drop_column("role")
