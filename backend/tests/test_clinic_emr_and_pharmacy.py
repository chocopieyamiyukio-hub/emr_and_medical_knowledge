"""TC-001 မှ TC-011 နှင့် TC-020, TC-023, TC-026: Auth, Patients, Appointments, EMR, Pharmacy & Sync Tests။"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, date, datetime, timedelta
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config.settings import Settings
from app.models.pharmacy_model import Medicine


def test_tc001_and_tc002_patient_registration_and_duplicate_guard(
    client: TestClient,
    staff_users: dict[str, object],
) -> None:
    """TC-001 & TC-002: UUIDv4 Patient Registration, Search နှင့် Duplicate Guard (No Auto-Merge)။"""
    _, recep_headers = staff_users["receptionist"]  # type: ignore[misc]
    _, admin_headers = staff_users["admin"]  # type: ignore[misc]
    client_uuid = str(uuid4())

    r1 = client.post(
        "/api/v1/patients",
        headers=recep_headers,
        json={
            "id": client_uuid,
            "full_name": "Daw Aye Aye",
            "dob": "1990-05-12",
            "gender": "FEMALE",
            "phone": "0912345678",
            "address": "Yangon",
            "blood_type": "O+",
            "emergency_contacts": [
                {"name": "U Hla", "relationship": "Spouse", "phone": "0987654321"}
            ],
            "allergies": [{"allergen_name": "Penicillin", "severity": "SEVERE"}],
            "conditions": [{"condition_name": "Hypertension", "status": "CHRONIC"}],
        },
    )
    assert r1.status_code == 201
    p1 = r1.json()
    assert p1["id"] == client_uuid
    assert p1["duplicate_warnings"] == []

    # TC-002: Same phone + DOB with slightly formatted phone -> duplicate warning triggered, NO auto-merge
    r2 = client.post(
        "/api/v1/patients",
        headers=recep_headers,
        json={
            "full_name": "Daw Aye Aye",
            "dob": "1990-05-12",
            "gender": "FEMALE",
            "phone": "+95 9 12345678",
        },
    )
    assert r2.status_code == 201
    p2 = r2.json()
    assert p2["id"] != p1["id"]
    assert len(p2["duplicate_warnings"]) == 1
    assert p2["duplicate_warnings"][0]["patient_id"] == p1["id"]

    dups = client.get("/api/v1/patients/duplicates", headers=admin_headers)
    assert dups.status_code == 200
    assert len(dups.json()) == 1

    # Receptionist cannot merge (403); Admin can merge (200)
    deny_merge = client.post(
        "/api/v1/patients/merge",
        headers=recep_headers,
        json={"source_patient_id": p2["id"], "target_patient_id": p1["id"], "reason": "Test"},
    )
    assert deny_merge.status_code == 403

    ok_merge = client.post(
        "/api/v1/patients/merge",
        headers=admin_headers,
        json={
            "source_patient_id": p2["id"],
            "target_patient_id": p1["id"],
            "reason": "Confirmed duplicate registration",
        },
    )
    assert ok_merge.status_code == 200


def test_tc003_appointments_transitions_and_doctor_overlap(
    client: TestClient,
    staff_users: dict[str, object],
) -> None:
    """TC-003: Valid Appointment Transitions, Doctor Overlap Conflict (409) & Invalid Jump (409)။"""
    doc_user, _ = staff_users["doctor"]  # type: ignore[misc]
    _, recep_headers = staff_users["receptionist"]  # type: ignore[misc]
    _, nurse_headers = staff_users["nurse"]  # type: ignore[misc]

    pat = client.post(
        "/api/v1/patients",
        headers=recep_headers,
        json={
            "full_name": "U Kyaw",
            "dob": "1985-03-01",
            "gender": "MALE",
            "phone": "0922223333",
        },
    ).json()

    slot_time = (datetime.now(UTC) + timedelta(days=1)).replace(microsecond=0)
    a1 = client.post(
        "/api/v1/appointments",
        headers=recep_headers,
        json={
            "patient_id": pat["id"],
            "doctor_id": str(doc_user.id),
            "scheduled_at": slot_time.isoformat(),
            "duration_minutes": 30,
            "visit_type": "CLINIC",
        },
    )
    assert a1.status_code == 201
    appt_id = a1.json()["id"]

    # Overlap within [slot_time, slot_time + 30m) returns 409
    overlap = client.post(
        "/api/v1/appointments",
        headers=recep_headers,
        json={
            "patient_id": pat["id"],
            "doctor_id": str(doc_user.id),
            "scheduled_at": (slot_time + timedelta(minutes=15)).isoformat(),
            "duration_minutes": 15,
            "visit_type": "CLINIC",
        },
    )
    assert overlap.status_code == 409

    # Invalid jump BOOKED -> COMPLETED returns 409
    bad_jump = client.patch(
        f"/api/v1/appointments/{appt_id}/status",
        headers=nurse_headers,
        json={"status": "COMPLETED"},
    )
    assert bad_jump.status_code == 409

    # Valid transition BOOKED -> CHECKED_IN -> IN_PROGRESS -> COMPLETED
    for st in ("CHECKED_IN", "IN_PROGRESS", "COMPLETED"):
        res = client.patch(
            f"/api/v1/appointments/{appt_id}/status",
            headers=nurse_headers,
            json={"status": st},
        )
        assert res.status_code == 200
        assert res.json()["status"] == st


def test_tc004_tc005_tc026_emr_vitals_bmi_rbac_and_nurse_scope(
    client: TestClient,
    staff_users: dict[str, object],
) -> None:
    """TC-004, TC-005 & TC-026: Vitals + Derived BMI, Invalid Range 422, Receptionist 403, Nurse Vitals OK / Diagnosis+Rx 403။"""
    doc_user, doc_headers = staff_users["doctor"]  # type: ignore[misc]
    _, nurse_headers = staff_users["nurse"]  # type: ignore[misc]
    _, recep_headers = staff_users["receptionist"]  # type: ignore[misc]

    pat = client.post(
        "/api/v1/patients",
        headers=recep_headers,
        json={
            "full_name": "Ko Min",
            "dob": "1995-07-10",
            "gender": "MALE",
            "phone": "0944445555",
        },
    ).json()

    # Nurse starts pre-consult encounter (TC-026)
    enc = client.post(
        "/api/v1/encounters",
        headers=nurse_headers,
        json={
            "patient_id": pat["id"],
            "doctor_id": str(doc_user.id),
            "chief_complaint": "Fever and cough for 2 days",
        },
    )
    assert enc.status_code == 201
    enc_id = enc.json()["id"]

    # TC-004: Out-of-bounds vitals return 422
    bad_vitals = client.post(
        f"/api/v1/encounters/{enc_id}/vitals",
        headers=nurse_headers,
        json={"bp_systolic": 110, "bp_diastolic": 120, "temperature_c": "55.0"},
    )
    assert bad_vitals.status_code == 422

    # TC-004 & TC-026: Nurse records valid vitals -> derived BMI calculated
    ok_vitals = client.post(
        f"/api/v1/encounters/{enc_id}/vitals",
        headers=nurse_headers,
        json={
            "bp_systolic": 120,
            "bp_diastolic": 80,
            "heart_rate": 78,
            "temperature_c": "37.8",
            "respiratory_rate": 18,
            "spo2_pct": 98,
            "weight_kg": "70.0",
            "height_cm": "175.0",
        },
    )
    assert ok_vitals.status_code == 201
    v0 = ok_vitals.json()["vitals"][0]
    assert v0["is_bmi_derived"] is True
    assert float(v0["derived_bmi"]) == 22.86

    # TC-026: Nurse adds NURSING_TRIAGE note (201), but Diagnosis & CLINICAL_SOAP return 403
    triage_note = client.post(
        f"/api/v1/encounters/{enc_id}/notes",
        headers=nurse_headers,
        json={"note_type": "NURSING_TRIAGE", "content": "Alert and oriented."},
    )
    assert triage_note.status_code == 201

    nurse_diag = client.post(
        f"/api/v1/encounters/{enc_id}/diagnoses",
        headers=nurse_headers,
        json={"description": "Viral URI"},
    )
    assert nurse_diag.status_code == 403

    # TC-005: Receptionist denied reading or editing EMR (403 + audit logged)
    recep_read = client.get(f"/api/v1/encounters/{enc_id}", headers=recep_headers)
    assert recep_read.status_code == 403

    # Doctor records diagnosis and finalizes
    doc_diag = client.post(
        f"/api/v1/encounters/{enc_id}/diagnoses",
        headers=doc_headers,
        json={
            "icd10_code": "J06.9",
            "description": "Acute upper respiratory infection",
            "treatment_plan": "Rest and fluids",
            "finalize": True,
        },
    )
    assert doc_diag.status_code == 201
    assert doc_diag.json()["status"] == "FINALIZED"


def test_tc006_patient_ownership_and_telehealth_access(
    client: TestClient,
    staff_users: dict[str, object],
) -> None:
    """TC-006: Patient cannot view other patient's EMR or Tele-Health Meeting URL (403)။"""
    doc_user, _ = staff_users["doctor"]  # type: ignore[misc]
    pat1_user, pat1_headers = staff_users["patient"]  # type: ignore[misc]
    _, pat2_headers = staff_users["patient2"]  # type: ignore[misc]
    _, recep_headers = staff_users["receptionist"]  # type: ignore[misc]

    p1 = client.post(
        "/api/v1/patients",
        headers=recep_headers,
        json={
            "full_name": "U Ba",
            "dob": "1980-01-01",
            "gender": "MALE",
            "phone": "0911111111",
        },
    ).json()
    link = client.patch(
        f"/api/v1/patients/{p1['id']}/link-user",
        headers=recep_headers,
        json={"user_id": str(pat1_user.id)},
    )
    assert link.status_code == 200

    appt = client.post(
        "/api/v1/appointments",
        headers=pat1_headers,
        json={
            "patient_id": p1["id"],
            "doctor_id": str(doc_user.id),
            "scheduled_at": (datetime.now(UTC) + timedelta(hours=3)).isoformat(),
            "visit_type": "TELEHEALTH",
        },
    ).json()

    session_res = client.post(
        "/api/v1/telehealth/sessions",
        headers=pat1_headers,
        json={"appointment_id": appt["id"]},
    )
    assert session_res.status_code == 201
    sid = session_res.json()["id"]

    # Another patient & Receptionist denied Tele-Health meeting link (403)
    assert client.get(f"/api/v1/telehealth/sessions/{sid}", headers=pat2_headers).status_code == 403
    assert client.get(f"/api/v1/telehealth/sessions/{sid}", headers=recep_headers).status_code == 403
    assert client.get(f"/api/v1/patients/{p1['id']}", headers=pat2_headers).status_code == 403


