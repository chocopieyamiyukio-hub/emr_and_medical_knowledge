"""ဆေးဝါး Catalog, Batch/Expiry, Prescriptions နှင့် ACID Inventory Ledger Models (FR-RX, FR-PHARM)။"""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import GUID, Base, JSONBType


def utcnow() -> datetime:
    """UTC timezone-aware လက်ရှိအချိန် ပြန်ပေးခြင်း။"""
    return datetime.now(UTC)


class Medicine(Base):
    """ဆေးဝါး Catalog နှင့် စျေးနှုန်း/လက်ကျန် ဇယား (FR-PHARM-001..005)။"""

    __tablename__ = "medicines"
    __table_args__ = (
        CheckConstraint("unit_price >= 0", name="ck_medicines_unit_price_nonneg"),
        CheckConstraint("stock_qty >= 0", name="ck_medicines_stock_qty_nonneg"),
        CheckConstraint("reorder_level >= 0", name="ck_medicines_reorder_nonneg"),
    )

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(200), index=True, nullable=False)
    generic_name: Mapped[str] = mapped_column(String(200), index=True, nullable=False)
    strength: Mapped[str] = mapped_column(String(80), nullable=False)
    formulation: Mapped[str] = mapped_column(String(80), nullable=False)
    unit: Mapped[str] = mapped_column(String(40), default="tablet", nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), default=Decimal("0.00"), nullable=False
    )
    stock_qty: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    reorder_level: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    # Phase 2 (FR-INV-011, FR-INV-013): Barcode, OTC / Controlled flags, Category
    barcode: Mapped[str | None] = mapped_column(String(64), unique=True, index=True, nullable=True)
    is_otc: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_controlled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    category: Mapped[str | None] = mapped_column(String(80), nullable=True)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    batches: Mapped[list[MedicineBatch]] = relationship(
        back_populates="medicine", cascade="all, delete-orphan"
    )


class MedicineBatch(Base):
    """ဆေးဝါး Batch Number နှင့် သက်တမ်းကုန်ဆုံးရက် ခြေရာခံဇယား (FR-PHARM-006)။"""

    __tablename__ = "medicine_batches"
    __table_args__ = (
        CheckConstraint("batch_qty >= 0", name="ck_medicine_batches_qty_nonneg"),
    )

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    medicine_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("medicines.id", ondelete="CASCADE"), index=True, nullable=False
    )
    batch_number: Mapped[str] = mapped_column(String(80), nullable=False)
    expiry_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    batch_qty: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    # Phase 2 (FR-INV-003, FR-INV-006): Cost / Selling price, Supplier, Quarantine
    cost_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    selling_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    supplier_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("suppliers.id", ondelete="SET NULL"), nullable=True
    )
    is_quarantined: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    received_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    medicine: Mapped[Medicine] = relationship(back_populates="batches")


class Prescription(Base):
    """ဆရာဝန်ခွင့်ပြုသော ဆေးညွှန်း (Prescription) ဇယား (FR-RX-001..009)။"""

    __tablename__ = "prescriptions"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    patient_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("patients.id", ondelete="CASCADE"), index=True, nullable=False
    )
    encounter_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("clinical_encounters.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    prescriber_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(40), default="DRAFT", index=True, nullable=False)
    allergy_warnings: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONBType, default=list, nullable=False
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    authorized_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    dispensed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    items: Mapped[list[PrescriptionItem]] = relationship(
        back_populates="prescription", cascade="all, delete-orphan"
    )


class PrescriptionItem(Base):
    """ဆေးညွှန်းတစ်ခုချင်းစီရှိ ဆေးဝါးနှင့် ပမာဏ အသေးစိတ်ဇယား (FR-RX-003)။"""

    __tablename__ = "prescription_items"
    __table_args__ = (
        CheckConstraint("duration_days > 0", name="ck_rx_item_duration_pos"),
        CheckConstraint("quantity > 0", name="ck_rx_item_quantity_pos"),
    )

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    prescription_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("prescriptions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    medicine_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("medicines.id", ondelete="RESTRICT"), nullable=False
    )
    dosage_instructions: Mapped[str] = mapped_column(String(200), nullable=False)
    route: Mapped[str] = mapped_column(String(60), default="ORAL", nullable=False)
    frequency: Mapped[str] = mapped_column(String(100), nullable=False)
    duration_days: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)

    prescription: Mapped[Prescription] = relationship(back_populates="items")


class DispensingRecord(Base):
    """ဆေးထုတ်ပေးမှု (Dispensing) မှတ်တမ်းဇယား (FR-PHARM-007)။"""

    __tablename__ = "dispensing_records"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    prescription_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("prescriptions.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    dispensed_by: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(32), default="DISPENSED", nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    dispensed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )


class InventoryTransaction(Base):
    """ဆေးဆိုင်လက်ကျန် အဝင်/အထွက်/ပြင်ဆင်မှု Ledger ဇယား (FR-PHARM-003, FR-PHARM-010)။"""

    __tablename__ = "inventory_transactions"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    medicine_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("medicines.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    batch_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("medicine_batches.id", ondelete="SET NULL"), nullable=True
    )
    prescription_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("prescriptions.id", ondelete="SET NULL"), nullable=True
    )
    actor_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    txn_type: Mapped[str] = mapped_column(String(32), nullable=False)
    qty_delta: Mapped[int] = mapped_column(Integer, nullable=False)
    balance_after: Mapped[int] = mapped_column(Integer, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    # Phase 2: Source document link (GOODS_RECEIPT, OTC_SALE, STOCK_TAKE, WRITE_OFF, ...)
    reference_type: Mapped[str | None] = mapped_column(String(40), nullable=True)
    reference_id: Mapped[UUID | None] = mapped_column(GUID(), index=True, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )


class StockBalance(Base):
    """ဆေးဝါးတစ်ခုချင်းစီ၏ Dispensable (non-expired, non-quarantined) Stock Cache (Section 6.2)။

    Phase 2: `MedicineBatch.batch_qty` သည် Source of Truth ဖြစ်ပြီး ဤဇယားကို
    `stock_ledger.sync_stock_cache()` မှ Transaction တစ်ခုတည်းအတွင်း ပြန်လည်တွက်ချက်သည်။
    """

    __tablename__ = "stock_balances"
    __table_args__ = (
        CheckConstraint("available_qty >= 0", name="ck_stock_balances_nonneg"),
    )

    medicine_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("medicines.id", ondelete="CASCADE"), primary_key=True
    )
    available_qty: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )
