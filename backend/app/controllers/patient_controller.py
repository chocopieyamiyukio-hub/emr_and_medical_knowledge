"""Patient Registration, Search, Duplicate Guard, Audited Manual Merge နှင့် Portal Linking Controller (FR-PAT)။"""

from __future__ import annotations

import re
from datetime import UTC, date, datetime
from uuid import UUID, uuid4

from sqlalchemy import func, or_, select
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
from app.controllers.admin_controller import record_audit_log, record_sync_change
from app.models.appointment_model import Appointment
from app.models.encounter_model import ClinicalEncounter
from app.models.patient_model import (
    Patient,
    PatientAllergy,
    PatientCondition,
    PatientContact,
)
from app.models.pharmacy_model import Prescription
from app.models.user_model import User
from app.schemas.patient_schema import (
    DuplicateCandidateResponse,
    LinkUserRequest,
    PatientAllergyInput,
    PatientAllergyResponse,
    PatientConditionResponse,
    PatientContactResponse,
    PatientCreateRequest,
    PatientDetailResponse,
    PatientMergeRequest,
    PatientResponse,
    PatientUpdateRequest,
)


def normalize_phone(phone: str) -> str:
    """ဖုန်းနံပါတ် Format အမျိုးမျိုးကို Duplicate စစ်ဆေးနိုင်ရန် Normalize ပြုလုပ်ခြင်း။"""
    digits = re.sub(r"\D+", "", phone)
    if digits.startswith("09") and len(digits) >= 9:
        digits = "959" + digits[2:]
    return digits


def _generate_clinic_patient_no(db: Session) -> str:
    """ဆေးခန်းအမှတ်စဉ် (SC-YYYYMM-XXXX) ထုတ်ပေးခြင်း (FR-PAT-002)။"""
    prefix = datetime.now(UTC).strftime("SC-%Y%m")
    count = db.scalar(select(func.count(Patient.id))) or 0
    return f"{prefix}-{int(count) + 1:04d}-{str(uuid4())[:4].upper()}"


def find_duplicate_candidates(
    db: Session,
    full_name: str,
    dob: date,
    phone: str,
    exclude_id: UUID | None = None,
) -> list[DuplicateCandidateResponse]:
    """(normalized phone + dob) သို့မဟုတ် (full_name + dob) Duplicate များ ရှာဖွေခြင်း (FR-PAT-008, TC-002)။"""
    norm_phone = normalize_phone(phone)
    stmt = select(Patient).where(
        Patient.is_deleted.is_(False),
        Patient.merged_into_patient_id.is_(None),
        Patient.dob == dob,
        or_(
            Patient.normalized_phone == norm_phone,
            func.lower(Patient.full_name) == full_name.strip().lower(),
        ),
    )
    if exclude_id is not None:
        stmt = stmt.where(Patient.id != exclude_id)

    matches = db.scalars(stmt).all()
    candidates: list[DuplicateCandidateResponse] = []
    for p in matches:
        reasons: list[str] = []
        if p.normalized_phone == norm_phone:
            reasons.append("PHONE_AND_DOB")
        if p.full_name.strip().lower() == full_name.strip().lower():
            reasons.append("NAME_AND_DOB")
        candidates.append(
            DuplicateCandidateResponse(
                patient_id=p.id,
                clinic_patient_no=p.clinic_patient_no,
                full_name=p.full_name,
                dob=p.dob,
                phone=p.phone,
                match_reason="+".join(reasons),
            )
        )
    return candidates


def _to_patient_detail(
    patient: Patient,
    warnings: list[DuplicateCandidateResponse] | None = None,
) -> PatientDetailResponse:
    return PatientDetailResponse(
        id=patient.id,
        user_id=patient.user_id,
        clinic_patient_no=patient.clinic_patient_no,
        full_name=patient.full_name,
        dob=patient.dob,
        gender=patient.gender,
        phone=patient.phone,
        address=patient.address,
        blood_type=patient.blood_type,
        version=patient.version,
        is_deleted=patient.is_deleted,
        created_at=patient.created_at,
        updated_at=patient.updated_at,
        duplicate_warnings=warnings or [],
        contacts=[PatientContactResponse.model_validate(c) for c in patient.contacts],
        allergies=[
            PatientAllergyResponse.model_validate(a)
            for a in patient.allergies
            if not a.is_deleted
        ],
        conditions=[
            PatientConditionResponse.model_validate(cond)
            for cond in patient.conditions
            if not cond.is_deleted
        ],
    )


