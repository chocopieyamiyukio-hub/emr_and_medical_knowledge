"""ပေးသွင်းသူ (Supplier), Purchase Order, Goods Receipt, Stock Take, OTC Sale နှင့်
Controlled Drug Register Models (SC-EMR-SRS-004-MY, FR-INV-001..013)။"""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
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

from app.config.database import GUID, Base


def utcnow() -> datetime:
    """UTC timezone-aware လက်ရှိအချိန် ပြန်ပေးခြင်း။"""
    return datetime.now(UTC)


class Supplier(Base):
    """ဆေးဝါးပေးသွင်းသူ Master ဇယား (FR-INV-001)။"""

    __tablename__ = "suppliers"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(200), index=True, nullable=False)
    contact_person: Mapped[str | None] = mapped_column(String(200), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(40), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    payment_terms: Mapped[str | None] = mapped_column(String(120), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )


class PurchaseOrder(Base):
    """Purchase Order (DRAFT → SUBMITTED → PARTIALLY_RECEIVED → RECEIVED / CANCELLED) (FR-INV-002)။"""

    __tablename__ = "purchase_orders"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    po_number: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    supplier_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("suppliers.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    status: Mapped[str] = mapped_column(String(32), default="DRAFT", index=True, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    items: Mapped[list[PurchaseOrderItem]] = relationship(
        back_populates="purchase_order", cascade="all, delete-orphan"
    )


class PurchaseOrderItem(Base):
    """Purchase Order ပါ ဆေးဝါးတစ်ခုချင်း၏ မှာယူ/လက်ခံ ပမာဏ။"""

    __tablename__ = "purchase_order_items"
    __table_args__ = (
        CheckConstraint("qty_ordered > 0", name="ck_po_items_qty_pos"),
        CheckConstraint("qty_received >= 0", name="ck_po_items_received_nonneg"),
        CheckConstraint("unit_cost >= 0", name="ck_po_items_cost_nonneg"),
    )

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    purchase_order_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("purchase_orders.id", ondelete="CASCADE"), index=True, nullable=False
    )
    medicine_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("medicines.id", ondelete="RESTRICT"), nullable=False
    )
    qty_ordered: Mapped[int] = mapped_column(Integer, nullable=False)
    qty_received: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    unit_cost: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), default=Decimal("0.00"), nullable=False
    )

    purchase_order: Mapped[PurchaseOrder] = relationship(back_populates="items")


class GoodsReceipt(Base):
    """ပစ္စည်းလက်ခံ (GRN) မှတ်တမ်း (FR-INV-003)။"""

    __tablename__ = "goods_receipts"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    grn_number: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    purchase_order_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("purchase_orders.id", ondelete="SET NULL"), index=True, nullable=True
    )
    supplier_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("suppliers.id", ondelete="SET NULL"), nullable=True
    )
    supplier_invoice_no: Mapped[str | None] = mapped_column(String(80), nullable=True)
    received_by: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    items: Mapped[list[GoodsReceiptItem]] = relationship(
        back_populates="goods_receipt", cascade="all, delete-orphan"
    )


