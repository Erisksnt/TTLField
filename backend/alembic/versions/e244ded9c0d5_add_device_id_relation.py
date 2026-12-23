"""add_device_id_relation

Revision ID: e244ded9c0d5
Revises: bc3930636839
Create Date: 2026-05-25 22:44:39.428380

"""
from typing import Sequence, Union


revision: str = "e244ded9c0d5"
down_revision: Union[str, Sequence[str], None] = "bc3930636839"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """The initial migration already creates all schemas owned here."""


def downgrade() -> None:
    """Keep the initial migration as the schema owner."""
