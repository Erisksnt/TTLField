"""add_audit_logs

Revision ID: bc3930636839
Revises: abb8cc2152ea
Create Date: 2026-05-21 22:38:32.873273

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bc3930636839'
down_revision: Union[str, Sequence[str], None] = 'abb8cc2152ea'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # deleted_at and its index are created by manual_add_soft_delete.


def downgrade() -> None:
    """Downgrade schema."""
    # Keep the soft-delete column owned by manual_add_soft_delete.
