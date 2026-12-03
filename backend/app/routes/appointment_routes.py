"""Appointments နှင့် Clinic Waiting Queue Endpoints (`/api/v1/appointments`)။"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, status

from app.config.security import CurrentUser, DbSession
from app.controllers import appointment_controller
from app.schemas.appointment_schema import (
    AppointmentCreateRequest,
    AppointmentRescheduleRequest,
    AppointmentResponse,
    AppointmentStatusUpdateRequest,
)

router = APIRouter(prefix="/api/v1/appointments", tags=["Appointments"])


@router.post("", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
def create_appointment(
    payload: AppointmentCreateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> AppointmentResponse:
    """ရက်ချိန်းအသစ် ဖန်တီးခြင်း (Doctor Slot Overlap Guard ပါဝင်သည်)။"""
    return appointment_controller.create_appointment(db, current_user, payload)


@router.get("", response_model=list[AppointmentResponse])
def list_appointments(
    current_user: CurrentUser,
    db: DbSession,
    patient_id: Annotated[UUID | None, Query()] = None,
    doctor_id: Annotated[UUID | None, Query()] = None,
    queue_only: Annotated[bool, Query()] = False,
) -> list[AppointmentResponse]:
    """ရက်ချိန်းစာရင်းနှင့် Clinic Waiting Queue ကြည့်ရှုခြင်း။"""
    return appointment_controller.list_appointments(
        db,
        current_user,
        patient_id=patient_id,
        doctor_id=doctor_id,
        queue_only=queue_only,
    )


@router.get("/{appointment_id}", response_model=AppointmentResponse)
def get_appointment(
    appointment_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> AppointmentResponse:
    """ရက်ချိန်းတစ်ခုချင်းစီ ကြည့်ရှုခြင်း။"""
    return appointment_controller.get_appointment(db, current_user, appointment_id)


@router.patch("/{appointment_id}/status", response_model=AppointmentResponse)
def update_appointment_status(
    appointment_id: UUID,
    payload: AppointmentStatusUpdateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> AppointmentResponse:
    """Valid Status Transitions စစ်ဆေး၍ Status ပြောင်းလဲခြင်း (FR-APT-005)။"""
    return appointment_controller.transition_appointment_status(
        db, current_user, appointment_id, payload
    )


@router.patch("/{appointment_id}", response_model=AppointmentResponse)
def reschedule_appointment(
    appointment_id: UUID,
    payload: AppointmentRescheduleRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> AppointmentResponse:
    """ရက်ချိန်းအချိန် ပြောင်းလဲခြင်း။"""
    return appointment_controller.reschedule_appointment(
        db, current_user, appointment_id, payload
    )