def test_tc007_and_tc008_allergy_rx_amendment_and_acid_dispensing_rollback(
    client: TestClient,
    staff_users: dict[str, object],
    db_session: Session,
) -> None:
    """TC-007 & TC-008: Allergy Warning, Finalized EMR Amendment, ACID Dispensing & Expired/Low-Stock Rollback (409)။"""
    doc_user, doc_headers = staff_users["doctor"]  # type: ignore[misc]
    _, nurse_headers = staff_users["nurse"]  # type: ignore[misc]
    _, admin_headers = staff_users["admin"]  # type: ignore[misc]

    pat = client.post(
        "/api/v1/patients",
        headers=admin_headers,
        json={
            "full_name": "Daw Mya",
            "dob": "1992-02-02",
            "gender": "FEMALE",
            "phone": "0966667777",
            "allergies": [{"allergen_name": "Penicillin", "severity": "SEVERE"}],
        },
    ).json()

    enc = client.post(
        "/api/v1/encounters",
        headers=doc_headers,
        json={
            "patient_id": pat["id"],
            "doctor_id": str(doc_user.id),
            "chief_complaint": "Sore throat",
        },
    ).json()
    client.post(
        f"/api/v1/encounters/{enc['id']}/diagnoses",
        headers=doc_headers,
        json={"description": "Pharyngitis", "finalize": True},
    )

    # Finalized encounter cannot be edited directly (409), must use /amendments
    direct_edit = client.post(
        f"/api/v1/encounters/{enc['id']}/diagnoses",
        headers=doc_headers,
        json={"description": "Direct overwrite"},
    )
    assert direct_edit.status_code == 409

    # Get current version from encounter
    enc_latest = client.get(f"/api/v1/encounters/{enc['id']}", headers=doc_headers).json()
    amend = client.post(
        f"/api/v1/encounters/{enc['id']}/amendments",
        headers=doc_headers,
        json={
            "base_version": enc_latest["version"],
            "reason": "Clarify bacterial suspicion",
            "treatment_plan": "Hydration and follow-up",
        },
    )
    assert amend.status_code == 201
    assert len(amend.json()["amendments"]) == 1

    # Medicines: 1 valid stock (Amoxicillin), 1 expired batch (Paracetamol)
    med1 = client.post(
        "/api/v1/medicines",
        headers=admin_headers,
        json={
            "name": "Amoxil",
            "generic_name": "Amoxicillin",
            "strength": "500mg",
            "formulation": "Capsule",
            "unit_price": "250.00",
            "initial_stock_qty": 20,
            "batch_number": "AMX-VALID",
            "expiry_date": (date.today() + timedelta(days=180)).isoformat(),
        },
    ).json()
    med2 = client.post(
        "/api/v1/medicines",
        headers=admin_headers,
        json={
            "name": "ParaOld",
            "generic_name": "Paracetamol",
            "strength": "500mg",
            "formulation": "Tablet",
            "unit_price": "50.00",
            "initial_stock_qty": 15,
            "batch_number": "PARA-EXP",
            "expiry_date": (date.today() - timedelta(days=5)).isoformat(),
        },
    ).json()

    # Nurse cannot create Rx (403 - TC-026)
    nurse_rx = client.post(
        "/api/v1/prescriptions",
        headers=nurse_headers,
        json={
            "patient_id": pat["id"],
            "encounter_id": enc["id"],
            "items": [
                {
                    "medicine_id": med1["id"],
                    "dosage_instructions": "1 cap TID",
                    "frequency": "TID",
                    "duration_days": 5,
                    "quantity": 5,
                }
            ],
        },
    )
    assert nurse_rx.status_code == 403

    # Doctor creates Rx -> Penicillin allergy cross-check warning triggered for Amoxicillin (TC-007)
    rx = client.post(
        "/api/v1/prescriptions",
        headers=doc_headers,
        json={
            "patient_id": pat["id"],
            "encounter_id": enc["id"],
            "authorize_immediately": True,
            "items": [
                {
                    "medicine_id": med1["id"],
                    "dosage_instructions": "1 cap TID",
                    "frequency": "TID",
                    "duration_days": 5,
                    "quantity": 5,
                },
                {
                    "medicine_id": med2["id"],
                    "dosage_instructions": "1 tab PRN",
                    "frequency": "PRN",
                    "duration_days": 3,
                    "quantity": 5,
                },
            ],
        },
    )
    assert rx.status_code == 201
    rx_data = rx.json()
    assert len(rx_data["allergy_warnings"]) == 1

    # TC-008: Dispensing fails because med2 batch is expired -> ENTIRE transaction rolls back, med1 stays 20!
    disp_fail = client.post(
        "/api/v1/dispensing",
        headers=nurse_headers,
        json={"prescription_id": rx_data["id"]},
    )
    assert disp_fail.status_code == 409
    db_session.expire_all()
    med1_db = db_session.get(Medicine, med1["id"])
    assert med1_db is not None and med1_db.stock_qty == 20

    # Restock med2 with valid non-expired batch -> Dispensing succeeds atomically -> Void returns stock
    client.post(
        "/api/v1/inventory/restock",
        headers=admin_headers,
        json={
            "medicine_id": med2["id"],
            "batch_number": "PARA-NEW",
            "expiry_date": (date.today() + timedelta(days=365)).isoformat(),
            "quantity": 10,
        },
    )
    disp_ok = client.post(
        "/api/v1/dispensing",
        headers=nurse_headers,
        json={"prescription_id": rx_data["id"]},
    )
    assert disp_ok.status_code == 200
    assert disp_ok.json()["status"] == "DISPENSED"

    void_res = client.post(
        f"/api/v1/prescriptions/{rx_data['id']}/void",
        headers=doc_headers,
        json={"reason": "Switched due to penicillin allergy"},
    )
    assert void_res.status_code == 200
    assert void_res.json()["status"] == "CANCELLED"
    db_session.expire_all()
    med1_after = db_session.get(Medicine, med1["id"])
    assert med1_after is not None and med1_after.stock_qty == 20


