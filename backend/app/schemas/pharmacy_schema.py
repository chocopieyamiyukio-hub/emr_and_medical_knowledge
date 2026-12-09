"""Prescriptions, Medicine Catalog (`NUMERIC(12,2)`), Batches နှင့် ACID Dispensing Schemas (FR-RX, FR-PHARM)။"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import Field, field_validator

from app.schemas import ResponseSchema, StrictInputSchema, normalize_nfc


class MedicineCreateRequest(StrictInputSchema):
    """ဆေးဝါး Catalog အသစ်ထည့်သွင်းခြင်း Request (ADMIN - FR-PHARM-001, 002)။"""

    name: str = Field(..., min_length=1, max_length=200)
    generic_name: str = Field(..., min_length=1, max_length=200)
    strength: str = Field(..., min_length=1, max_length=80)
    formulation: str = Field(..., min_length=1, max_length=80)
    unit: str = Field(default="tablet", min_length=1, max_length=40)
    unit_price: Decimal = Field(..., ge=Decimal("0.00"))
    reorder_level: int = Field(default=10, ge=0)
    initial_stock_qty: int = Field(default=0, ge=0)
    batch_number: str | None = Field(default=None, max_length=80)
    expiry_date: date | None = None
    barcode: str | None = Field(default=None, min_length=4, max_length=64)
    is_otc: bool = False
    is_controlled: bool = False
    category: str | None = Field(default=None, max_length=80)

    @field_validator("name", "generic_name")
    @classmethod
    def _norm(cls, v: str) -> str:
        return normalize_nfc(v)


class MedicineUpdateRequest(StrictInputSchema):
    """ဆေးဝါး Catalog အချက်အလက် ပြင်ဆင်ခြင်း Request။"""

    name: str | None = Field(default=None, min_length=1, max_length=200)
    generic_name: str | None = Field(default=None, min_length=1, max_length=200)
    strength: str | None = Field(default=None, max_length=80)
    formulation: str | None = Field(default=None, max_length=80)
    unit: str | None = Field(default=None, max_length=40)
    unit_price: Decimal | None = Field(default=None, ge=Decimal("0.00"))
    reorder_level: int | None = Field(default=None, ge=0)
    barcode: str | None = Field(default=None, min_length=4, max_length=64)
    is_otc: bool | None = None
    is_controlled: bool | None = None
    category: str | None = Field(default=None, max_length=80)


class RestockRequest(StrictInputSchema):
    """Batch & Expiry ပါဝင်သော Stock ဖြည့်တင်းခြင်း Request (FR-PHARM-003, 006)။"""

    medicine_id: UUID
    batch_number: str = Field(..., min_length=1, max_length=80)
    expiry_date: date
    quantity: int = Field(..., gt=0)
    reason: str = Field(default="Stock restock receipt", min_length=2, max_length=500)
    cost_price: Decimal | None = Field(default=None, ge=Decimal("0.00"))


class StockAdjustRequest(StrictInputSchema):
    """Audited Stock Adjustment Request (FR-PHARM-003, FR-PHARM-010)။"""

    medicine_id: UUID
    batch_id: UUID | None = None
    qty_delta: int = Field(...)
    reason: str = Field(..., min_length=3, max_length=500)

    @field_validator("qty_delta")
    @classmethod
    def _nonzero_delta(cls, v: int) -> int:
        if v == 0:
            raise ValueError("qty_delta သည် သုညမဖြစ်ရပါ။")
        return v


class PrescriptionItemInput(StrictInputSchema):
    """ဆေးညွှန်းတစ်ခုချင်းစီ၏ ဆေးဝါးပမာဏ Input (FR-RX-003)။"""

    medicine_id: UUID
    dosage_instructions: str = Field(..., min_length=1, max_length=200)
    route: str = Field(default="ORAL", min_length=1, max_length=60)
    frequency: str = Field(..., min_length=1, max_length=100)
    duration_days: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)


class PrescriptionCreateRequest(StrictInputSchema):
    """Doctor-Only Prescription ဖန်တီးခြင်း Request (FR-RX-001, 002)။"""

    id: UUID | None = None
    patient_id: UUID
    encounter_id: UUID
    items: list[PrescriptionItemInput] = Field(..., min_length=1)
    notes: str | None = Field(default=None, max_length=1000)
    authorize_immediately: bool = False


class PrescriptionVoidRequest(StrictInputSchema):
    """Authorized / Dispensed ဆေးညွှန်းကို Audit + Void Return ဖြင့် ပယ်ဖျက်ခြင်း (FR-RX-009)။"""

    reason: str = Field(..., min_length=3, max_length=500)


class DispenseRequest(StrictInputSchema):
    """ACID Transaction-Safe Pharmacy Dispensing Request (FR-PHARM-007, 008)။"""

    prescription_id: UUID
    batch_overrides: dict[UUID, UUID] = Field(default_factory=dict)
    notes: str | None = Field(default=None, max_length=500)


class BatchResponse(ResponseSchema):
    id: UUID
    medicine_id: UUID
    batch_number: str
    expiry_date: date
    batch_qty: int
    is_expired: bool = False
    is_quarantined: bool = False
    cost_price: Decimal | None = None
    selling_price: Decimal | None = None
    supplier_id: UUID | None = None


class MedicineResponse(ResponseSchema):
    id: UUID
    name: str
    generic_name: str
    strength: str
    formulation: str
    unit: str
    unit_price: Decimal
    stock_qty: int
    available_qty: int = 0
    reorder_level: int
    low_stock_alert: bool = False
    barcode: str | None = None
    is_otc: bool = False
    is_controlled: bool = False
    category: str | None = None
    batches: list[BatchResponse] = Field(default_factory=list)


class PrescriptionItemResponse(ResponseSchema):
    id: UUID
    medicine_id: UUID
    medicine_name: str | None = None
    dosage_instructions: str
    route: str
    frequency: str
    duration_days: int
    quantity: int


class PrescriptionResponse(ResponseSchema):
    id: UUID
    patient_id: UUID
    encounter_id: UUID
    prescriber_id: UUID
    status: str
    allergy_warnings: list[dict[str, Any]]
    allergy_disclaimer: str = (
        "Allergy သတိပေးချက်များသည် အထောက်အကူပြုသတိပေးချက်သာဖြစ်ပြီး ဆရာဝန်၏ ဆေးဘက်ဆိုင်ရာစိစစ်မှုကို အစားမထိုးပါ။"
    )
    notes: str | None
    authorized_at: datetime | None
    dispensed_at: datetime | None
    version: int
    items: list[PrescriptionItemResponse] = Field(default_factory=list)


class InventoryTransactionResponse(ResponseSchema):
    id: UUID
    medicine_id: UUID
    batch_id: UUID | None
    prescription_id: UUID | None
    actor_id: UUID
    txn_type: str
    qty_delta: int
    balance_after: int
    reason: str
    reference_type: str | None = None
    reference_id: UUID | None = None
    created_at: datetime