def create_patient(
    db: Session,
    actor: AuthenticatedUser,
    payload: PatientCreateRequest,
) -> PatientDetailResponse:
    """လူနာအသစ် မှတ်ပုံတင်ခြင်း (Duplicate warning ပါဝင်ပြီး Silent auto-merge မပြုပါ - FR-PAT-001..008)။"""
    if not actor.has_role(ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST):
        raise AppError(
            status_code=403,
            code="FORBIDDEN",
            message="လူနာအသစ် မှတ်ပုံတင်ခွင့် မရှိပါ။",
        )

    patient_id = payload.id or uuid4()
    existing_by_id = db.get(Patient, patient_id)
    if existing_by_id is not None:
        raise AppError(
            status_code=409,
            code="PATIENT_ID_EXISTS",
            message="ဤ Patient UUID ရှိပြီးသား ဖြစ်ပါသည်။",
        )

    duplicates = find_duplicate_candidates(
        db=db,
        full_name=payload.full_name,
        dob=payload.dob,
        phone=payload.phone,
    )

    patient = Patient(
        id=patient_id,
        clinic_patient_no=_generate_clinic_patient_no(db),
        full_name=payload.full_name,
        dob=payload.dob,
        gender=payload.gender,
        phone=payload.phone,
        normalized_phone=normalize_phone(payload.phone),
        address=payload.address,
        blood_type=payload.blood_type,
        version=1,
    )
    db.add(patient)
    db.flush()

    for c in payload.emergency_contacts:
        db.add(
            PatientContact(
                patient_id=patient.id,
                name=c.name,
                relationship_label=c.relationship,
                phone=c.phone,
            )
        )
    for a in payload.allergies:
        db.add(
            PatientAllergy(
                patient_id=patient.id,
                allergen_name=a.allergen_name,
                normalized_allergen=a.allergen_name.strip().lower(),
                severity=a.severity,
                reaction_notes=a.reaction_notes,
            )
        )
    for cond in payload.conditions:
        db.add(
            PatientCondition(
                patient_id=patient.id,
                condition_name=cond.condition_name,
                status=cond.status,
                notes=cond.notes,
            )
        )

    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="PATIENT_CREATED",
        entity_type="PATIENT",
        entity_id=patient.id,
        before_after={
            "clinic_patient_no": patient.clinic_patient_no,
            "duplicate_warning_count": len(duplicates),
        },
    )
    record_sync_change(
        db=db,
        entity_type="PATIENT",
        entity_id=patient.id,
        operation="UPSERT",
        version=patient.version,
        payload_snapshot={
            "id": str(patient.id),
            "clinic_patient_no": patient.clinic_patient_no,
            "full_name": patient.full_name,
            "dob": patient.dob.isoformat(),
            "gender": patient.gender,
            "phone": patient.phone,
            "version": patient.version,
        },
    )
    db.commit()
    db.refresh(patient)
    return _to_patient_detail(patient, warnings=duplicates)


def list_patients(
    db: Session,
    actor: AuthenticatedUser,
    q: str | None = None,
) -> list[PatientResponse]:
    """Name, Phone သို့မဟုတ် Clinic Patient Number ဖြင့် လူနာရှာဖွေခြင်း (FR-PAT-006, 009)။"""
    stmt = select(Patient).where(
        Patient.is_deleted.is_(False),
        Patient.merged_into_patient_id.is_(None),
    )
    if actor.has_role(ROLE_PATIENT) and not actor.has_role(
        ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST
    ):
        stmt = stmt.where(Patient.user_id == actor.id)

    if q and q.strip():
        term = q.strip()
        pattern = f"%{term}%"
        norm_q = normalize_phone(term)
        conditions = [
            Patient.full_name.ilike(pattern),
            Patient.phone.ilike(pattern),
            Patient.clinic_patient_no.ilike(pattern),
        ]
        if norm_q:
            conditions.append(Patient.normalized_phone.ilike(f"%{norm_q}%"))
        stmt = stmt.where(or_(*conditions))

    rows = db.scalars(stmt.order_by(Patient.created_at.desc()).limit(100)).all()
    return [PatientResponse.model_validate(r) for r in rows]


def _authorize_patient_access(actor: AuthenticatedUser, patient: Patient) -> None:
    """Patient Ownership နှင့် Staff Role စစ်ဆေးခြင်း (FR-PAT-009, TC-006)။"""
    if actor.has_role(ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST):
        return
    if actor.has_role(ROLE_PATIENT) and patient.user_id == actor.id:
        return
    raise AppError(
        status_code=403,
        code="FORBIDDEN_PATIENT_SCOPE",
        message="အခြားလူနာ၏ မှတ်တမ်းကို ကြည့်ရှုခွင့်မရှိပါ။",
    )


