"""remove_device_id_foreign_key

Revision ID: 1edda3c32357
Revises: 1f1992e99abc
Create Date: 2026-05-26 23:29:14.693797

"""
from typing import Sequence, Union


revision: str = "1edda3c32357"
down_revision: Union[str, Sequence[str], None] = "1f1992e99abc"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """The initial migration already owns the current schema."""


def downgrade() -> None:
    """Keep the initial migration as the schema owner."""
