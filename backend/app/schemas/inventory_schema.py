"""Supplier, Purchase Order, Goods Receipt, Expiry, Stock Take, Write-off, OTC Sale နှင့်
Inventory Report Schemas (SC-EMR-SRS-004-MY, FR-INV-001..013)။"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import Field, field_validator, model_validator

from app.schemas import ResponseSchema, StrictInputSchema, normalize_nfc

# ---------------------------------------------------------------- Suppliers (FR-INV-001)


class SupplierCreateRequest(StrictInputSchema):
    name: str = Field(..., min_length=1, max_length=200)
    contact_person: str | None = Field(default=None, max_length=200)
    phone: str | None = Field(default=None, max_length=40)
    email: str | None = Field(default=None, max_length=255)
    address: str | None = Field(default=None, max_length=1000)
    payment_terms: str | None = Field(default=None, max_length=120)

    @field_validator("name")
    @classmethod
    def _norm(cls, v: str) -> str:
        return normalize_nfc(v)


class SupplierUpdateRequest(StrictInputSchema):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    contact_person: str | None = Field(default=None, max_length=200)
    phone: str | None = Field(default=None, max_length=40)
    email: str | None = Field(default=None, max_length=255)
    address: str | None = Field(default=None, max_length=1000)
    payment_terms: str | None = Field(default=None, max_length=120)
    is_active: bool | None = None


class SupplierResponse(ResponseSchema):
    id: UUID
    name: str
    contact_person: str | None
    phone: str | None
    email: str | None
    address: str | None
    payment_terms: str | None
    is_active: bool
    created_at: datetime


# ---------------------------------------------------------------- Purchase Orders (FR-INV-002)


class PurchaseOrderItemInput(StrictInputSchema):
    medicine_id: UUID
    qty_ordered: int = Field(..., gt=0)
    unit_cost: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0.00"))


class PurchaseOrderCreateRequest(StrictInputSchema):
    supplier_id: UUID
    items: list[PurchaseOrderItemInput] = Field(..., min_length=1)
    notes: str | None = Field(default=None, max_length=1000)

    @model_validator(mode="after")
    def _unique_medicines(self) -> PurchaseOrderCreateRequest:
        ids = [i.medicine_id for i in self.items]
        if len(ids) != len(set(ids)):
            raise ValueError("Purchase Order တစ်ခုတွင် ဆေးဝါးတစ်မျိုးကို တစ်ကြောင်းသာ ထည့်ပါ။")
        return self


class GeneratePoFromLowStockRequest(StrictInputSchema):
    supplier_id: UUID
    notes: str | None = Field(default=None, max_length=1000)


class PurchaseOrderItemResponse(ResponseSchema):
    id: UUID
    medicine_id: UUID
    medicine_name: str | None = None
    qty_ordered: int
    qty_received: int
    unit_cost: Decimal


class PurchaseOrderResponse(ResponseSchema):
    id: UUID
    po_number: str
    supplier_id: UUID
    supplier_name: str | None = None
    status: str
    notes: str | None
    created_by: UUID
    submitted_at: datetime | None
    created_at: datetime
    total_cost: Decimal = Decimal("0.00")
    items: list[PurchaseOrderItemResponse] = Field(default_factory=list)


# ---------------------------------------------------------------- Goods Receipt (FR-INV-003, 004)


class GoodsReceiptItemInput(StrictInputSchema):
    medicine_id: UUID
    purchase_order_item_id: UUID | None = None
    batch_number: str = Field(..., min_length=1, max_length=80)
    expiry_date: date
    quantity: int = Field(..., gt=0)
    unit_cost: Decimal = Field(..., ge=Decimal("0.00"))
    selling_price: Decimal | None = Field(default=None, ge=Decimal("0.00"))


class GoodsReceiptCreateRequest(StrictInputSchema):
    purchase_order_id: UUID | None = None
    supplier_id: UUID | None = None
    supplier_invoice_no: str | None = Field(default=None, max_length=80)
    notes: str | None = Field(default=None, max_length=1000)
    items: list[GoodsReceiptItemInput] = Field(..., min_length=1)


class GoodsReceiptItemResponse(ResponseSchema):
    id: UUID
    medicine_id: UUID
    purchase_order_item_id: UUID | None
    batch_id: UUID
    batch_number: str
    expiry_date: date
    quantity: int
    unit_cost: Decimal


class GoodsReceiptResponse(ResponseSchema):
    id: UUID
    grn_number: str
    purchase_order_id: UUID | None
    supplier_id: UUID | None
    supplier_invoice_no: str | None
    received_by: UUID
    notes: str | None
    received_at: datetime
    total_cost: Decimal = Decimal("0.00")
    warnings: list[str] = Field(default_factory=list)
    items: list[GoodsReceiptItemResponse] = Field(default_factory=list)


# ---------------------------------------------------------------- Expiry / Low stock (FR-INV-006, 007)

ExpiryBucket = Literal["EXPIRED", "WITHIN_30", "WITHIN_60", "WITHIN_90", "OK"]


class ExpiryBatchResponse(ResponseSchema):
    batch_id: UUID
    medicine_id: UUID
    medicine_name: str
    batch_number: str
    expiry_date: date
    days_to_expiry: int
    batch_qty: int
    is_quarantined: bool
    bucket: ExpiryBucket
    value_at_cost: Decimal = Decimal("0.00")


class LowStockResponse(ResponseSchema):
    medicine_id: UUID
    medicine_name: str
    strength: str
    available_qty: int
    on_hand_qty: int
    reorder_level: int
    suggested_order_qty: int


class QuarantineResultResponse(ResponseSchema):
    quarantined_batches: int
    batch_ids: list[UUID] = Field(default_factory=list)


# ---------------------------------------------------------------- Write-off / Supplier return (FR-INV-009)

WriteOffReason = Literal["EXPIRED", "DAMAGED", "LOST", "RECALLED", "OTHER"]


class WriteOffRequest(StrictInputSchema):
    batch_id: UUID
    quantity: int = Field(..., gt=0)
    reason_code: WriteOffReason
    notes: str | None = Field(default=None, max_length=500)


class SupplierReturnRequest(StrictInputSchema):
    batch_id: UUID
    quantity: int = Field(..., gt=0)
    supplier_id: UUID | None = None
    reason: str = Field(..., min_length=3, max_length=500)


# ---------------------------------------------------------------- Stock Take (FR-INV-008)


class StockTakeCreateRequest(StrictInputSchema):
    medicine_ids: list[UUID] | None = None
    notes: str | None = Field(default=None, max_length=1000)


class StockTakeCountInput(StrictInputSchema):
    line_id: UUID
    counted_qty: int = Field(..., ge=0)
    note: str | None = Field(default=None, max_length=255)


class StockTakeCountRequest(StrictInputSchema):
    lines: list[StockTakeCountInput] = Field(..., min_length=1)


class StockTakeLineResponse(ResponseSchema):
    id: UUID
    medicine_id: UUID
    medicine_name: str | None = None
    batch_id: UUID
    batch_number: str | None = None
    system_qty: int
    counted_qty: int | None
    variance: int | None = None
    note: str | None


class StockTakeResponse(ResponseSchema):
    id: UUID
    status: str
    notes: str | None
    created_by: UUID
    approved_by: UUID | None
    submitted_at: datetime | None
    approved_at: datetime | None
    created_at: datetime
    total_variance_qty: int = 0
    lines: list[StockTakeLineResponse] = Field(default_factory=list)


# ---------------------------------------------------------------- OTC Sale (FR-INV-010)


class OtcSaleItemInput(StrictInputSchema):
    medicine_id: UUID
    quantity: int = Field(..., gt=0)


class OtcSaleCreateRequest(StrictInputSchema):
    patient_id: UUID | None = None
    customer_name: str | None = Field(default=None, max_length=200)
    items: list[OtcSaleItemInput] = Field(..., min_length=1)
    notes: str | None = Field(default=None, max_length=500)


class OtcSaleItemResponse(ResponseSchema):
    id: UUID
    medicine_id: UUID
    medicine_name: str | None = None
    batch_id: UUID | None
    quantity: int
    unit_price: Decimal
    line_total: Decimal


class OtcSaleResponse(ResponseSchema):
    id: UUID
    sale_number: str
    patient_id: UUID | None
    customer_name: str | None
    total_amount: Decimal
    billing_status: str
    status: str
    sold_by: UUID
    notes: str | None
    created_at: datetime
    items: list[OtcSaleItemResponse] = Field(default_factory=list)


# ---------------------------------------------------------------- Controlled register (FR-INV-013)


class ControlledRegisterEntryResponse(ResponseSchema):
    id: UUID
    medicine_id: UUID
    batch_id: UUID | None
    inventory_transaction_id: UUID
    patient_id: UUID | None
    prescription_id: UUID | None
    qty_delta: int
    balance_after: int
    actor_id: UUID
    note: str
    created_at: datetime


# ---------------------------------------------------------------- Reports (FR-INV-012)


class ValuationRow(ResponseSchema):
    medicine_id: UUID
    medicine_name: str
    on_hand_qty: int
    available_qty: int
    cost_value: Decimal
    retail_value: Decimal
    batches_missing_cost: int


class ValuationReportResponse(ResponseSchema):
    generated_at: datetime
    total_cost_value: Decimal
    total_retail_value: Decimal
    rows: list[ValuationRow] = Field(default_factory=list)


class MovementRow(ResponseSchema):
    medicine_id: UUID
    medicine_name: str
    txn_type: str
    txn_count: int
    total_qty: int


class MovementReportResponse(ResponseSchema):
    date_from: date
    date_to: date
    rows: list[MovementRow] = Field(default_factory=list)


class ExpiryLossRow(ResponseSchema):
    medicine_id: UUID
    medicine_name: str
    batch_id: UUID | None
    qty_written_off: int
    cost_value: Decimal


class ExpiryLossReportResponse(ResponseSchema):
    date_from: date
    date_to: date
    total_cost_value: Decimal
    rows: list[ExpiryLossRow] = Field(default_factory=list)
