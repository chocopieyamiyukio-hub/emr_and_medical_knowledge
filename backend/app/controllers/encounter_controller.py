"""Clinical Encounters, Vital Signs (Derived BMI), Notes, Diagnoses, Plans နှင့် Finalized Amendments Controller။"""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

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
from app.controllers.admin_controller import record_audit_log, record_sync_change
from app.controllers.appointment_controller import _verify_active_doctor
from app.models.appointment_model import Appointment
from app.models.encounter_model import (
    ClinicalAmendment,
    ClinicalEncounter,
    ClinicalNote,
    Diagnosis,
    FollowUpRecord,
    TreatmentPlan,
    VitalSign,
)
from app.models.patient_model import Patient
from app.schemas.encounter_schema import (
    AmendmentCreateRequest,
    AmendmentResponse,
    ClinicalNoteInput,
    ClinicalNoteResponse,
    DiagnosisInput,
    DiagnosisResponse,
    EncounterCreateRequest,
    EncounterResponse,
    FollowUpResponse,
    TreatmentPlanResponse,
    VitalSignInput,
    VitalSignResponse,
)


def _deny_receptionist_and_audit(
    db: Session,
    actor: AuthenticatedUser,
    action: str,
    entity_id: UUID | None = None,
) -> None:
    """Receptionist များ EMR ကြည့်ရှု/ပြင်ဆင်မှုကို 403 ဖြင့် ပိတ်ပင်ပြီး Audit မှတ်တမ်းတင်ခြင်း (TC-005)။"""
    if actor.has_role(ROLE_RECEPTIONIST) and not actor.has_role(ROLE_DOCTOR, ROLE_NURSE):
        record_audit_log(
            db=db,
            actor_id=actor.id,
            action=action,
            entity_type="CLINICAL_ENCOUNTER",
            entity_id=entity_id,
            before_after={"role": "RECEPTIONIST", "decision": "DENIED_403"},
        )
        db.commit()
        raise AppError(
            status_code=403,
            code="FORBIDDEN_EMR_ACCESS",
            message="Receptionist များ Clinical EMR မှတ်တမ်းများ ဝင်ရောက်ခွင့်မရှိပါ။",
        )


def _to_encounter_response(db: Session, encounter: ClinicalEncounter) -> EncounterResponse:
    patient = db.get(Patient, encounter.patient_id)
    allergies = (
        [a.allergen_name for a in patient.allergies if not a.is_deleted]
        if patient is not None
        else []
    )
    return EncounterResponse(
        id=encounter.id,
        patient_id=encounter.patient_id,
        doctor_id=encounter.doctor_id,
        appointment_id=encounter.appointment_id,
        encounter_at=encounter.encounter_at,
        chief_complaint=encounter.chief_complaint,
        status=encounter.status,
        finalized_at=encounter.finalized_at,
        version=encounter.version,
        created_at=encounter.created_at,
        updated_at=encounter.updated_at,
        vitals=[VitalSignResponse.model_validate(v) for v in encounter.vitals],
        notes=[ClinicalNoteResponse.model_validate(n) for n in encounter.notes],
        diagnoses=[DiagnosisResponse.model_validate(d) for d in encounter.diagnoses],
        treatment_plans=[
            TreatmentPlanResponse.model_validate(tp) for tp in encounter.treatment_plans
        ],
        follow_ups=[FollowUpResponse.model_validate(fu) for fu in encounter.follow_ups],
        amendments=[AmendmentResponse.model_validate(am) for am in encounter.amendments],
        patient_allergies=allergies,
    )


def _get_encounter_or_404(db: Session, encounter_id: UUID) -> ClinicalEncounter:
    enc = db.get(ClinicalEncounter, encounter_id)
    if enc is None or enc.is_deleted:
        raise AppError(
            status_code=404,
            code="ENCOUNTER_NOT_FOUND",
            message="Clinical encounter မတွေ့ရှိပါ။",
        )
    return enc


