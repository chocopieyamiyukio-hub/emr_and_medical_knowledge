"""Tele-Health Session Access Protection နှင့် Emergency Care Guidance Controller (FR-TELE)။"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config.security import (
    ROLE_ADMIN,
    ROLE_DOCTOR,
    ROLE_NURSE,
    ROLE_PATIENT,
    ROLE_RECEPTIONIST,
    AppError,
    AuthenticatedUser,
)
from app.config.telehealth import get_telehealth_provider
from app.controllers.admin_controller import record_audit_log
from app.models.appointment_model import Appointment, TelehealthSession
from app.models.patient_model import Patient
from app.schemas.appointment_schema import (
    TelehealthSessionCreateRequest,
    TelehealthSessionResponse,
)


def _authorize_telehealth_participant(
    db: Session,
    actor: AuthenticatedUser,
    appt: Appointment,
) -> None:
    """Meeting Link ကို တာဝန်ကျ Doctor, Pre-consult Nurse နှင့် သက်ဆိုင်ရာ Patient ထံသို့သာ ဖွင့်ပေးခြင်း (FR-TELE-003, 006, TC-006)။"""
    if actor.has_role(ROLE_RECEPTIONIST) and not actor.has_role(ROLE_DOCTOR, ROLE_NURSE):
        record_audit_log(
            db=db,
            actor_id=actor.id,
            action="TELEHEALTH_LINK_DENIED",
            entity_type="TELEHEALTH_SESSION",
            entity_id=appt.id,
            before_after={"reason": "Receptionist denied meeting link"},
        )
        db.commit()
        raise AppError(
            status_code=403,
            code="FORBIDDEN_TELEHEALTH_ACCESS",
            message="Receptionist များ Tele-Health meeting link ဝင်ရောက်ခွင့်မရှိပါ။",
        )

    if actor.has_role(ROLE_DOCTOR) and appt.doctor_id == actor.id:
        return
    if actor.has_role(ROLE_NURSE):
        return
    if actor.has_role(ROLE_ADMIN):
        return
    if actor.has_role(ROLE_PATIENT):
        patient = db.get(Patient, appt.patient_id)
        if patient is not None and patient.user_id == actor.id:
            return

    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="TELEHEALTH_LINK_DENIED",
        entity_type="TELEHEALTH_SESSION",
        entity_id=appt.id,
        before_after={"reason": "Unauthorized participant"},
    )
    db.commit()
    raise AppError(
        status_code=403,
        code="FORBIDDEN_TELEHEALTH_ACCESS",
        message="ဤ Tele-Health meeting link ကို ကြည့်ရှုခွင့်မရှိပါ။",
    )


def create_or_get_telehealth_session(
    db: Session,
    actor: AuthenticatedUser,
    payload: TelehealthSessionCreateRequest,
) -> TelehealthSessionResponse:
    """TELEHEALTH ရက်ချိန်းအတွက် Meeting Session ဖန်တီးခြင်း (FR-TELE-001, 002)။"""
    appt = db.get(Appointment, payload.appointment_id)
    if appt is None or appt.is_deleted:
        raise AppError(status_code=404, code="APPOINTMENT_NOT_FOUND", message="ရက်ချိန်းမတွေ့ရှိပါ။")
    if appt.visit_type != "TELEHEALTH":
        raise AppError(
            status_code=422,
            code="NOT_TELEHEALTH_APPOINTMENT",
            message="TELEHEALTH အမျိုးအစား ရက်ချိန်းဖြစ်မှသာ Session ဖန်တီးနိုင်ပါသည်။",
        )

    _authorize_telehealth_participant(db, actor, appt)

    session_obj = db.scalar(
        select(TelehealthSession).where(TelehealthSession.appointment_id == appt.id)
    )
    if session_obj is None:
        provider = get_telehealth_provider()
        meeting_url = provider.create_meeting_url(appt.id, appt.doctor_id, appt.patient_id)
        session_obj = TelehealthSession(
            appointment_id=appt.id,
            provider_name=provider.provider_name,
            meeting_url=meeting_url,
            status="SCHEDULED",
        )
        db.add(session_obj)
        record_audit_log(
            db=db,
            actor_id=actor.id,
            action="TELEHEALTH_SESSION_CREATED",
            entity_type="TELEHEALTH_SESSION",
            entity_id=appt.id,
        )
        db.commit()
        db.refresh(session_obj)

    return TelehealthSessionResponse.model_validate(session_obj)


def get_telehealth_session(
    db: Session,
    actor: AuthenticatedUser,
    session_id: UUID,
) -> TelehealthSessionResponse:
    """Participant Verification စစ်ဆေးပြီး Tele-Health Session အချက်အလက် ပြန်ပေးခြင်း (TC-006)။"""
    session_obj = db.get(TelehealthSession, session_id)
    if session_obj is None:
        session_obj = db.scalar(
            select(TelehealthSession).where(TelehealthSession.appointment_id == session_id)
        )
    if session_obj is None:
        raise AppError(
            status_code=404,
            code="TELEHEALTH_SESSION_NOT_FOUND",
            message="Tele-Health session မတွေ့ရှိပါ။",
        )

    appt = db.get(Appointment, session_obj.appointment_id)
    if appt is None or appt.is_deleted:
        raise AppError(status_code=404, code="APPOINTMENT_NOT_FOUND", message="ရက်ချိန်းမတွေ့ရှိပါ။")

    _authorize_telehealth_participant(db, actor, appt)
    return TelehealthSessionResponse.model_validate(session_obj)
