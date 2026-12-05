"""Appointments, Doctor Overlap Guard, Valid Transitions နှင့် Clinic Waiting Queue Controller (FR-APT)။"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from sqlalchemy import func, select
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
from app.controllers.admin_controller import record_audit_log, record_sync_change
from app.models.appointment_model import Appointment, TelehealthSession
from app.models.patient_model import Patient
from app.models.user_model import Role, User, UserRoleLink
from app.schemas.appointment_schema import (
    AppointmentCreateRequest,
    AppointmentRescheduleRequest,
    AppointmentResponse,
    AppointmentStatusUpdateRequest,
)

# FR-APT-005 & Appendix D Valid Appointment Status Transitions
VALID_APPOINTMENT_TRANSITIONS: dict[str, set[str]] = {
    "PENDING_SYNC": {"BOOKED", "CHECKED_IN", "CANCELLED"},
    "BOOKED": {"CHECKED_IN", "CANCELLED", "NO_SHOW"},
    "CHECKED_IN": {"IN_PROGRESS", "CANCELLED", "NO_SHOW"},
    "IN_PROGRESS": {"COMPLETED", "CANCELLED"},
    "COMPLETED": set(),
    "CANCELLED": set(),
    "NO_SHOW": set(),
}

TERMINAL_OR_FREE_STATUSES = {"CANCELLED", "NO_SHOW", "COMPLETED"}


def _as_utc(dt: datetime) -> datetime:
    return dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt.astimezone(UTC)


def _check_doctor_overlap(
    db: Session,
    doctor_id: UUID,
    scheduled_at: datetime,
    duration_minutes: int,
    exclude_appointment_id: UUID | None = None,
) -> None:
    """တူညီသော Doctor အတွက် Appointment Time Slot ထပ်နေမှု စစ်ဆေးခြင်း (FR-APT-004, TC-003)။"""
    new_start = _as_utc(scheduled_at)
    new_end = new_start + timedelta(minutes=duration_minutes)

    stmt = select(Appointment).where(
        Appointment.doctor_id == doctor_id,
        Appointment.is_deleted.is_(False),
        Appointment.status.notin_(TERMINAL_OR_FREE_STATUSES),
    )
    if exclude_appointment_id is not None:
        stmt = stmt.where(Appointment.id != exclude_appointment_id)

    for existing in db.scalars(stmt).all():
        ex_start = _as_utc(existing.scheduled_at)
        ex_end = ex_start + timedelta(minutes=existing.duration_minutes)
        if new_start < ex_end and ex_start < new_end:
            raise AppError(
                status_code=409,
                code="DOCTOR_SLOT_CONFLICT",
                message="ဆရာဝန်၏ အဆိုပါအချိန်ဇယားတွင် အခြားရက်ချိန်း ထပ်နေပါသည်။",
                details={"conflicting_appointment_id": str(existing.id)},
            )


def _verify_active_doctor(db: Session, doctor_id: UUID) -> User:
    doc = db.scalar(
        select(User)
        .join(UserRoleLink, UserRoleLink.user_id == User.id)
        .join(Role, Role.id == UserRoleLink.role_id)
        .where(User.id == doctor_id, Role.code == ROLE_DOCTOR, User.is_active.is_(True))
    )
    if doc is None:
        raise AppError(
            status_code=422,
            code="INVALID_DOCTOR",
            message="သတ်မှတ်ထားသော Doctor အကောင့် မတွေ့ရှိပါ သို့မဟုတ် Active မဖြစ်ပါ။",
        )
    return doc


def create_appointment(
    db: Session,
    actor: AuthenticatedUser,
    payload: AppointmentCreateRequest,
) -> AppointmentResponse:
    """ရက်ချိန်းအသစ် ဖန်တီးခြင်း (Doctor Overlap Guard + Telehealth Session spawn)။"""
    patient = db.get(Patient, payload.patient_id)
    if patient is None or patient.is_deleted:
        raise AppError(status_code=404, code="PATIENT_NOT_FOUND", message="လူနာမတွေ့ရှိပါ။")

    if actor.has_role(ROLE_PATIENT) and not actor.has_role(
        ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST
    ):
        if patient.user_id != actor.id:
            raise AppError(
                status_code=403,
                code="FORBIDDEN_PATIENT_SCOPE",
                message="မိမိကိုယ်ပိုင် ရက်ချိန်းကိုသာ တောင်းဆိုနိုင်ပါသည်။",
            )
    elif not actor.has_role(ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST):
        raise AppError(status_code=403, code="FORBIDDEN", message="ရက်ချိန်းဖန်တီးခွင့်မရှိပါ။")

    _verify_active_doctor(db, payload.doctor_id)
    scheduled_utc = _as_utc(payload.scheduled_at)
    _check_doctor_overlap(db, payload.doctor_id, scheduled_utc, payload.duration_minutes)

    appt_id = payload.id or uuid4()
    if payload.id is not None and db.get(Appointment, appt_id) is not None:
        raise AppError(
            status_code=409,
            code="APPOINTMENT_ID_EXISTS",
            message="ဤ Appointment UUID ရှိပြီးသား ဖြစ်ပါသည်။",
        )
    appt = Appointment(
        id=appt_id,
        patient_id=payload.patient_id,
        doctor_id=payload.doctor_id,
        scheduled_at=scheduled_utc,
        duration_minutes=payload.duration_minutes,
        visit_type=payload.visit_type,
        reason_for_visit=payload.reason_for_visit,
        status="BOOKED",
        version=1,
    )
    db.add(appt)
    db.flush()

    if appt.visit_type == "TELEHEALTH":
        provider = get_telehealth_provider()
        url = provider.create_meeting_url(appt.id, appt.doctor_id, appt.patient_id)
        db.add(
            TelehealthSession(
                appointment_id=appt.id,
                provider_name=provider.provider_name,
                meeting_url=url,
                status="SCHEDULED",
            )
        )

    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="APPOINTMENT_CREATED",
        entity_type="APPOINTMENT",
        entity_id=appt.id,
        before_after={"visit_type": appt.visit_type, "status": appt.status},
    )
    record_sync_change(
        db=db,
        entity_type="APPOINTMENT",
        entity_id=appt.id,
        operation="UPSERT",
        version=appt.version,
        payload_snapshot={
            "id": str(appt.id),
            "patient_id": str(appt.patient_id),
            "doctor_id": str(appt.doctor_id),
            "scheduled_at": appt.scheduled_at.isoformat(),
            "duration_minutes": appt.duration_minutes,
            "visit_type": appt.visit_type,
            "status": appt.status,
            "version": appt.version,
        },
    )
    db.commit()
    db.refresh(appt)
    return AppointmentResponse.model_validate(appt)


def list_appointments(
    db: Session,
    actor: AuthenticatedUser,
    patient_id: UUID | None = None,
    doctor_id: UUID | None = None,
    queue_only: bool = False,
) -> list[AppointmentResponse]:
    """ရက်ချိန်းများနှင့် Waiting Queue စာရင်း ကြည့်ရှုခြင်း (FR-APT-006, 007)။"""
    stmt = select(Appointment).where(Appointment.is_deleted.is_(False))

    if actor.has_role(ROLE_PATIENT) and not actor.has_role(
        ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST
    ):
        own_patient = db.scalar(
            select(Patient).where(Patient.user_id == actor.id, Patient.is_deleted.is_(False))
        )
        if own_patient is None:
            return []
        stmt = stmt.where(Appointment.patient_id == own_patient.id)
    elif patient_id is not None:
        stmt = stmt.where(Appointment.patient_id == patient_id)

    if doctor_id is not None:
        stmt = stmt.where(Appointment.doctor_id == doctor_id)
    if queue_only:
        stmt = stmt.where(Appointment.status.in_(("BOOKED", "CHECKED_IN", "IN_PROGRESS")))

    rows = db.scalars(stmt.order_by(Appointment.scheduled_at.asc())).all()
    return [AppointmentResponse.model_validate(r) for r in rows]


def get_appointment(
    db: Session,
    actor: AuthenticatedUser,
    appointment_id: UUID,
) -> AppointmentResponse:
    """Appointment တစ်ခုချင်းစီ ကြည့်ရှုခြင်း။"""
    appt = db.get(Appointment, appointment_id)
    if appt is None or appt.is_deleted:
        raise AppError(status_code=404, code="APPOINTMENT_NOT_FOUND", message="ရက်ချိန်းမတွေ့ရှိပါ။")

    if actor.has_role(ROLE_PATIENT) and not actor.has_role(
        ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST
    ):
        patient = db.get(Patient, appt.patient_id)
        if patient is None or patient.user_id != actor.id:
            raise AppError(status_code=403, code="FORBIDDEN", message="ကြည့်ရှုခွင့်မရှိပါ။")
    return AppointmentResponse.model_validate(appt)


def transition_appointment_status(
    db: Session,
    actor: AuthenticatedUser,
    appointment_id: UUID,
    payload: AppointmentStatusUpdateRequest,
) -> AppointmentResponse:
    """Valid Status Transitions စစ်ဆေး၍ Appointment Status ပြောင်းလဲခြင်း (FR-APT-003, 005, TC-003)။"""
    appt = db.get(Appointment, appointment_id)
    if appt is None or appt.is_deleted:
        raise AppError(status_code=404, code="APPOINTMENT_NOT_FOUND", message="ရက်ချိန်းမတွေ့ရှိပါ။")

    if payload.base_version is not None and payload.base_version != appt.version:
        raise AppError(
            status_code=409,
            code="VERSION_CONFLICT",
            message="Appointment version မကိုက်ညီပါ။",
            details={"server_version": appt.version},
        )

    is_staff = actor.has_role(ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST)
    if not is_staff:
        patient = db.get(Patient, appt.patient_id)
        if not (
            actor.has_role(ROLE_PATIENT)
            and patient is not None
            and patient.user_id == actor.id
        ):
            raise AppError(status_code=403, code="FORBIDDEN", message="ခွင့်ပြုချက်မရှိပါ။")
        if payload.status != "CANCELLED":
            raise AppError(
                status_code=403,
                code="FORBIDDEN_PATIENT_TRANSITION",
                message="Patient သည် မိမိရက်ချိန်းကို ပယ်ဖျက်ခြင်း (CANCELLED) သာ ပြုလုပ်နိုင်ပါသည်။",
            )

    allowed_next = VALID_APPOINTMENT_TRANSITIONS.get(appt.status, set())
    if payload.status not in allowed_next:
        raise AppError(
            status_code=409,
            code="INVALID_STATUS_TRANSITION",
            message=f"{appt.status} မှ {payload.status} သို့ ပြောင်းလဲခွင့်မရှိပါ။",
        )

    old_status = appt.status
    appt.status = payload.status
    if payload.status == "CHECKED_IN" and appt.queue_number is None:
        max_q = db.scalar(select(func.max(Appointment.queue_number))) or 0
        appt.queue_number = int(max_q) + 1
    appt.version += 1

    if appt.telehealth_session is not None:
        if payload.status == "IN_PROGRESS":
            appt.telehealth_session.status = "ACTIVE"
        elif payload.status in ("COMPLETED", "CANCELLED"):
            appt.telehealth_session.status = payload.status

    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="APPOINTMENT_STATUS_CHANGED",
        entity_type="APPOINTMENT",
        entity_id=appt.id,
        before_after={"before": old_status, "after": appt.status},
    )
    record_sync_change(
        db=db,
        entity_type="APPOINTMENT",
        entity_id=appt.id,
        operation="UPSERT",
        version=appt.version,
        payload_snapshot={
            "id": str(appt.id),
            "patient_id": str(appt.patient_id),
            "doctor_id": str(appt.doctor_id),
            "status": appt.status,
            "queue_number": appt.queue_number,
            "version": appt.version,
        },
    )
    db.commit()
    db.refresh(appt)
    return AppointmentResponse.model_validate(appt)


def reschedule_appointment(
    db: Session,
    actor: AuthenticatedUser,
    appointment_id: UUID,
    payload: AppointmentRescheduleRequest,
) -> AppointmentResponse:
    """Doctor Overlap Guard + Optimistic Locking ဖြင့် ရက်ချိန်းအချိန်ပြောင်းလဲခြင်း (FR-APT-003, 004)။"""
    if not actor.has_role(ROLE_ADMIN, ROLE_DOCTOR, ROLE_RECEPTIONIST, ROLE_NURSE):
        raise AppError(status_code=403, code="FORBIDDEN", message="ရက်ချိန်ပြောင်းလဲခွင့်မရှိပါ။")

    appt = db.get(Appointment, appointment_id)
    if appt is None or appt.is_deleted:
        raise AppError(status_code=404, code="APPOINTMENT_NOT_FOUND", message="ရက်ချိန်းမတွေ့ရှိပါ။")
    if appt.status in TERMINAL_OR_FREE_STATUSES:
        raise AppError(
            status_code=409,
            code="APPOINTMENT_TERMINAL",
            message="ပြီးဆုံး/ပယ်ဖျက်ပြီးသား ရက်ချိန်းကို အချိန်ပြောင်း၍မရပါ။",
        )
    if payload.base_version != appt.version:
        raise AppError(
            status_code=409,
            code="VERSION_CONFLICT",
            message="Appointment version မကိုက်ညီပါ။",
            details={"server_version": appt.version},
        )

    target_doc = payload.doctor_id or appt.doctor_id
    if payload.doctor_id is not None:
        _verify_active_doctor(db, target_doc)
    new_duration = payload.duration_minutes or appt.duration_minutes
    new_time = _as_utc(payload.scheduled_at)
    _check_doctor_overlap(
        db, target_doc, new_time, new_duration, exclude_appointment_id=appt.id
    )

    before = {"scheduled_at": appt.scheduled_at.isoformat(), "doctor_id": str(appt.doctor_id)}
    appt.doctor_id = target_doc
    appt.scheduled_at = new_time
    appt.duration_minutes = new_duration
    if payload.reason_for_visit is not None:
        appt.reason_for_visit = payload.reason_for_visit
    appt.version += 1

    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="APPOINTMENT_RESCHEDULED",
        entity_type="APPOINTMENT",
        entity_id=appt.id,
        before_after={
            "before": before,
            "after": {"scheduled_at": appt.scheduled_at.isoformat(), "doctor_id": str(appt.doctor_id)},
        },
    )
    record_sync_change(
        db=db,
        entity_type="APPOINTMENT",
        entity_id=appt.id,
        operation="UPSERT",
        version=appt.version,
        payload_snapshot={
            "id": str(appt.id),
            "patient_id": str(appt.patient_id),
            "doctor_id": str(appt.doctor_id),
            "scheduled_at": appt.scheduled_at.isoformat(),
            "duration_minutes": appt.duration_minutes,
            "visit_type": appt.visit_type,
            "status": appt.status,
            "queue_number": appt.queue_number,
            "version": appt.version,
        },
    )
    db.commit()
    db.refresh(appt)
    return AppointmentResponse.model_validate(appt)