def create_encounter(
    db: Session,
    actor: AuthenticatedUser,
    payload: EncounterCreateRequest,
) -> EncounterResponse:
    """Doctor သို့မဟုတ် Pre-consult Nurse မှ Clinical Encounter ဖန်တီးခြင်း (FR-EMR-001, 002)။"""
    _deny_receptionist_and_audit(db, actor, "EMR_CREATE_DENIED")
    if not actor.has_role(ROLE_DOCTOR, ROLE_NURSE):
        raise AppError(
            status_code=403,
            code="FORBIDDEN",
            message="Doctor သို့မဟုတ် Nurse များသာ Encounter စတင်နိုင်ပါသည်။",
        )

    patient = db.get(Patient, payload.patient_id)
    if patient is None or patient.is_deleted:
        raise AppError(status_code=404, code="PATIENT_NOT_FOUND", message="လူနာမတွေ့ရှိပါ။")

    _verify_active_doctor(db, payload.doctor_id)
    if payload.appointment_id is not None:
        appt = db.get(Appointment, payload.appointment_id)
        if appt is None or appt.is_deleted:
            raise AppError(
                status_code=404,
                code="APPOINTMENT_NOT_FOUND",
                message="သက်ဆိုင်ရာ ရက်ချိန်းမတွေ့ရှိပါ။",
            )

    enc_id = payload.id or uuid4()
    if payload.id is not None and db.get(ClinicalEncounter, enc_id) is not None:
        raise AppError(
            status_code=409,
            code="ENCOUNTER_ID_EXISTS",
            message="ဤ Clinical Encounter UUID ရှိပြီးသား ဖြစ်ပါသည်။",
        )
    enc = ClinicalEncounter(
        id=enc_id,
        patient_id=payload.patient_id,
        doctor_id=payload.doctor_id,
        appointment_id=payload.appointment_id,
        encounter_at=payload.encounter_at or datetime.now(UTC),
        chief_complaint=payload.chief_complaint,
        status="DRAFT",
        version=1,
    )
    db.add(enc)
    db.flush()

    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="ENCOUNTER_CREATED",
        entity_type="CLINICAL_ENCOUNTER",
        entity_id=enc.id,
        before_after={"patient_id": str(enc.patient_id), "status": enc.status},
    )
    record_sync_change(
        db=db,
        entity_type="CLINICAL_ENCOUNTER",
        entity_id=enc.id,
        operation="UPSERT",
        version=enc.version,
        payload_snapshot={
            "id": str(enc.id),
            "patient_id": str(enc.patient_id),
            "doctor_id": str(enc.doctor_id),
            "chief_complaint": enc.chief_complaint,
            "status": enc.status,
            "version": enc.version,
        },
    )
    db.commit()
    db.refresh(enc)
    return _to_encounter_response(db, enc)


def list_patient_encounters(
    db: Session,
    actor: AuthenticatedUser,
    patient_id: UUID,
) -> list[EncounterResponse]:
    """လူနာ၏ Encounters နှင့် Medical History အချိန်အစဉ်လိုက် ကြည့်ရှုခြင်း (FR-EMR-007, 013)။"""
    _deny_receptionist_and_audit(db, actor, "EMR_READ_DENIED", patient_id)
    patient = db.get(Patient, patient_id)
    if patient is None or patient.is_deleted:
        raise AppError(status_code=404, code="PATIENT_NOT_FOUND", message="လူနာမတွေ့ရှိပါ။")

    if actor.has_role(ROLE_PATIENT) and not actor.has_role(ROLE_DOCTOR, ROLE_NURSE, ROLE_ADMIN):
        if patient.user_id != actor.id:
            raise AppError(
                status_code=403,
                code="FORBIDDEN_PATIENT_SCOPE",
                message="အခြားလူနာ၏ EMR မှတ်တမ်းကို ကြည့်ရှုခွင့်မရှိပါ။",
            )
    elif not actor.has_role(ROLE_DOCTOR, ROLE_NURSE, ROLE_ADMIN, ROLE_PATIENT):
        raise AppError(status_code=403, code="FORBIDDEN", message="ကြည့်ရှုခွင့်မရှိပါ။")

    rows = db.scalars(
        select(ClinicalEncounter)
        .where(
            ClinicalEncounter.patient_id == patient_id,
            ClinicalEncounter.is_deleted.is_(False),
        )
        .order_by(ClinicalEncounter.encounter_at.desc())
    ).all()
    return [_to_encounter_response(db, r) for r in rows]