def get_patient_detail(
    db: Session,
    actor: AuthenticatedUser,
    patient_id: UUID,
) -> PatientDetailResponse:
    """လူနာတစ်ဦးချင်းစီ၏ မှတ်တမ်းအပြည့်အစုံ ကြည့်ရှုခြင်း။"""
    patient = db.get(Patient, patient_id)
    if patient is None or patient.is_deleted:
        raise AppError(status_code=404, code="PATIENT_NOT_FOUND", message="လူနာမတွေ့ရှိပါ။")
    _authorize_patient_access(actor, patient)
    return _to_patient_detail(patient)


def get_my_patient_profile(
    db: Session,
    actor: AuthenticatedUser,
) -> PatientDetailResponse:
    """Login ဝင်ထားသော Patient ၏ ကိုယ်ပိုင်မှတ်တမ်း ကြည့်ရှုခြင်း (FR-PAT-009)။"""
    patient = db.scalar(
        select(Patient).where(Patient.user_id == actor.id, Patient.is_deleted.is_(False))
    )
    if patient is None:
        raise AppError(
            status_code=404,
            code="PATIENT_PROFILE_NOT_LINKED",
            message="သင့်အကောင့်နှင့် ချိတ်ဆက်ထားသော လူနာမှတ်တမ်း မရှိသေးပါ။",
        )
    return _to_patient_detail(patient)


def update_patient(
    db: Session,
    actor: AuthenticatedUser,
    patient_id: UUID,
    payload: PatientUpdateRequest,
) -> PatientDetailResponse:
    """Optimistic Locking (`version`) နှင့် Audit Before/After ဖြင့် လူနာအချက်အလက် ပြင်ဆင်ခြင်း (FR-PAT-007)။"""
    if not actor.has_role(ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST):
        raise AppError(status_code=403, code="FORBIDDEN", message="ပြင်ဆင်ခွင့်မရှိပါ။")

    patient = db.get(Patient, patient_id)
    if patient is None or patient.is_deleted:
        raise AppError(status_code=404, code="PATIENT_NOT_FOUND", message="လူနာမတွေ့ရှိပါ။")

    if payload.base_version != patient.version:
        raise AppError(
            status_code=409,
            code="VERSION_CONFLICT",
            message="အခြား Device မှ ဤလူနာမှတ်တမ်းကို ပြင်ဆင်ထားပါသည်။",
            details={"server_version": patient.version},
        )

    before = {
        "full_name": patient.full_name,
        "dob": patient.dob.isoformat(),
        "gender": patient.gender,
        "phone": patient.phone,
        "address": patient.address,
        "blood_type": patient.blood_type,
        "version": patient.version,
    }

    if payload.full_name is not None:
        patient.full_name = payload.full_name
    if payload.dob is not None:
        patient.dob = payload.dob
    if payload.gender is not None:
        patient.gender = payload.gender
    if payload.phone is not None:
        patient.phone = payload.phone
        patient.normalized_phone = normalize_phone(payload.phone)
    if payload.address is not None:
        patient.address = payload.address
    if payload.blood_type is not None:
        patient.blood_type = payload.blood_type

    patient.version += 1
    after = {
        "full_name": patient.full_name,
        "dob": patient.dob.isoformat(),
        "gender": patient.gender,
        "phone": patient.phone,
        "address": patient.address,
        "blood_type": patient.blood_type,
        "version": patient.version,
    }
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="PATIENT_UPDATED",
        entity_type="PATIENT",
        entity_id=patient.id,
        before_after={"before": before, "after": after},
    )
    record_sync_change(
        db=db,
        entity_type="PATIENT",
        entity_id=patient.id,
        operation="UPSERT",
        version=patient.version,
        payload_snapshot={
            "id": str(patient.id),
            "clinic_patient_no": patient.clinic_patient_no,
            **after,
        },
    )
    db.commit()
    db.refresh(patient)
    return _to_patient_detail(patient)


