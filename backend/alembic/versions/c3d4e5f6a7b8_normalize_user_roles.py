"""Normalize user roles to admin/viewer.

Revision ID: c3d4e5f6a7b8
Revises: a1b2c3d4e5f6
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c3d4e5f6a7b8"
down_revision: Union[str, Sequence[str], None] = "a1b2c3d4e5f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        sa.text(
            "UPDATE users SET role = 'viewer' "
            "WHERE role IS NULL OR role NOT IN ('admin', 'viewer')"
        )
    )
    op.create_check_constraint(
        "ck_users_role_admin_viewer",
        "users",
        "role IN ('admin', 'viewer')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_users_role_admin_viewer", "users", type_="check")