def get_encounter(
    db: Session,
    actor: AuthenticatedUser,
    encounter_id: UUID,
) -> EncounterResponse:
    """Encounter တစ်ခုချင်းစီ ကြည့်ရှုခြင်း။"""
    _deny_receptionist_and_audit(db, actor, "EMR_READ_DENIED", encounter_id)
    enc = _get_encounter_or_404(db, encounter_id)
    if actor.has_role(ROLE_PATIENT) and not actor.has_role(ROLE_DOCTOR, ROLE_NURSE, ROLE_ADMIN):
        patient = db.get(Patient, enc.patient_id)
        if patient is None or patient.user_id != actor.id:
            raise AppError(status_code=403, code="FORBIDDEN_PATIENT_SCOPE", message="ကြည့်ရှုခွင့်မရှိပါ။")
    return _to_encounter_response(db, enc)


def record_vital_signs(
    db: Session,
    actor: AuthenticatedUser,
    encounter_id: UUID,
    payload: VitalSignInput,
) -> EncounterResponse:
    """Doctor သို့မဟုတ် Nurse မှ Vital Signs (Derived BMI ပါ) မှတ်တမ်းတင်ခြင်း (FR-EMR-003, TC-004, TC-026)။"""
    _deny_receptionist_and_audit(db, actor, "EMR_VITALS_DENIED", encounter_id)
    if not actor.has_role(ROLE_DOCTOR, ROLE_NURSE):
        raise AppError(status_code=403, code="FORBIDDEN", message="Vitals မှတ်တမ်းတင်ခွင့်မရှိပါ။")

    enc = _get_encounter_or_404(db, encounter_id)
    if enc.status == "FINALIZED":
        raise AppError(
            status_code=409,
            code="ENCOUNTER_FINALIZED",
            message="Finalized ဖြစ်ပြီးသား Encounter ကို တိုက်ရိုက်ပြင်၍မရပါ；Amendment ကိုသာ အသုံးပြုပါ။",
        )

    derived_bmi = payload.compute_derived_bmi()
    vital = VitalSign(
        encounter_id=enc.id,
        recorded_by=actor.id,
        bp_systolic=payload.bp_systolic,
        bp_diastolic=payload.bp_diastolic,
        heart_rate=payload.heart_rate,
        temperature_c=payload.temperature_c,
        respiratory_rate=payload.respiratory_rate,
        spo2_pct=payload.spo2_pct,
        weight_kg=payload.weight_kg,
        height_cm=payload.height_cm,
        derived_bmi=derived_bmi,
        is_bmi_derived=derived_bmi is not None,
        notes=payload.notes,
        measured_at=payload.measured_at or datetime.now(UTC),
    )
    db.add(vital)
    enc.version += 1
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="VITALS_RECORDED",
        entity_type="CLINICAL_ENCOUNTER",
        entity_id=enc.id,
        before_after={"derived_bmi": str(derived_bmi) if derived_bmi else None},
    )
    record_sync_change(
        db=db,
        entity_type="CLINICAL_ENCOUNTER",
        entity_id=enc.id,
        operation="UPSERT",
        version=enc.version,
        payload_snapshot={
            "id": str(enc.id),
            "patient_id": str(enc.patient_id),
            "doctor_id": str(enc.doctor_id),
            "chief_complaint": enc.chief_complaint,
            "status": enc.status,
            "version": enc.version,
        },
    )
    db.commit()
    db.refresh(enc)
    return _to_encounter_response(db, enc)