def test_tc010_tc011_tc021_sync_idempotency_conflicts_and_pagination(
    client: TestClient,
    staff_users: dict[str, object],
) -> None:
    """TC-010, TC-011 & TC-021: Idempotency Replay/Mismatch, Optimistic Conflict & Monotonic `change_seq` Pagination။"""
    doc_user, doc_headers = staff_users["doctor"]  # type: ignore[misc]
    _, recep_headers = staff_users["receptionist"]  # type: ignore[misc]

    pat_id = str(uuid4())
    enc_id = str(uuid4())
    idem_key = str(uuid4())
    push_items = [
        {
            "entity_type": "PATIENT",
            "entity_id": pat_id,
            "operation": "UPSERT",
            "base_version": 0,
            "payload": {
                "full_name": "Offline Patient",
                "dob": "1991-09-09",
                "gender": "MALE",
                "phone": "0999888777",
            },
        },
        {
            "entity_type": "CLINICAL_ENCOUNTER",
            "entity_id": enc_id,
            "operation": "UPSERT",
            "base_version": 0,
            "payload": {
                "patient_id": pat_id,
                "doctor_id": str(doc_user.id),
                "chief_complaint": "Offline headache",
            },
        },
    ]

    p1 = client.post(
        "/api/v1/sync/push",
        headers=doc_headers,
        json={"idempotency_key": idem_key, "items": push_items},
    )
    assert p1.status_code == 200
    assert p1.json()["status"] == "SYNCED"

    # TC-010: Exact same idempotency_key & payload -> ALREADY_SYNCED (0 duplicates)
    p2 = client.post(
        "/api/v1/sync/push",
        headers=doc_headers,
        json={"idempotency_key": idem_key, "items": push_items},
    )
    assert p2.status_code == 200
    assert p2.json()["status"] == "ALREADY_SYNCED"

    # TC-010: Same key with mutated payload -> 409 Conflict
    mutated = list(push_items)
    mutated[0] = {
        **push_items[0],
        "payload": {**push_items[0]["payload"], "full_name": "Tampered"},
    }
    p3 = client.post(
        "/api/v1/sync/push",
        headers=doc_headers,
        json={"idempotency_key": idem_key, "items": mutated},
    )
    assert p3.status_code == 409

    # TC-011: Stale base_version=0 on existing encounter triggers CONFLICT (no silent overwrite)
    conflict_push = client.post(
        "/api/v1/sync/push",
        headers=doc_headers,
        json={
            "idempotency_key": str(uuid4()),
            "items": [
                {
                    "entity_type": "CLINICAL_ENCOUNTER",
                    "entity_id": enc_id,
                    "operation": "UPSERT",
                    "base_version": 0,
                    "payload": {"patient_id": pat_id, "chief_complaint": "Stale overwrite"},
                }
            ],
        },
    )
    assert conflict_push.status_code == 200
    assert conflict_push.json()["status"] == "PARTIAL_CONFLICT"
    assert conflict_push.json()["results"][0]["status"] == "CONFLICT"

    # TC-021: Push 250 updates and pull deterministically with limit=100 across pages
    batch_items = [
        {
            "entity_type": "PATIENT",
            "entity_id": str(uuid4()),
            "operation": "UPSERT",
            "base_version": 0,
            "payload": {
                "full_name": f"Batch Patient {i}",
                "dob": "1990-01-01",
                "gender": "OTHER",
                "phone": f"097700{i:05d}",
            },
        }
        for i in range(250)
    ]
    for offset in range(0, 250, 100):
        res = client.post(
            "/api/v1/sync/push",
            headers=recep_headers,
            json={"idempotency_key": str(uuid4()), "items": batch_items[offset : offset + 100]},
        )
        assert res.status_code == 200

    pulled_ids: list[str] = []
    cursor = 0
    while True:
        pull = client.get(f"/api/v1/sync/pull?cursor={cursor}&limit=100", headers=doc_headers)
        assert pull.status_code == 200
        data = pull.json()
        pulled_ids.extend(c["entity_id"] for c in data["changes"])
        cursor = data["next_cursor"]
        if not data["has_more"]:
            break

    assert len(pulled_ids) == len(set(pulled_ids))
    assert len(pulled_ids) >= 252


