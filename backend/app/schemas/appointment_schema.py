"""Appointment Scheduling, Waiting Queue နှင့် Tele-Health Schemas (FR-APT, FR-TELE)။"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas import ResponseSchema, StrictInputSchema


class AppointmentCreateRequest(StrictInputSchema):
    """ရက်ချိန်းအသစ် ဖန်တီးခြင်း Request (FR-APT-001, FR-APT-002)။"""

    id: UUID | None = None
    patient_id: UUID
    doctor_id: UUID
    scheduled_at: datetime
    duration_minutes: int = Field(default=15, ge=5, le=240)
    visit_type: str = Field(default="CLINIC", pattern=r"^(CLINIC|TELEHEALTH)$")
    reason_for_visit: str | None = Field(default=None, max_length=1000)


class AppointmentRescheduleRequest(StrictInputSchema):
    """ရက်ချိန်းအချိန် ပြောင်းလဲခြင်း Request (Optimistic locking + Overlap check)။"""

    base_version: int = Field(..., ge=1)
    scheduled_at: datetime
    duration_minutes: int | None = Field(default=None, ge=5, le=240)
    doctor_id: UUID | None = None
    reason_for_visit: str | None = Field(default=None, max_length=1000)


class AppointmentStatusUpdateRequest(StrictInputSchema):
    """Valid Status Transitions စစ်ဆေးသည့် Appointment Status Update (FR-APT-005)။"""

    status: str = Field(
        ...,
        pattern=r"^(BOOKED|CHECKED_IN|IN_PROGRESS|COMPLETED|CANCELLED|NO_SHOW)$",
    )
    base_version: int | None = Field(default=None, ge=1)


class AppointmentResponse(ResponseSchema):
    """Appointment နှင့် Queue Status Response။"""

    id: UUID
    patient_id: UUID
    doctor_id: UUID
    scheduled_at: datetime
    duration_minutes: int
    visit_type: str
    reason_for_visit: str | None
    status: str
    queue_number: int | None
    version: int
    is_deleted: bool
    created_at: datetime
    updated_at: datetime


class TelehealthSessionCreateRequest(StrictInputSchema):
    """Tele-Health Session စတင်ဖန်တီးခြင်း Request (FR-TELE-002)။"""

    appointment_id: UUID


class TelehealthSessionResponse(ResponseSchema):
    """Authorized Participants ထံသို့သာ ပြသမည့် Tele-Health Session Response (FR-TELE-003..008)။"""

    id: UUID
    appointment_id: UUID
    provider_name: str
    meeting_url: str
    status: str
    connectivity_notice: str
    emergency_guidance: str
    created_at: datetime
    updated_at: datetime