def add_clinical_note(
    db: Session,
    actor: AuthenticatedUser,
    encounter_id: UUID,
    payload: ClinicalNoteInput,
) -> EncounterResponse:
    """Doctor Clinical Note သို့မဟုတ် Nurse Triage Note မှတ်တမ်းတင်ခြင်း (FR-EMR-004, TC-026)။"""
    _deny_receptionist_and_audit(db, actor, "EMR_NOTE_DENIED", encounter_id)
    if not actor.has_role(ROLE_DOCTOR, ROLE_NURSE):
        raise AppError(status_code=403, code="FORBIDDEN", message="Note ရေးသားခွင့်မရှိပါ။")

    if (
        actor.has_role(ROLE_NURSE)
        and not actor.has_role(ROLE_DOCTOR)
        and payload.note_type != "NURSING_TRIAGE"
    ):
        raise AppError(
            status_code=403,
            code="FORBIDDEN_NURSE_NOTE_TYPE",
            message="Nurse သည် NURSING_TRIAGE မှတ်တမ်းကိုသာ ရေးသားနိုင်ပါသည်။",
        )

    enc = _get_encounter_or_404(db, encounter_id)
    if enc.status == "FINALIZED":
        raise AppError(
            status_code=409,
            code="ENCOUNTER_FINALIZED",
            message="Finalized ဖြစ်ပြီးသား Encounter ကို Amendment ဖြင့်သာ ပြင်ဆင်ပါ။",
        )

    db.add(
        ClinicalNote(
            encounter_id=enc.id,
            author_id=actor.id,
            note_type=payload.note_type,
            content=payload.content,
        )
    )
    enc.version += 1
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="CLINICAL_NOTE_ADDED",
        entity_type="CLINICAL_ENCOUNTER",
        entity_id=enc.id,
        before_after={"note_type": payload.note_type},
    )
    record_sync_change(
        db=db,
        entity_type="CLINICAL_ENCOUNTER",
        entity_id=enc.id,
        operation="UPSERT",
        version=enc.version,
        payload_snapshot={
            "id": str(enc.id),
            "patient_id": str(enc.patient_id),
            "doctor_id": str(enc.doctor_id),
            "chief_complaint": enc.chief_complaint,
            "status": enc.status,
            "version": enc.version,
        },
    )
    db.commit()
    db.refresh(enc)
    return _to_encounter_response(db, enc)


def add_diagnosis_and_plan(
    db: Session,
    actor: AuthenticatedUser,
    encounter_id: UUID,
    payload: DiagnosisInput,
) -> EncounterResponse:
    """Doctor တစ်ဦးတည်းသာ Diagnosis, Treatment Plan, Follow-up ရေးသားနိုင်ခြင်း (FR-EMR-005, 006, 010, TC-026)။"""
    _deny_receptionist_and_audit(db, actor, "EMR_DIAGNOSIS_DENIED", encounter_id)
    if not actor.has_role(ROLE_DOCTOR):
        record_audit_log(
            db=db,
            actor_id=actor.id,
            action="EMR_DIAGNOSIS_FORBIDDEN",
            entity_type="CLINICAL_ENCOUNTER",
            entity_id=encounter_id,
            before_after={"roles": sorted(actor.roles)},
        )
        db.commit()
        raise AppError(
            status_code=403,
            code="FORBIDDEN_DOCTOR_ONLY",
            message="Doctor တစ်ဦးတည်းသာ Diagnosis နှင့် Treatment Plan ရေးသားနိုင်ပါသည်။",
        )

    enc = _get_encounter_or_404(db, encounter_id)
    if enc.status == "FINALIZED":
        raise AppError(
            status_code=409,
            code="ENCOUNTER_FINALIZED",
            message="Finalized Encounter ကို တိုက်ရိုက်ပြင်ဆင်ခွင့်မရှိပါ；/amendments ကိုသုံးပါ။",
        )

    db.add(
        Diagnosis(
            encounter_id=enc.id,
            author_id=actor.id,
            icd10_code=payload.icd10_code,
            description=payload.description,
            assessment=payload.assessment,
        )
    )
    if payload.treatment_plan:
        db.add(
            TreatmentPlan(
                encounter_id=enc.id,
                author_id=actor.id,
                plan_text=payload.treatment_plan,
            )
        )
    if payload.follow_up_instructions or payload.follow_up_date:
        db.add(
            FollowUpRecord(
                encounter_id=enc.id,
                author_id=actor.id,
                instructions=payload.follow_up_instructions or "Follow up as scheduled",
                follow_up_date=payload.follow_up_date,
            )
        )

    if payload.finalize:
        enc.status = "FINALIZED"
        enc.finalized_at = datetime.now(UTC)
    enc.version += 1

    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="DIAGNOSIS_PLAN_RECORDED",
        entity_type="CLINICAL_ENCOUNTER",
        entity_id=enc.id,
        before_after={"finalized": payload.finalize, "icd10_code": payload.icd10_code},
    )
    record_sync_change(
        db=db,
        entity_type="CLINICAL_ENCOUNTER",
        entity_id=enc.id,
        operation="UPSERT",
        version=enc.version,
        payload_snapshot={
            "id": str(enc.id),
            "patient_id": str(enc.patient_id),
            "doctor_id": str(enc.doctor_id),
            "status": enc.status,
            "version": enc.version,
        },
    )
    db.commit()
    db.refresh(enc)
    return _to_encounter_response(db, enc)


