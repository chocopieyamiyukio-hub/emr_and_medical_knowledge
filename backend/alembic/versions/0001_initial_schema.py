"""ကနဦး Database Schema, PostgreSQL Extensions, Immutability Triggers နှင့် Seed Data များ။

Revision ID: 0001_initial_schema
Revises: None
Create Date: 2026-12-03
"""

from collections.abc import Sequence
from uuid import uuid4

from alembic import op
import sqlalchemy as sa

from app.config.database import Base
import app.models  # noqa: F401

revision: str = "0001_initial_schema"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


DEFAULT_ROLES = [
    ("ADMIN", "Clinic Administrator"),
    ("DOCTOR", "General Practitioner / Family Medicine Doctor"),
    ("NURSE", "Registered / Clinic Nurse"),
    ("RECEPTIONIST", "Front Desk Receptionist"),
    ("PATIENT", "Registered Patient"),
]

DEFAULT_KNOWLEDGE_CATEGORIES = [
    ("diseases-conditions", "Diseases and Conditions", "အဖြစ်များသော ရောဂါများနှင့် နာတာရှည်အခြေအနေများ", 1),
    ("symptoms-warning-signs", "Symptoms and Warning Signs", "ရောဂါလက္ခဏာများနှင့် အရေးပေါ်သတိပြုဖွယ်ရာများ", 2),
    ("medicine-education", "Medicine Education", "ဆေးဝါးဆိုင်ရာ ဗဟုသုတ", 3),
    ("first-aid-emergency", "First Aid and Emergency Awareness", "ရှေးဦးသူနာပြုနှင့် အရေးပေါ်အခြေအနေ", 4),
    ("nutrition-lifestyle", "Nutrition and Lifestyle", "အာဟာရနှင့် ကျန်းမာသောနေထိုင်မှု", 5),
    ("preventive-healthcare", "Preventive Healthcare", "ကာကွယ်ရေးနှင့် ပြည်သူ့ကျန်းမာရေး", 6),
    ("maternal-child-health", "Maternal and Child Health", "မိခင်နှင့် ကလေးကျန်းမာရေး", 7),
    ("mental-health-wellbeing", "General Mental Health and Well-being", "စိတ်ကျန်းမာရေးနှင့် စိတ်ဖိစီးမှုဆိုင်ရာ ပညာပေး", 8),
]


def upgrade() -> None:
    bind = op.get_bind()
    dialect = bind.dialect.name

    # PostgreSQL Extensions (pgvector + pg_trgm) ဖွင့်လှစ်ခြင်း
    if dialect == "postgresql":
        op.execute("CREATE EXTENSION IF NOT EXISTS vector")
        op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    Base.metadata.create_all(bind=bind, checkfirst=True)

    # PostgreSQL Trigram, Full-Text, Vector Indexes နှင့် Immutable Audit Trigger ထည့်သွင်းခြင်း
    if dialect == "postgresql":
        op.execute(
            "CREATE INDEX IF NOT EXISTS ix_patients_full_name_trgm ON patients USING gin (full_name gin_trgm_ops)"
        )
        op.execute(
            "CREATE INDEX IF NOT EXISTS ix_knowledge_chunks_text_trgm ON knowledge_chunks USING gin (chunk_text gin_trgm_ops)"
        )
        op.execute(
            "CREATE INDEX IF NOT EXISTS ix_knowledge_chunks_fts ON knowledge_chunks USING gin (fts_vector)"
        )
        op.execute(
            "CREATE INDEX IF NOT EXISTS ix_knowledge_chunks_embedding ON knowledge_chunks USING hnsw (embedding vector_cosine_ops)"
        )
        op.execute(
            """
            CREATE OR REPLACE FUNCTION prevent_audit_log_mutation()
            RETURNS TRIGGER AS $$
            BEGIN
                RAISE EXCEPTION 'audit_logs is immutable: % is forbidden', TG_OP;
            END;
            $$ LANGUAGE plpgsql;
            """
        )
        op.execute(
            """
            DROP TRIGGER IF EXISTS trg_audit_logs_immutable ON audit_logs;
            CREATE TRIGGER trg_audit_logs_immutable
            BEFORE UPDATE OR DELETE ON audit_logs
            FOR EACH ROW EXECUTE FUNCTION prevent_audit_log_mutation();
            """
        )

    # Base Roles Seed ထည့်သွင်းခြင်း
    for code, desc in DEFAULT_ROLES:
        bind.execute(
            sa.text(
                "INSERT INTO roles (id, code, description) VALUES (:id, :code, :desc) "
                "ON CONFLICT (code) DO NOTHING"
            )
            if dialect == "postgresql"
            else sa.text(
                "INSERT OR IGNORE INTO roles (id, code, description) VALUES (:id, :code, :desc)"
            ),
            {"id": str(uuid4()), "code": code, "desc": desc},
        )

    # Knowledge Hub ကဏ္ဍ ၈ ခု Seed ထည့်သွင်းခြင်း (FR-KH-001..008)
    for slug, name_en, name_my, order_idx in DEFAULT_KNOWLEDGE_CATEGORIES:
        bind.execute(
            sa.text(
                "INSERT INTO knowledge_categories (id, slug, name_en, name_my, display_order) "
                "VALUES (:id, :slug, :name_en, :name_my, :display_order) "
                "ON CONFLICT (slug) DO NOTHING"
            )
            if dialect == "postgresql"
            else sa.text(
                "INSERT OR IGNORE INTO knowledge_categories (id, slug, name_en, name_my, display_order) "
                "VALUES (:id, :slug, :name_en, :name_my, :display_order)"
            ),
            {
                "id": str(uuid4()),
                "slug": slug,
                "name_en": name_en,
                "name_my": name_my,
                "display_order": order_idx,
            },
        )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute("DROP TRIGGER IF EXISTS trg_audit_logs_immutable ON audit_logs")
        op.execute("DROP FUNCTION IF EXISTS prevent_audit_log_mutation()")
    Base.metadata.drop_all(bind=bind, checkfirst=True)