class GoodsReceiptItem(Base):
    """GRN တစ်ခုချင်းစီ၏ Batch / Expiry / Cost အသေးစိတ်။"""

    __tablename__ = "goods_receipt_items"
    __table_args__ = (CheckConstraint("quantity > 0", name="ck_grn_items_qty_pos"),)

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    goods_receipt_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("goods_receipts.id", ondelete="CASCADE"), index=True, nullable=False
    )
    purchase_order_item_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("purchase_order_items.id", ondelete="SET NULL"), nullable=True
    )
    medicine_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("medicines.id", ondelete="RESTRICT"), nullable=False
    )
    batch_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("medicine_batches.id", ondelete="RESTRICT"), nullable=False
    )
    batch_number: Mapped[str] = mapped_column(String(80), nullable=False)
    expiry_date: Mapped[date] = mapped_column(Date, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    goods_receipt: Mapped[GoodsReceipt] = relationship(back_populates="items")


class StockTake(Base):
    """Stock Take (Cycle Count) Session (IN_PROGRESS → SUBMITTED → APPROVED / CANCELLED) (FR-INV-008)။"""

    __tablename__ = "stock_takes"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    status: Mapped[str] = mapped_column(
        String(32), default="IN_PROGRESS", index=True, nullable=False
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    approved_by: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=True
    )
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    lines: Mapped[list[StockTakeLine]] = relationship(
        back_populates="stock_take", cascade="all, delete-orphan"
    )


class StockTakeLine(Base):
    """Batch တစ်ခုချင်းစီ၏ System Qty (Snapshot) နှင့် ရေတွက်ရရှိသော Qty။"""

    __tablename__ = "stock_take_lines"
    __table_args__ = (
        CheckConstraint(
            "counted_qty IS NULL OR counted_qty >= 0", name="ck_stock_take_lines_counted_nonneg"
        ),
    )

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    stock_take_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("stock_takes.id", ondelete="CASCADE"), index=True, nullable=False
    )
    medicine_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("medicines.id", ondelete="RESTRICT"), nullable=False
    )
    batch_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("medicine_batches.id", ondelete="RESTRICT"), nullable=False
    )
    system_qty: Mapped[int] = mapped_column(Integer, nullable=False)
    counted_qty: Mapped[int | None] = mapped_column(Integer, nullable=True)
    note: Mapped[str | None] = mapped_column(String(255), nullable=True)

    stock_take: Mapped[StockTake] = relationship(back_populates="lines")


class OtcSale(Base):
    """ဆေးညွှန်းမလိုသော (OTC) Walk-in ရောင်းချမှု (FR-INV-010)။"""

    __tablename__ = "otc_sales"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    sale_number: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    patient_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("patients.id", ondelete="SET NULL"), index=True, nullable=True
    )
    customer_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    total_amount: Mapped[Decimal] = mapped_column(
        Numeric(14, 2), default=Decimal("0.00"), nullable=False
    )
    # Module C (Billing) မှ Invoice ချိတ်ဆက်သည်အထိ UNBILLED
    billing_status: Mapped[str] = mapped_column(String(32), default="UNBILLED", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="COMPLETED", nullable=False)
    sold_by: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    items: Mapped[list[OtcSaleItem]] = relationship(
        back_populates="sale", cascade="all, delete-orphan"
    )


class OtcSaleItem(Base):
    """OTC ရောင်းချမှု Item (Batch တစ်ခုစီအလိုက် FEFO Draw)။"""

    __tablename__ = "otc_sale_items"
    __table_args__ = (CheckConstraint("quantity > 0", name="ck_otc_items_qty_pos"),)

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    sale_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("otc_sales.id", ondelete="CASCADE"), index=True, nullable=False
    )
    medicine_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("medicines.id", ondelete="RESTRICT"), nullable=False
    )
    batch_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("medicine_batches.id", ondelete="SET NULL"), nullable=True
    )
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)

    sale: Mapped[OtcSale] = relationship(back_populates="items")


class ControlledDrugRegisterEntry(Base):
    """Controlled Drug အဝင်/အထွက် Register (Running Balance ပါ) (FR-INV-013)။"""

    __tablename__ = "controlled_drug_register"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    medicine_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("medicines.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    batch_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("medicine_batches.id", ondelete="SET NULL"), nullable=True
    )
    inventory_transaction_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("inventory_transactions.id", ondelete="RESTRICT"), nullable=False
    )
    patient_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("patients.id", ondelete="SET NULL"), nullable=True
    )
    prescription_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("prescriptions.id", ondelete="SET NULL"), nullable=True
    )
    qty_delta: Mapped[int] = mapped_column(Integer, nullable=False)
    balance_after: Mapped[int] = mapped_column(Integer, nullable=False)
    actor_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    note: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