def amend_finalized_encounter(
    db: Session,
    actor: AuthenticatedUser,
    encounter_id: UUID,
    payload: AmendmentCreateRequest,
) -> EncounterResponse:
    """Finalized Encounter ကို Audited Amendment (`clinical_amendments`) ဖြင့်သာ ပြင်ဆင်ခြင်း (FR-EMR-012, TC-007)။"""
    _deny_receptionist_and_audit(db, actor, "EMR_AMEND_DENIED", encounter_id)
    if not actor.has_role(ROLE_DOCTOR):
        raise AppError(
            status_code=403,
            code="FORBIDDEN_DOCTOR_ONLY",
            message="Doctor တစ်ဦးတည်းသာ Clinical Amendment ပြုလုပ်နိုင်ပါသည်။",
        )

    enc = _get_encounter_or_404(db, encounter_id)
    if enc.status != "FINALIZED":
        raise AppError(
            status_code=409,
            code="ENCOUNTER_NOT_FINALIZED",
            message="Finalized ဖြစ်ပြီးသား Encounter များအတွက်သာ Amendment ပြုလုပ်နိုင်ပါသည်။",
        )
    if payload.base_version != enc.version:
        raise AppError(
            status_code=409,
            code="VERSION_CONFLICT",
            message="Encounter version conflict ဖြစ်နေပါသည်။",
            details={"server_version": enc.version},
        )

    diff_payload: dict[str, object] = {}
    if payload.chief_complaint is not None:
        diff_payload["chief_complaint"] = {
            "before": enc.chief_complaint,
            "after": payload.chief_complaint,
        }
        enc.chief_complaint = payload.chief_complaint
    if payload.diagnosis_description is not None:
        diff_payload["diagnosis_added"] = payload.diagnosis_description
        db.add(
            Diagnosis(
                encounter_id=enc.id,
                author_id=actor.id,
                description=payload.diagnosis_description,
                assessment=f"Amendment: {payload.reason}",
            )
        )
    if payload.treatment_plan is not None:
        diff_payload["treatment_plan_added"] = payload.treatment_plan
        db.add(
            TreatmentPlan(
                encounter_id=enc.id,
                author_id=actor.id,
                plan_text=payload.treatment_plan,
            )
        )
    if payload.follow_up_instructions is not None:
        diff_payload["follow_up_added"] = payload.follow_up_instructions
        db.add(
            FollowUpRecord(
                encounter_id=enc.id,
                author_id=actor.id,
                instructions=payload.follow_up_instructions,
            )
        )

    old_ver = enc.version
    enc.version += 1
    db.add(
        ClinicalAmendment(
            encounter_id=enc.id,
            amended_by=actor.id,
            diff_payload=diff_payload,
            reason=payload.reason,
            base_version=old_ver,
            new_version=enc.version,
        )
    )
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="ENCOUNTER_AMENDED",
        entity_type="CLINICAL_ENCOUNTER",
        entity_id=enc.id,
        before_after={"base_version": old_ver, "new_version": enc.version, "diff": diff_payload},
    )
    record_sync_change(
        db=db,
        entity_type="CLINICAL_ENCOUNTER",
        entity_id=enc.id,
        operation="UPSERT",
        version=enc.version,
        payload_snapshot={
            "id": str(enc.id),
            "patient_id": str(enc.patient_id),
            "doctor_id": str(enc.doctor_id),
            "chief_complaint": enc.chief_complaint,
            "status": enc.status,
            "version": enc.version,
        },
    )
    db.commit()
    db.refresh(enc)
    return _to_encounter_response(db, enc)