def add_patient_allergy(
    db: Session,
    actor: AuthenticatedUser,
    patient_id: UUID,
    payload: PatientAllergyInput,
) -> PatientDetailResponse:
    """လူနာ၏ ဓာတ်မတည့်မှု (Allergy) အသစ် ထည့်သွင်းခြင်း (FR-PAT-005)။"""
    if not actor.has_role(ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE):
        raise AppError(status_code=403, code="FORBIDDEN", message="Allergy မှတ်တမ်းတင်ခွင့်မရှိပါ။")
    patient = db.get(Patient, patient_id)
    if patient is None or patient.is_deleted:
        raise AppError(status_code=404, code="PATIENT_NOT_FOUND", message="လူနာမတွေ့ရှိပါ။")
    db.add(
        PatientAllergy(
            patient_id=patient.id,
            allergen_name=payload.allergen_name,
            normalized_allergen=payload.allergen_name.strip().lower(),
            severity=payload.severity,
            reaction_notes=payload.reaction_notes,
        )
    )
    patient.version += 1
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="PATIENT_ALLERGY_ADDED",
        entity_type="PATIENT",
        entity_id=patient.id,
        before_after={"allergen": payload.allergen_name, "severity": payload.severity},
    )
    record_sync_change(
        db=db,
        entity_type="PATIENT",
        entity_id=patient.id,
        operation="UPSERT",
        version=patient.version,
        payload_snapshot={
            "id": str(patient.id),
            "clinic_patient_no": patient.clinic_patient_no,
            "full_name": patient.full_name,
            "dob": patient.dob.isoformat(),
            "gender": patient.gender,
            "phone": patient.phone,
            "version": patient.version,
        },
    )
    db.commit()
    db.refresh(patient)
    return _to_patient_detail(patient)


def soft_delete_patient(
    db: Session,
    actor: AuthenticatedUser,
    patient_id: UUID,
) -> dict[str, str]:
    """လူနာမှတ်တမ်းကို Hard Delete မလုပ်ဘဲ Tombstone (`is_deleted=true`) မှတ်သားခြင်း (FR-SYNC-011, Section 6.4)။"""
    if not actor.has_role(ROLE_ADMIN, ROLE_DOCTOR):
        raise AppError(status_code=403, code="FORBIDDEN", message="ဖျက်ခွင့်မရှိပါ။")
    patient = db.get(Patient, patient_id)
    if patient is None or patient.is_deleted:
        raise AppError(status_code=404, code="PATIENT_NOT_FOUND", message="လူနာမတွေ့ရှိပါ။")
    patient.user_id = None
    patient.is_deleted = True
    patient.deleted_at = datetime.now(UTC)
    patient.version += 1
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="PATIENT_SOFT_DELETED",
        entity_type="PATIENT",
        entity_id=patient.id,
    )
    record_sync_change(
        db=db,
        entity_type="PATIENT",
        entity_id=patient.id,
        operation="DELETE",
        version=patient.version,
        is_deleted=True,
    )
    db.commit()
    return {"status": "deleted", "patient_id": str(patient.id)}


def list_all_duplicates(db: Session) -> list[dict[str, object]]:
    """ဆေးခန်းအတွင်း Duplicate ဖြစ်နိုင်သော လူနာအတွဲများ စာရင်းထုတ်ခြင်း (FR-PAT-008)။"""
    patients = db.scalars(
        select(Patient)
        .where(Patient.is_deleted.is_(False), Patient.merged_into_patient_id.is_(None))
        .order_by(Patient.created_at.asc())
    ).all()
    groups: list[dict[str, object]] = []
    seen_pairs: set[tuple[UUID, UUID]] = set()
    for idx, p1 in enumerate(patients):
        for p2 in patients[idx + 1 :]:
            if p1.dob != p2.dob:
                continue
            same_phone = p1.normalized_phone == p2.normalized_phone
            same_name = p1.full_name.strip().lower() == p2.full_name.strip().lower()
            if same_phone or same_name:
                pair = (p1.id, p2.id)
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    groups.append(
                        {
                            "primary_patient_id": str(p1.id),
                            "primary_name": p1.full_name,
                            "duplicate_patient_id": str(p2.id),
                            "duplicate_name": p2.full_name,
                            "dob": p1.dob.isoformat(),
                            "reason": "PHONE_AND_DOB" if same_phone else "NAME_AND_DOB",
                        }
                    )
    return groups


