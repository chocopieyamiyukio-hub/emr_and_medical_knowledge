"""Offline-First Idempotent Batch Push (`idempotency_key` + `request_hash`) နှင့် Monotonic `change_seq` Pull Sync Controller။"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, date, datetime
from uuid import UUID

from pydantic import ValidationError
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
from app.controllers.appointment_controller import (
    VALID_APPOINTMENT_TRANSITIONS,
    _as_utc,
    _check_doctor_overlap,
    _verify_active_doctor,
)
from app.controllers.patient_controller import normalize_phone
from app.controllers.pharmacy_controller import _check_allergy_conflicts
from app.models.appointment_model import Appointment, TelehealthSession
from app.models.encounter_model import ClinicalEncounter, ClinicalNote, VitalSign
from app.models.knowledge_model import KnowledgeSyncEvent
from app.models.patient_model import Patient, PatientAllergy
from app.models.pharmacy_model import Medicine, Prescription, PrescriptionItem
from app.models.sync_audit_model import DeviceSyncCursor, SyncChangeLog, SyncLog
from app.schemas.encounter_schema import VitalSignInput
from app.schemas.pharmacy_schema import PrescriptionItemInput
from app.schemas.sync_schema import (
    SyncPullItem,
    SyncPullResponse,
    SyncPushItem,
    SyncPushRequest,
    SyncPushResponse,
    SyncPushResultItem,
    SyncStatusResponse,
)

# Parent-before-Child Sync Priority Order (Section 3.3.1)
_ENTITY_PRIORITY = {
    "PATIENT": 1,
    "APPOINTMENT": 2,
    "CLINICAL_ENCOUNTER": 3,
    "VITAL_SIGN": 4,
    "CLINICAL_NOTE": 5,
    "PRESCRIPTION": 6,
}


def _failed_perm(item: SyncPushItem, code: str, message: str) -> SyncPushResultItem:
    return SyncPushResultItem(
        entity_type=item.entity_type,
        entity_id=item.entity_id,
        status="FAILED_PERMANENT",
        error_code=code,
        error_message=message,
    )


def _record_encounter_sync_change(db: Session, enc: ClinicalEncounter) -> None:
    record_sync_change(
        db,
        "CLINICAL_ENCOUNTER",
        enc.id,
        "UPSERT",
        enc.version,
        payload_snapshot={
            "id": str(enc.id),
            "patient_id": str(enc.patient_id),
            "doctor_id": str(enc.doctor_id),
            "appointment_id": str(enc.appointment_id) if enc.appointment_id else None,
            "encounter_at": enc.encounter_at.isoformat(),
            "chief_complaint": enc.chief_complaint,
            "status": enc.status,
            "version": enc.version,
        },
    )


def _compute_payload_hash(items: list[SyncPushItem]) -> str:
    canonical = json.dumps(
        [item.model_dump(mode="json") for item in items],
        ensure_ascii=False,
        sort_keys=True,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _apply_patient_sync(
    db: Session,
    actor: AuthenticatedUser,
    item: SyncPushItem,
) -> SyncPushResultItem:
    if not actor.has_role(ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST):
        return SyncPushResultItem(
            entity_type=item.entity_type,
            entity_id=item.entity_id,
            status="FAILED_PERMANENT",
            error_code="FORBIDDEN",
            error_message="Patient sync ခွင့်ပြုချက်မရှိပါ။",
        )

    existing = db.get(Patient, item.entity_id)
    p = item.payload
    if item.operation == "DELETE":
        if existing is None:
            return SyncPushResultItem(
                entity_type=item.entity_type,
                entity_id=item.entity_id,
                status="SYNCED",
                server_version=1,
            )
        if item.base_version != existing.version:
            return SyncPushResultItem(
                entity_type=item.entity_type,
                entity_id=item.entity_id,
                status="CONFLICT",
                server_version=existing.version,
                conflict_server_snapshot={
                    "full_name": existing.full_name,
                    "phone": existing.phone,
                    "version": existing.version,
                },
            )
        existing.user_id = None
        existing.is_deleted = True
        existing.deleted_at = datetime.now(UTC)
        existing.version += 1
        record_sync_change(db, "PATIENT", existing.id, "DELETE", existing.version, is_deleted=True)
        return SyncPushResultItem(
            entity_type=item.entity_type,
            entity_id=item.entity_id,
            status="SYNCED",
            server_version=existing.version,
        )

    if existing is None:
        try:
            full_name = str(p["full_name"]).strip()
            dob = date.fromisoformat(str(p["dob"]))
            phone = str(p["phone"]).strip()
        except (KeyError, ValueError, TypeError) as exc:
            return _failed_perm(item, "VALIDATION_ERROR", f"Invalid patient payload: {exc}")

        patient = Patient(
            id=item.entity_id,
            clinic_patient_no=str(p.get("clinic_patient_no") or f"SC-OFF-{str(item.entity_id)[:8].upper()}"),
            full_name=full_name,
            dob=dob,
            gender=str(p.get("gender", "UNSPECIFIED")),
            phone=phone,
            normalized_phone=normalize_phone(phone),
            address=p.get("address"),
            blood_type=p.get("blood_type"),
            version=1,
        )
        db.add(patient)
        db.flush()
        for raw_allergy in p.get("allergies") or []:
            if isinstance(raw_allergy, dict) and raw_allergy.get("allergen_name"):
                a_name = str(raw_allergy["allergen_name"]).strip()
                db.add(
                    PatientAllergy(
                        patient_id=patient.id,
                        allergen_name=a_name,
                        normalized_allergen=a_name.lower(),
                        severity=str(raw_allergy.get("severity") or "MODERATE"),
                        reaction_notes=raw_allergy.get("reaction_notes"),
                    )
                )
        db.flush()
        snap = {
            "id": str(patient.id),
            "clinic_patient_no": patient.clinic_patient_no,
            "full_name": patient.full_name,
            "dob": patient.dob.isoformat(),
            "gender": patient.gender,
            "phone": patient.phone,
            "address": patient.address,
            "blood_type": patient.blood_type,
            "version": patient.version,
        }
        record_sync_change(db, "PATIENT", patient.id, "UPSERT", patient.version, payload_snapshot=snap)
        return SyncPushResultItem(
            entity_type=item.entity_type,
            entity_id=item.entity_id,
            status="SYNCED",
            server_version=patient.version,
        )

    if item.base_version != existing.version:
        return SyncPushResultItem(
            entity_type=item.entity_type,
            entity_id=item.entity_id,
            status="CONFLICT",
            server_version=existing.version,
            conflict_server_snapshot={
                "id": str(existing.id),
                "clinic_patient_no": existing.clinic_patient_no,
                "full_name": existing.full_name,
                "dob": existing.dob.isoformat(),
                "gender": existing.gender,
                "phone": existing.phone,
                "address": existing.address,
                "blood_type": existing.blood_type,
                "version": existing.version,
            },
        )

    try:
        if "full_name" in p and p["full_name"] is not None:
            existing.full_name = str(p["full_name"]).strip()
        if "dob" in p and p["dob"] is not None:
            existing.dob = date.fromisoformat(str(p["dob"]))
        if "gender" in p and p["gender"] is not None:
            existing.gender = str(p["gender"])
        if "phone" in p and p["phone"] is not None:
            existing.phone = str(p["phone"]).strip()
            existing.normalized_phone = normalize_phone(existing.phone)
        if "address" in p:
            existing.address = p["address"]
        if "blood_type" in p:
            existing.blood_type = p["blood_type"]
    except (ValueError, TypeError) as exc:
        return _failed_perm(item, "VALIDATION_ERROR", f"Invalid patient update payload: {exc}")

    existing.version += 1
    snap = {
        "id": str(existing.id),
        "clinic_patient_no": existing.clinic_patient_no,
        "full_name": existing.full_name,
        "dob": existing.dob.isoformat(),
        "gender": existing.gender,
        "phone": existing.phone,
        "address": existing.address,
        "blood_type": existing.blood_type,
        "version": existing.version,
    }
    record_sync_change(db, "PATIENT", existing.id, "UPSERT", existing.version, payload_snapshot=snap)
    return SyncPushResultItem(
        entity_type=item.entity_type,
        entity_id=item.entity_id,
        status="SYNCED",
        server_version=existing.version,
    )


def _apply_encounter_sync(
    db: Session,
    actor: AuthenticatedUser,
    item: SyncPushItem,
) -> SyncPushResultItem:
    if not actor.has_role(ROLE_DOCTOR, ROLE_NURSE):
        return SyncPushResultItem(
            entity_type=item.entity_type,
            entity_id=item.entity_id,
            status="FAILED_PERMANENT",
            error_code="FORBIDDEN",
            error_message="Clinical encounter sync ခွင့်ပြုချက်မရှိပါ။",
        )

    existing = db.get(ClinicalEncounter, item.entity_id)
    p = item.payload
    if existing is None:
        try:
            patient_id = UUID(str(p["patient_id"]))
            doctor_id = UUID(str(p.get("doctor_id", actor.id)))
            chief_complaint = str(p["chief_complaint"]).strip()
            appointment_id = UUID(str(p["appointment_id"])) if p.get("appointment_id") else None
            encounter_at = (
                _as_utc(datetime.fromisoformat(str(p["encounter_at"])))
                if p.get("encounter_at")
                else datetime.now(UTC)
            )
        except (KeyError, ValueError, TypeError) as exc:
            return _failed_perm(item, "VALIDATION_ERROR", f"Invalid encounter payload: {exc}")

        patient = db.get(Patient, patient_id)
        if patient is None or patient.is_deleted:
            return _failed_perm(item, "PATIENT_NOT_FOUND", "လူနာမတွေ့ရှိပါ။")
        try:
            _verify_active_doctor(db, doctor_id)
        except AppError as exc:
            return _failed_perm(item, exc.code, exc.message)
        if appointment_id is not None:
            appt = db.get(Appointment, appointment_id)
            if appt is None or appt.is_deleted:
                return _failed_perm(item, "APPOINTMENT_NOT_FOUND", "ရက်ချိန်းမတွေ့ရှိပါ။")

        enc = ClinicalEncounter(
            id=item.entity_id,
            patient_id=patient_id,
            doctor_id=doctor_id,
            appointment_id=appointment_id,
            encounter_at=encounter_at,
            chief_complaint=chief_complaint,
            status="DRAFT",
            version=1,
        )
        db.add(enc)
        db.flush()
        _record_encounter_sync_change(db, enc)
        return SyncPushResultItem(
            entity_type=item.entity_type,
            entity_id=item.entity_id,
            status="SYNCED",
            server_version=enc.version,
        )

    # TC-011: Clinical encounter conflict detection (Silent overwrite လုံးဝမပြုပါ)
    if item.base_version != existing.version:
        return SyncPushResultItem(
            entity_type=item.entity_type,
            entity_id=item.entity_id,
            status="CONFLICT",
            server_version=existing.version,
            conflict_server_snapshot={
                "id": str(existing.id),
                "chief_complaint": existing.chief_complaint,
                "status": existing.status,
                "version": existing.version,
            },
            error_code="VERSION_CONFLICT",
            error_message="Clinical record conflict detected; silent overwrite forbidden.",
        )

    if existing.status == "FINALIZED":
        return SyncPushResultItem(
            entity_type=item.entity_type,
            entity_id=item.entity_id,
            status="CONFLICT",
            server_version=existing.version,
            conflict_server_snapshot={
                "id": str(existing.id),
                "chief_complaint": existing.chief_complaint,
                "status": existing.status,
                "version": existing.version,
            },
            error_code="ENCOUNTER_FINALIZED",
            error_message="Finalized Encounter ကို Direct Sync Overwrite မပြုလုပ်နိုင်ပါ；Amendment ဖြင့်သာ ပြင်ဆင်ပါ။",
        )

    if "chief_complaint" in p:
        existing.chief_complaint = str(p["chief_complaint"])
    existing.version += 1
    _record_encounter_sync_change(db, existing)
    return SyncPushResultItem(
        entity_type=item.entity_type,
        entity_id=item.entity_id,
        status="SYNCED",
        server_version=existing.version,
    )


def _apply_appointment_sync(
    db: Session,
    actor: AuthenticatedUser,
    item: SyncPushItem,
) -> SyncPushResultItem:
    p = item.payload
    try:
        patient_id = UUID(str(p["patient_id"]))
    except (KeyError, ValueError, TypeError) as exc:
        return _failed_perm(item, "VALIDATION_ERROR", f"Invalid appointment patient_id: {exc}")

    patient = db.get(Patient, patient_id)
    if patient is None or patient.is_deleted:
        return _failed_perm(item, "PATIENT_NOT_FOUND", "လူနာမတွေ့ရှိပါ။")

    if (
        actor.has_role(ROLE_PATIENT)
        and not actor.has_role(ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST)
        and patient.user_id != actor.id
    ):
        return _failed_perm(item, "FORBIDDEN", "မိမိရက်ချိန်းကိုသာ Sync လုပ်နိုင်ပါသည်။")

    existing = db.get(Appointment, item.entity_id)
    if existing is None:
        try:
            doctor_id = UUID(str(p["doctor_id"]))
            scheduled_utc = _as_utc(datetime.fromisoformat(str(p["scheduled_at"])))
            duration_minutes = int(p.get("duration_minutes", 15))
            visit_type = str(p.get("visit_type", "CLINIC"))
        except (KeyError, ValueError, TypeError) as exc:
            return _failed_perm(item, "VALIDATION_ERROR", f"Invalid appointment payload: {exc}")

        if duration_minutes <= 0 or visit_type not in ("CLINIC", "TELEHEALTH"):
            return _failed_perm(item, "VALIDATION_ERROR", "Appointment duration or visit_type invalid.")

        try:
            _verify_active_doctor(db, doctor_id)
        except AppError as exc:
            return _failed_perm(item, exc.code, exc.message)

        try:
            _check_doctor_overlap(db, doctor_id, scheduled_utc, duration_minutes)
        except AppError as exc:
            return SyncPushResultItem(
                entity_type=item.entity_type,
                entity_id=item.entity_id,
                status="CONFLICT",
                conflict_server_snapshot=exc.details if isinstance(exc.details, dict) else None,
                error_code=exc.code,
                error_message=exc.message,
            )

        appt = Appointment(
            id=item.entity_id,
            patient_id=patient_id,
            doctor_id=doctor_id,
            scheduled_at=scheduled_utc,
            duration_minutes=duration_minutes,
            visit_type=visit_type,
            reason_for_visit=p.get("reason_for_visit"),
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
        record_sync_change(
            db,
            "APPOINTMENT",
            appt.id,
            "UPSERT",
            appt.version,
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
        return SyncPushResultItem(
            entity_type=item.entity_type,
            entity_id=item.entity_id,
            status="SYNCED",
            server_version=appt.version,
        )

    if item.base_version != existing.version:
        return SyncPushResultItem(
            entity_type=item.entity_type,
            entity_id=item.entity_id,
            status="CONFLICT",
            server_version=existing.version,
            conflict_server_snapshot={
                "id": str(existing.id),
                "status": existing.status,
                "scheduled_at": existing.scheduled_at.isoformat(),
                "version": existing.version,
            },
        )

    if "status" in p and p["status"] not in (None, "PENDING_SYNC", existing.status):
        next_status = str(p["status"])
        allowed = VALID_APPOINTMENT_TRANSITIONS.get(existing.status, set())
        if next_status not in allowed:
            return _failed_perm(
                item,
                "INVALID_STATUS_TRANSITION",
                f"{existing.status} မှ {next_status} သို့ ပြောင်းလဲခွင့်မရှိပါ။",
            )
        existing.status = next_status

    existing.version += 1
    record_sync_change(
        db,
        "APPOINTMENT",
        existing.id,
        "UPSERT",
        existing.version,
        payload_snapshot={
            "id": str(existing.id),
            "patient_id": str(existing.patient_id),
            "doctor_id": str(existing.doctor_id),
            "scheduled_at": existing.scheduled_at.isoformat(),
            "duration_minutes": existing.duration_minutes,
            "visit_type": existing.visit_type,
            "status": existing.status,
            "version": existing.version,
        },
    )
    return SyncPushResultItem(
        entity_type=item.entity_type,
        entity_id=item.entity_id,
        status="SYNCED",
        server_version=existing.version,
    )


def _apply_vital_sync(
    db: Session,
    actor: AuthenticatedUser,
    item: SyncPushItem,
) -> SyncPushResultItem:
    if not actor.has_role(ROLE_DOCTOR, ROLE_NURSE):
        return _failed_perm(item, "FORBIDDEN", "Vital signs sync ခွင့်ပြုချက်မရှိပါ။")

    p = item.payload
    try:
        enc_id = UUID(str(p["encounter_id"]))
    except (KeyError, ValueError, TypeError) as exc:
        return _failed_perm(item, "VALIDATION_ERROR", f"Invalid encounter_id: {exc}")

    enc = db.get(ClinicalEncounter, enc_id)
    if enc is None or enc.is_deleted:
        return _failed_perm(item, "ENCOUNTER_NOT_FOUND", "သက်ဆိုင်ရာ Clinical Encounter မတွေ့ရှိပါ။")
    if enc.status == "FINALIZED":
        return SyncPushResultItem(
            entity_type=item.entity_type,
            entity_id=item.entity_id,
            status="CONFLICT",
            server_version=enc.version,
            error_code="ENCOUNTER_FINALIZED",
            error_message="Finalized Encounter တွင် Vitals ထပ်မံထည့်သွင်း၍မရပါ။",
        )

    vital_payload = {k: v for k, v in p.items() if k not in ("encounter_id", "id")}
    try:
        validated = VitalSignInput.model_validate(vital_payload)
    except (ValidationError, ValueError, TypeError) as exc:
        return _failed_perm(item, "VALIDATION_ERROR", str(exc))

    if db.get(VitalSign, item.entity_id) is None:
        bmi = validated.compute_derived_bmi()
        v = VitalSign(
            id=item.entity_id,
            encounter_id=enc_id,
            recorded_by=actor.id,
            bp_systolic=validated.bp_systolic,
            bp_diastolic=validated.bp_diastolic,
            heart_rate=validated.heart_rate,
            temperature_c=validated.temperature_c,
            respiratory_rate=validated.respiratory_rate,
            spo2_pct=validated.spo2_pct,
            weight_kg=validated.weight_kg,
            height_cm=validated.height_cm,
            derived_bmi=bmi,
            is_bmi_derived=bmi is not None,
            notes=validated.notes,
            measured_at=validated.measured_at or datetime.now(UTC),
        )
        db.add(v)
        enc.version += 1
        db.flush()
        _record_encounter_sync_change(db, enc)
    return SyncPushResultItem(
        entity_type=item.entity_type,
        entity_id=item.entity_id,
        status="SYNCED",
        server_version=1,
    )


def _apply_note_sync(
    db: Session,
    actor: AuthenticatedUser,
    item: SyncPushItem,
) -> SyncPushResultItem:
    if not actor.has_role(ROLE_DOCTOR, ROLE_NURSE):
        return _failed_perm(item, "FORBIDDEN", "Clinical note sync ခွင့်ပြုချက်မရှိပါ။")

    p = item.payload
    note_type = str(p.get("note_type", "CLINICAL_SOAP"))
    if note_type not in ("CLINICAL_SOAP", "NURSING_TRIAGE", "TELEHEALTH_CONSULT"):
        return _failed_perm(item, "VALIDATION_ERROR", f"Invalid note_type: {note_type}")

    if actor.has_role(ROLE_NURSE) and not actor.has_role(ROLE_DOCTOR) and note_type != "NURSING_TRIAGE":
        return _failed_perm(item, "FORBIDDEN", "Nurse သည် NURSING_TRIAGE မှတ်တမ်းသာ Sync လုပ်နိုင်ပါသည်။")

    try:
        enc_id = UUID(str(p["encounter_id"]))
        content = str(p["content"]).strip()
    except (KeyError, ValueError, TypeError) as exc:
        return _failed_perm(item, "VALIDATION_ERROR", f"Invalid clinical note payload: {exc}")
    if not content:
        return _failed_perm(item, "VALIDATION_ERROR", "Note content must not be empty.")

    enc = db.get(ClinicalEncounter, enc_id)
    if enc is None or enc.is_deleted:
        return _failed_perm(item, "ENCOUNTER_NOT_FOUND", "သက်ဆိုင်ရာ Clinical Encounter မတွေ့ရှိပါ။")
    if enc.status == "FINALIZED":
        return SyncPushResultItem(
            entity_type=item.entity_type,
            entity_id=item.entity_id,
            status="CONFLICT",
            server_version=enc.version,
            error_code="ENCOUNTER_FINALIZED",
            error_message="Finalized Encounter တွင် Note ထပ်မံထည့်သွင်း၍မရပါ။",
        )

    if db.get(ClinicalNote, item.entity_id) is None:
        db.add(
            ClinicalNote(
                id=item.entity_id,
                encounter_id=enc_id,
                author_id=actor.id,
                note_type=note_type,
                content=content,
            )
        )
        enc.version += 1
        db.flush()
        _record_encounter_sync_change(db, enc)
    return SyncPushResultItem(
        entity_type=item.entity_type,
        entity_id=item.entity_id,
        status="SYNCED",
        server_version=1,
    )


def _apply_prescription_sync(
    db: Session,
    actor: AuthenticatedUser,
    item: SyncPushItem,
) -> SyncPushResultItem:
    if not actor.has_role(ROLE_DOCTOR):
        return _failed_perm(item, "FORBIDDEN_DOCTOR_ONLY", "Doctor များသာ Prescription Sync လုပ်နိုင်ပါသည်။")

    p = item.payload
    existing = db.get(Prescription, item.entity_id)
    if existing is None:
        try:
            patient_id = UUID(str(p["patient_id"]))
            encounter_id = UUID(str(p["encounter_id"]))
        except (KeyError, ValueError, TypeError) as exc:
            return _failed_perm(item, "VALIDATION_ERROR", f"Invalid prescription payload: {exc}")

        patient = db.get(Patient, patient_id)
        if patient is None or patient.is_deleted:
            return _failed_perm(item, "PATIENT_NOT_FOUND", "လူနာမတွေ့ရှိပါ။")
        enc = db.get(ClinicalEncounter, encounter_id)
        if enc is None or enc.is_deleted or enc.patient_id != patient.id:
            return _failed_perm(item, "ENCOUNTER_NOT_FOUND", "သက်ဆိုင်ရာ Clinical Encounter မတွေ့ရှိပါ။")

        raw_items = p.get("items") or []
        validated_items: list[PrescriptionItemInput] = []
        medicines: list[Medicine] = []
        if raw_items:
            if not isinstance(raw_items, list):
                return _failed_perm(item, "VALIDATION_ERROR", "Prescription items must be a list.")
            for raw_it in raw_items:
                try:
                    parsed_it = PrescriptionItemInput.model_validate(raw_it)
                except (ValidationError, ValueError, TypeError) as exc:
                    return _failed_perm(item, "VALIDATION_ERROR", f"Invalid prescription item: {exc}")
                med = db.get(Medicine, parsed_it.medicine_id)
                if med is None or med.is_deleted:
                    return _failed_perm(
                        item, "MEDICINE_NOT_FOUND", f"ဆေးဝါး {parsed_it.medicine_id} မတွေ့ရှိပါ။"
                    )
                validated_items.append(parsed_it)
                medicines.append(med)

        allergy_warnings = _check_allergy_conflicts(patient, medicines) if medicines else []
        rx = Prescription(
            id=item.entity_id,
            patient_id=patient_id,
            encounter_id=encounter_id,
            prescriber_id=actor.id,
            status="DRAFT",  # FR-RX-008: Offline prescriptions arrive as DRAFT until server validated
            allergy_warnings=allergy_warnings,
            notes=p.get("notes"),
            version=1,
        )
        db.add(rx)
        db.flush()
        for it in validated_items:
            db.add(
                PrescriptionItem(
                    prescription_id=rx.id,
                    medicine_id=it.medicine_id,
                    dosage_instructions=it.dosage_instructions,
                    route=it.route,
                    frequency=it.frequency,
                    duration_days=it.duration_days,
                    quantity=it.quantity,
                )
            )
        db.flush()
        record_sync_change(
            db,
            "PRESCRIPTION",
            rx.id,
            "UPSERT",
            rx.version,
            payload_snapshot={
                "id": str(rx.id),
                "patient_id": str(rx.patient_id),
                "encounter_id": str(rx.encounter_id),
                "status": rx.status,
                "version": rx.version,
            },
        )
        return SyncPushResultItem(
            entity_type=item.entity_type,
            entity_id=item.entity_id,
            status="SYNCED",
            server_version=1,
        )
    return SyncPushResultItem(
        entity_type=item.entity_type,
        entity_id=item.entity_id,
        status="SYNCED",
        server_version=existing.version,
    )


def push_sync_batch(
    db: Session,
    actor: AuthenticatedUser,
    payload: SyncPushRequest,
) -> SyncPushResponse:
    """Idempotent Outbox Sync Push (`idempotency_key` + `request_hash` SHA-256) (FR-SYNC-005, TC-010)။"""
    req_hash = _compute_payload_hash(payload.items)
    existing_log = db.scalar(
        select(SyncLog).where(SyncLog.idempotency_key == payload.idempotency_key)
    )
    if existing_log is not None:
        if existing_log.request_hash != req_hash:
            raise AppError(
                status_code=409,
                code="IDEMPOTENCY_PAYLOAD_MISMATCH",
                message="တူညီသော idempotency_key ဖြင့် Payload မတူညီသော Sync request ပေးပို့မှုကို ငြင်းပယ်ပါသည် (TC-010)။",
            )
        cached_results = (existing_log.response_snapshot or {}).get("results", [])
        return SyncPushResponse(
            idempotency_key=payload.idempotency_key,
            status="ALREADY_SYNCED",
            results=[SyncPushResultItem.model_validate(r) for r in cached_results],
        )

    ordered_items = sorted(
        payload.items,
        key=lambda x: _ENTITY_PRIORITY.get(x.entity_type, 99),
    )

    results: list[SyncPushResultItem] = []
    for item in ordered_items:
        if item.entity_type == "PATIENT":
            res = _apply_patient_sync(db, actor, item)
        elif item.entity_type == "APPOINTMENT":
            res = _apply_appointment_sync(db, actor, item)
        elif item.entity_type == "CLINICAL_ENCOUNTER":
            res = _apply_encounter_sync(db, actor, item)
        elif item.entity_type == "VITAL_SIGN":
            res = _apply_vital_sync(db, actor, item)
        elif item.entity_type == "CLINICAL_NOTE":
            res = _apply_note_sync(db, actor, item)
        elif item.entity_type == "PRESCRIPTION":
            res = _apply_prescription_sync(db, actor, item)
        else:
            res = SyncPushResultItem(
                entity_type=item.entity_type,
                entity_id=item.entity_id,
                status="FAILED_PERMANENT",
                error_code="UNSUPPORTED_ENTITY",
                error_message="Entity type မမှန်ကန်ပါ။",
            )
        results.append(res)

    has_conflict = any(r.status == "CONFLICT" for r in results)
    batch_status = "PARTIAL_CONFLICT" if has_conflict else "SYNCED"

    serialized_results = [r.model_dump(mode="json") for r in results]
    db.add(
        SyncLog(
            user_id=actor.id,
            device_id=payload.device_id,
            idempotency_key=payload.idempotency_key,
            request_hash=req_hash,
            status=batch_status,
            response_snapshot={"results": serialized_results},
        )
    )
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="SYNC_PUSH_BATCH",
        entity_type="SYNC",
        entity_id=payload.idempotency_key,
        before_after={"count": len(results), "status": batch_status},
    )
    db.commit()
    return SyncPushResponse(
        idempotency_key=payload.idempotency_key,
        status=batch_status,
        results=results,
    )


def pull_sync_changes(
    db: Session,
    actor: AuthenticatedUser,
    cursor: int = 0,
    limit: int = 100,
    device_id: UUID | None = None,
) -> SyncPullResponse:
    """Monotonic `change_seq` Cursor Incremental Pull (FR-SYNC-010, TC-021)။"""
    safe_limit = max(1, min(limit, 500))
    rows = db.scalars(
        select(SyncChangeLog)
        .where(SyncChangeLog.change_seq > cursor)
        .order_by(SyncChangeLog.change_seq.asc())
        .limit(safe_limit + 1)
    ).all()

    has_more = len(rows) > safe_limit
    batch = rows[:safe_limit]
    next_cursor = batch[-1].change_seq if batch else cursor

    own_patient_id: UUID | None = None
    if actor.has_role(ROLE_PATIENT) and not actor.has_role(
        ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST
    ):
        own_patient = db.scalar(
            select(Patient).where(Patient.user_id == actor.id, Patient.is_deleted.is_(False))
        )
        own_patient_id = own_patient.id if own_patient is not None else None

    filtered_changes: list[SyncPullItem] = []
    for row in batch:
        snap = row.payload_snapshot or {}
        # Receptionist များသို့ Clinical encounter/prescription payloads မပို့ပါ
        if (
            actor.has_role(ROLE_RECEPTIONIST)
            and not actor.has_role(ROLE_DOCTOR, ROLE_NURSE)
            and row.entity_type in ("CLINICAL_ENCOUNTER", "VITAL_SIGN", "CLINICAL_NOTE", "PRESCRIPTION")
        ):
            continue
        # Patient များသို့ မိမိကိုယ်ပိုင် Records သာ ပို့ပေးသည်
        if own_patient_id is not None:
            if row.entity_type == "PATIENT" and row.entity_id != own_patient_id:
                continue
            if row.entity_type != "PATIENT" and str(snap.get("patient_id")) != str(own_patient_id):
                continue

        filtered_changes.append(
            SyncPullItem(
                change_seq=row.change_seq,
                entity_type=row.entity_type,
                entity_id=row.entity_id,
                operation=row.operation,
                version=row.version,
                is_deleted=row.is_deleted,
                payload_snapshot=row.payload_snapshot,
                changed_at=row.changed_at,
            )
        )

    if device_id is not None:
        dev_cursor = db.get(DeviceSyncCursor, device_id)
        if dev_cursor is None:
            db.add(
                DeviceSyncCursor(
                    device_id=device_id,
                    user_id=actor.id,
                    last_change_seq=next_cursor,
                )
            )
        else:
            dev_cursor.last_change_seq = max(dev_cursor.last_change_seq, next_cursor)
        db.commit()

    return SyncPullResponse(
        cursor=cursor,
        next_cursor=next_cursor,
        has_more=has_more,
        changes=filtered_changes,
    )


def get_sync_status(
    db: Session,
    actor: AuthenticatedUser,
    device_id: UUID | None = None,
) -> SyncStatusResponse:
    """Device Sync Status နှင့် Cursors အခြေအနေ ကြည့်ရှုခြင်း။"""
    latest_seq = int(db.scalar(select(func.max(SyncChangeLog.change_seq))) or 0)
    latest_k_seq = int(
        db.scalar(select(func.max(KnowledgeSyncEvent.knowledge_change_seq))) or 0
    )
    device_seq = 0
    if device_id is not None:
        dev = db.get(DeviceSyncCursor, device_id)
        if dev is not None and dev.user_id == actor.id:
            device_seq = dev.last_change_seq
    pending = max(0, latest_seq - device_seq)
    return SyncStatusResponse(
        latest_change_seq=latest_seq,
        latest_knowledge_seq=latest_k_seq,
        device_last_change_seq=device_seq,
        pending_server_changes=pending,
    )
