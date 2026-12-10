"""Face Authentication tables: biometric_consents, face_enrollments, face_templates,
face_challenges, face_auth_attempts, and user_devices.is_kiosk.

Revision ID: 0003_face_auth
Revises: 0002_inventory
Create Date: 2026-12-09
"""

from collections.abc import Sequence

import sqlalchemy as sa

import app.models  # noqa: F401
from alembic import op
from app.config.database import Base

revision: str = "0003_face_auth"
down_revision: str | Sequence[str] | None = "0002_inventory"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

NEW_TABLES = [
    "biometric_consents",
    "face_enrollments",
    "face_templates",
    "face_challenges",
    "face_auth_attempts",
]


def upgrade() -> None:
    bind = op.get_bind()
    tables = [Base.metadata.tables[name] for name in NEW_TABLES]
    Base.metadata.create_all(bind=bind, tables=tables, checkfirst=True)

    inspector = sa.inspect(bind)
    existing_cols = {c["name"] for c in inspector.get_columns("user_devices")}
    if "is_kiosk" not in existing_cols:
        op.add_column(
            "user_devices",
            sa.Column("is_kiosk", sa.Boolean(), nullable=False, server_default=sa.false()),
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_cols = {c["name"] for c in inspector.get_columns("user_devices")}
    if "is_kiosk" in existing_cols:
        with op.batch_alter_table("user_devices") as batch_op:
            batch_op.drop_column("is_kiosk")

    tables = [Base.metadata.tables[name] for name in reversed(NEW_TABLES)]
    Base.metadata.drop_all(bind=bind, tables=tables, checkfirst=True)
