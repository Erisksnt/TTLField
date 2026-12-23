"""add_address_to_geofences

Revision ID: 66ce9ad63a5d
Revises: e01e7607ff49
Create Date: 2026-06-05 19:59:02.777598

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '66ce9ad63a5d'
down_revision: Union[str, Sequence[str], None] = 'e01e7607ff49'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('geofences', sa.Column('address', sa.Text(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('geofences', 'address')