def merge_patients(
    db: Session,
    actor: AuthenticatedUser,
    payload: PatientMergeRequest,
) -> PatientDetailResponse:
    """Authorized Admin/Doctor မှ Audited Manual Merge ပြုလုပ်ခြင်း (FR-PAT-008)။"""
    if not actor.has_role(ROLE_ADMIN, ROLE_DOCTOR):
        raise AppError(
            status_code=403,
            code="FORBIDDEN_MERGE",
            message="Admin သို့မဟုတ် Doctor များသာ Patient Merge လုပ်နိုင်ပါသည်။",
        )
    if payload.source_patient_id == payload.target_patient_id:
        raise AppError(
            status_code=422,
            code="INVALID_MERGE_TARGETS",
            message="Source နှင့် Target Patient မတူညီရပါမည်။",
        )

    source = db.get(Patient, payload.source_patient_id)
    target = db.get(Patient, payload.target_patient_id)
    if (
        source is None
        or target is None
        or source.is_deleted
        or target.is_deleted
    ):
        raise AppError(status_code=404, code="PATIENT_NOT_FOUND", message="လူနာမတွေ့ရှိပါ။")

    # Relate child records from source to target
    for appt in db.scalars(select(Appointment).where(Appointment.patient_id == source.id)).all():
        appt.patient_id = target.id
    for enc in db.scalars(
        select(ClinicalEncounter).where(ClinicalEncounter.patient_id == source.id)
    ).all():
        enc.patient_id = target.id
    for rx in db.scalars(select(Prescription).where(Prescription.patient_id == source.id)).all():
        rx.patient_id = target.id
    for allergy in source.allergies:
        allergy.patient_id = target.id
    for cond in source.conditions:
        cond.patient_id = target.id
    for contact in source.contacts:
        contact.patient_id = target.id

    if source.user_id is not None:
        if target.user_id is None:
            target.user_id = source.user_id
        source.user_id = None

    source.merged_into_patient_id = target.id
    source.is_deleted = True
    source.deleted_at = datetime.now(UTC)
    source.version += 1
    target.version += 1

    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="PATIENT_MERGED",
        entity_type="PATIENT",
        entity_id=target.id,
        before_after={
            "source_patient_id": str(source.id),
            "target_patient_id": str(target.id),
            "reason": payload.reason,
        },
    )
    record_sync_change(
        db=db,
        entity_type="PATIENT",
        entity_id=source.id,
        operation="DELETE",
        version=source.version,
        is_deleted=True,
    )
    record_sync_change(
        db=db,
        entity_type="PATIENT",
        entity_id=target.id,
        operation="UPSERT",
        version=target.version,
        payload_snapshot={
            "id": str(target.id),
            "clinic_patient_no": target.clinic_patient_no,
            "full_name": target.full_name,
            "dob": target.dob.isoformat(),
            "gender": target.gender,
            "phone": target.phone,
            "version": target.version,
        },
    )
    db.commit()
    db.refresh(target)
    return _to_patient_detail(target)


def link_patient_user(
    db: Session,
    actor: AuthenticatedUser,
    patient_id: UUID,
    payload: LinkUserRequest,
) -> PatientDetailResponse:
    """ရှိပြီးသား လူနာမှတ်တမ်းကို Portal User Account နှင့် ချိတ်ဆက်ခြင်း (FR-PAT-009)။"""
    if not actor.has_role(ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST):
        raise AppError(status_code=403, code="FORBIDDEN", message="ချိတ်ဆက်ခွင့်မရှိပါ။")

    patient = db.get(Patient, patient_id)
    if patient is None or patient.is_deleted:
        raise AppError(status_code=404, code="PATIENT_NOT_FOUND", message="လူနာမတွေ့ရှိပါ။")
    if payload.user_id is not None:
        portal_user = db.get(User, payload.user_id)
    else:
        portal_user = db.scalar(select(User).where(User.email == payload.email))
    if portal_user is None:
        raise AppError(status_code=404, code="USER_NOT_FOUND", message="User မတွေ့ရှိပါ။")

    existing_link = db.scalar(
        select(Patient).where(
            Patient.user_id == portal_user.id,
            Patient.id != patient_id,
        )
    )
    if existing_link is not None:
        if not existing_link.is_deleted:
            raise AppError(
                status_code=409,
                code="USER_ALREADY_LINKED",
                message="ဤ Portal User သည် အခြားလူနာတစ်ဦးနှင့် ချိတ်ဆက်ပြီးသား ဖြစ်ပါသည်။",
            )
        existing_link.user_id = None
        db.flush()

    patient.user_id = portal_user.id
    patient.version += 1
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="PATIENT_USER_LINKED",
        entity_type="PATIENT",
        entity_id=patient.id,
        before_after={"linked_user_id": str(portal_user.id), "linked_email": portal_user.email},
    )
    record_sync_change(
        db=db,
        entity_type="PATIENT",
        entity_id=patient.id,
        operation="UPSERT",
        version=patient.version,
        payload_snapshot={
            "id": str(patient.id),
            "user_id": str(patient.user_id),
            "clinic_patient_no": patient.clinic_patient_no,
            "full_name": patient.full_name,
            "dob": patient.dob.isoformat(),
            "gender": patient.gender,
            "phone": patient.phone,
            "version": patient.version,
        },
    )
    db.commit()
    db.refresh(patient)
    return _to_patient_detail(patient)
