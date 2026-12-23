"""add_soft_delete_to_geofences

Revision ID: e01e7607ff49
Revises: 1edda3c32357
Create Date: 2026-05-27 00:29:19.957671

"""
from typing import Sequence, Union


revision: str = "e01e7607ff49"
down_revision: Union[str, Sequence[str], None] = "1edda3c32357"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Soft-delete columns and indexes are created by manual_add_soft_delete."""


def downgrade() -> None:
    """Keep soft-delete ownership with manual_add_soft_delete."""
