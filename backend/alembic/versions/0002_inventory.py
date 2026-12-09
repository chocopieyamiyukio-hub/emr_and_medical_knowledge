"""Phase 2 Module A: Pharmacy & Inventory (Suppliers, PO, GRN, Stock Take, OTC, Controlled Register)
နှင့် Phase 2 Roles (PHARMACIST, LAB_TECH, CASHIER)။

Revision ID: 0002_inventory
Revises: 0001_initial_schema
Create Date: 2026-12-08

`0001_initial_schema` သည် လက်ရှိ Models များမှ `create_all` ပြုလုပ်သဖြင့် Database အသစ်တွင်
ဤ Columns/Tables များ ရှိပြီးဖြစ်နိုင်သည်။ ထို့ကြောင့် ဤ Migration ကို Idempotent (checkfirst) ရေးထားသည်။
"""

from collections.abc import Sequence
from uuid import uuid4

import sqlalchemy as sa

import app.models  # noqa: F401
from alembic import op
from app.config.database import GUID, Base

revision: str = "0002_inventory"
down_revision: str | Sequence[str] | None = "0001_initial_schema"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


NEW_ROLES = [
    ("PHARMACIST", "Clinic Pharmacist / Dispenser"),
    ("LAB_TECH", "Laboratory Technician"),
    ("CASHIER", "Billing Cashier"),
]

NEW_TABLES = [
    "suppliers",
    "purchase_orders",
    "purchase_order_items",
    "goods_receipts",
    "goods_receipt_items",
    "stock_takes",
    "stock_take_lines",
    "otc_sales",
    "otc_sale_items",
    "controlled_drug_register",
]

NEW_COLUMNS: dict[str, list[sa.Column[object]]] = {
    "medicines": [
        sa.Column("barcode", sa.String(64), nullable=True),
        sa.Column("is_otc", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("is_controlled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("category", sa.String(80), nullable=True),
    ],
    "medicine_batches": [
        sa.Column("cost_price", sa.Numeric(12, 2), nullable=True),
        sa.Column("selling_price", sa.Numeric(12, 2), nullable=True),
        sa.Column("supplier_id", GUID(), nullable=True),
        sa.Column("is_quarantined", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=True),
    ],
    "inventory_transactions": [
        sa.Column("reference_type", sa.String(40), nullable=True),
        sa.Column("reference_id", GUID(), nullable=True),
    ],
}


def upgrade() -> None:
    bind = op.get_bind()
    dialect = bind.dialect.name

    # 1) New tables (FK order ကို metadata က စီစဉ်ပေးသည်)
    tables = [Base.metadata.tables[name] for name in NEW_TABLES]
    Base.metadata.create_all(bind=bind, tables=tables, checkfirst=True)

    # 2) New columns on existing tables (မရှိသေးမှသာ)
    inspector = sa.inspect(bind)
    for table_name, columns in NEW_COLUMNS.items():
        existing = {c["name"] for c in inspector.get_columns(table_name)}
        for column in columns:
            if column.name not in existing:
                op.add_column(table_name, column.copy())

    inspector = sa.inspect(bind)
    med_indexes = {ix["name"] for ix in inspector.get_indexes("medicines")}
    if "ix_medicines_barcode" not in med_indexes:
        op.create_index("ix_medicines_barcode", "medicines", ["barcode"], unique=True)
    txn_indexes = {ix["name"] for ix in inspector.get_indexes("inventory_transactions")}
    if "ix_inventory_transactions_reference_id" not in txn_indexes:
        op.create_index(
            "ix_inventory_transactions_reference_id", "inventory_transactions", ["reference_id"]
        )
    if dialect == "postgresql":
        fks = {fk["name"] for fk in inspector.get_foreign_keys("medicine_batches")}
        if "fk_medicine_batches_supplier_id" not in fks and not any(
            fk.get("referred_table") == "suppliers"
            for fk in inspector.get_foreign_keys("medicine_batches")
        ):
            op.create_foreign_key(
                "fk_medicine_batches_supplier_id",
                "medicine_batches",
                "suppliers",
                ["supplier_id"],
                ["id"],
                ondelete="SET NULL",
            )

    # 3) Phase 2 Roles Seed
    for code, desc in NEW_ROLES:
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

    # 4) Batch-as-truth backfill: medicines.stock_qty = SUM(batch_qty) (batch-tracked only)
    bind.execute(
        sa.text(
            "UPDATE medicines SET stock_qty = ("
            "  SELECT COALESCE(SUM(b.batch_qty), 0) FROM medicine_batches b "
            "  WHERE b.medicine_id = medicines.id"
            ") WHERE EXISTS (SELECT 1 FROM medicine_batches b2 WHERE b2.medicine_id = medicines.id)"
        )
    )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if bind.dialect.name == "postgresql":
        fks = {fk["name"] for fk in inspector.get_foreign_keys("medicine_batches")}
        if "fk_medicine_batches_supplier_id" in fks:
            op.drop_constraint("fk_medicine_batches_supplier_id", "medicine_batches")
    for table_name, columns in NEW_COLUMNS.items():
        existing = {c["name"] for c in inspector.get_columns(table_name)}
        with op.batch_alter_table(table_name) as batch_op:
            for column in columns:
                if column.name in existing:
                    batch_op.drop_column(column.name)
    tables = [Base.metadata.tables[name] for name in reversed(NEW_TABLES)]
    Base.metadata.drop_all(bind=bind, tables=tables, checkfirst=True)