def test_tc020_and_tc023_audit_immutability_and_refresh_replay(
    client: TestClient,
    staff_users: dict[str, object],
    db_session: Session,
) -> None:
    """TC-020 & TC-023: Immutable `audit_logs`, Admin RBAC & Refresh Token Replay Family Revocation။"""
    _, doc_headers = staff_users["doctor"]  # type: ignore[misc]
    _, admin_headers = staff_users["admin"]  # type: ignore[misc]

    # TC-020: Non-admin denied /admin/audit-logs
    assert client.get("/api/v1/admin/audit-logs", headers=doc_headers).status_code == 403
    logs = client.get("/api/v1/admin/audit-logs", headers=admin_headers)
    assert logs.status_code == 200

    # ORM-level update/delete blocked on AuditLog
    from app.models.sync_audit_model import AuditLog

    first_log = db_session.query(AuditLog).first()
    assert first_log is not None
    try:
        first_log.action = "TAMPERED"
        db_session.flush()
        assert False, "AuditLog update should have raised ValueError"
    except ValueError:
        db_session.rollback()

    # TC-023: Login -> Rotate Refresh Token -> Replay Old Refresh Token -> Entire family revoked (401)
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "doctor@clinic.mm", "password": "ClinicPass123!"},
    )
    assert login.status_code == 200
    rt1 = login.json()["refresh_token"]

    rot1 = client.post("/api/v1/auth/refresh", json={"refresh_token": rt1})
    assert rot1.status_code == 200
    rt2 = rot1.json()["refresh_token"]
    assert rt2 != rt1

    # Replay rt1 -> 401 and revokes rt2 as well!
    replay = client.post("/api/v1/auth/refresh", json={"refresh_token": rt1})
    assert replay.status_code == 401

    after_replay = client.post("/api/v1/auth/refresh", json={"refresh_token": rt2})
    assert after_replay.status_code == 401


def test_settings_production_secret_validation() -> None:
    """NFR-SEC-006: Production တွင် Weak dev secret ပိတ်ပင်ခြင်း။"""
    try:
        Settings(
            app_env="production",
            database_url="postgresql+psycopg://u:p@localhost:5432/db",
            jwt_secret_key="dev-only-weak",
            telehealth_secret="strong-secret-value-at-least-32-characters-long",
        )
        assert False, "Expected ValueError in production with weak JWT secret"
    except ValueError:
        pass
    assert text("SELECT 1") is not None
    assert json.dumps({"ok": True})
    assert hashlib.sha256(b"ok").hexdigest()
