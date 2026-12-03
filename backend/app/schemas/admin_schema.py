"""Admin Users, Roles, Permissions, Clinic Settings, Audit Logs နှင့် Operational Reports Schemas (FR-ADMIN)။"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import Field, field_validator

from app.schemas import (
    ResponseSchema,
    StrictInputSchema,
    normalize_nfc,
    validate_email_format,
)


class AdminUserCreateRequest(StrictInputSchema):
    """Admin မှ Staff/User အကောင့်အသစ် ဖန်တီးခြင်း (FR-AUTH-001, FR-ADMIN-001)။"""

    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=200)
    phone: str | None = Field(default=None, max_length=40)
    roles: list[str] = Field(..., min_length=1)
    permissions: list[str] = Field(default_factory=list)
    is_active: bool = True

    @field_validator("email")
    @classmethod
    def _check_email(cls, v: str) -> str:
        return validate_email_format(v)

    @field_validator("full_name")
    @classmethod
    def _norm_name(cls, v: str) -> str:
        return normalize_nfc(v)


class AdminUserUpdateRequest(StrictInputSchema):
    """Admin မှ User Roles, PBAC Permissions နှင့် Active Status ပြင်ဆင်ခြင်း။"""

    full_name: str | None = Field(default=None, min_length=2, max_length=200)
    phone: str | None = Field(default=None, max_length=40)
    roles: list[str] | None = None
    permissions: list[str] | None = None
    is_active: bool | None = None


class ClinicSettingUpdateRequest(StrictInputSchema):
    """Clinic Setting ပြင်ဆင်ခြင်း Request (FR-ADMIN-004)။"""

    setting_value: str = Field(..., min_length=1, max_length=1000)


class ClinicSettingResponse(ResponseSchema):
    setting_key: str
    setting_value: str
    updated_at: datetime


class AuditLogResponse(ResponseSchema):
    """Immutable Read-only Audit Log Response (FR-ADMIN-005)။"""

    id: UUID
    actor_id: UUID | None
    action: str
    entity_type: str
    entity_id: UUID | None
    before_after: dict[str, Any] | None
    created_at: datetime


class OperationsReportResponse(ResponseSchema):
    """PII မပါဝင်သော Clinic Operations & Pharmacy Summary Report (FR-ADMIN-002, 003, 007)။"""

    total_appointments: int
    appointments_by_status: dict[str, int]
    total_encounters: int
    total_medicines: int
    low_stock_medicine_count: int
    expiring_soon_batch_count: int
    expired_batch_count: int
    total_inventory_valuation: Decimal
    ai_safety_event_count: int


class KnowledgeGovernanceReportResponse(ResponseSchema):
    """Knowledge Hub Governance & Overdue Review Report (FR-ADMIN-006, FR-KH-017)။"""

    total_articles: int
    versions_by_status: dict[str, int]
    overdue_review_count: int
    overdue_version_ids: list[UUID]
    open_feedback_count: int
