"""Backend Endpoints အားလုံးနှင့် Edge Cases များအတွက် Coverage Tests (NFR-MNT-004 >= 80%)။"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from uuid import uuid4

from fastapi.testclient import TestClient

from app.config.security import scrub_sensitive_data


def test_auth_register_me_doctors_and_logout_flow(
    client: TestClient,
    staff_users: dict[str, object],
) -> None:
    """FR-AUTH-001, 005, 006: Register, /me GET & PATCH, /doctors နှင့် Logout Revocation။"""
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "newpatient@clinic.mm",
            "password": "StrongPassword123!",
            "full_name": "မောင်မောင်",
            "phone": "0911223344",
        },
    )
    assert reg.status_code == 201
    tokens = reg.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "newpatient@clinic.mm"

    patch_me = client.patch(
        "/api/v1/auth/me",
        headers=headers,
        json={"full_name": "ဦးမောင်မောင်", "phone": "0911223399"},
    )
    assert patch_me.status_code == 200
    assert patch_me.json()["full_name"] == "ဦးမောင်မောင်"

    docs = client.get("/api/v1/auth/doctors", headers=headers)
    assert docs.status_code == 200
    assert len(docs.json()) >= 1

    logout = client.post(
        "/api/v1/auth/logout",
        headers=headers,
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert logout.status_code == 200
    # Revoked refresh token fails with 401
    assert (
        client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": tokens["refresh_token"]},
        ).status_code
        == 401
    )

    assert "Bearer [REDACTED]" in scrub_sensitive_data("Authorization: Bearer eyJhbGciOi")
    assert "[PHONE_REDACTED]" in scrub_sensitive_data("Patient phone 09123456789")
    assert staff_users is not None


def test_admin_users_settings_and_patient_crud_workflows(
    client: TestClient,
    staff_users: dict[str, object],
) -> None:
    """FR-ADMIN-001, 004 & FR-PAT-003..009: Admin User/Settings CRUD, Patient Search/Update/Allergy/Me/Delete။"""
    _, admin_headers = staff_users["admin"]  # type: ignore[misc]
    doc_user, doc_headers = staff_users["doctor"]  # type: ignore[misc]
    pat_user, pat_headers = staff_users["patient"]  # type: ignore[misc]

    # Admin creates and updates a new Nurse user
    created_u = client.post(
        "/api/v1/admin/users",
        headers=admin_headers,
        json={
            "email": "nurse2@clinic.mm",
            "password": "NursePassword123!",
            "full_name": "Nurse Aye",
            "roles": ["NURSE"],
            "permissions": ["CONTENT_AUTHOR"],
        },
    )
    assert created_u.status_code == 201
    uid = created_u.json()["id"]

    upd_u = client.patch(
        f"/api/v1/admin/users/{uid}",
        headers=admin_headers,
        json={"permissions": ["CONTENT_AUTHOR", "CONTENT_REVIEW"], "is_active": True},
    )
    assert upd_u.status_code == 200
    assert "CONTENT_REVIEW" in upd_u.json()["permissions"]

    users_list = client.get("/api/v1/admin/users", headers=admin_headers)
    assert users_list.status_code == 200
    assert len(users_list.json()) >= 5

    # Clinic Settings
    set_upd = client.patch(
        "/api/v1/admin/settings/default_appointment_duration_minutes",
        headers=admin_headers,
        json={"setting_value": "20"},
    )
    assert set_upd.status_code == 200
    assert client.get("/api/v1/admin/settings", headers=admin_headers).status_code == 200

    # Patient create, search, link-user, /patients/me, update, allergy, soft-delete
    pat = client.post(
        "/api/v1/patients",
        headers=doc_headers,
        json={
            "full_name": "U Tun",
            "dob": "1988-08-08",
            "gender": "MALE",
            "phone": "0933334444",
        },
    ).json()
    search = client.get("/api/v1/patients?q=U Tun", headers=doc_headers)
    assert search.status_code == 200 and len(search.json()) >= 1

    client.patch(
        f"/api/v1/patients/{pat['id']}/link-user",
        headers=admin_headers,
        json={"user_id": str(pat_user.id)},
    )
    my_pat = client.get("/api/v1/patients/me", headers=pat_headers)
    assert my_pat.status_code == 200 and my_pat.json()["id"] == pat["id"]

    upd_pat = client.patch(
        f"/api/v1/patients/{pat['id']}",
        headers=doc_headers,
        json={"base_version": my_pat.json()["version"], "address": "Mandalay"},
    )
    assert upd_pat.status_code == 200 and upd_pat.json()["version"] == 3

    allergy = client.post(
        f"/api/v1/patients/{pat['id']}/allergies",
        headers=doc_headers,
        json={"allergen_name": "Ibuprofen", "severity": "MODERATE"},
    )
    assert allergy.status_code == 200 and len(allergy.json()["allergies"]) == 1

    # Appointment reschedule + queue listing
    t1 = (datetime.now(UTC) + timedelta(days=2)).replace(microsecond=0)
    appt = client.post(
        "/api/v1/appointments",
        headers=doc_headers,
        json={
            "patient_id": pat["id"],
            "doctor_id": str(doc_user.id),
            "scheduled_at": t1.isoformat(),
            "visit_type": "CLINIC",
        },
    ).json()
    resched = client.patch(
        f"/api/v1/appointments/{appt['id']}",
        headers=doc_headers,
        json={
            "base_version": appt["version"],
            "scheduled_at": (t1 + timedelta(hours=2)).isoformat(),
        },
    )
    assert resched.status_code == 200
    assert (
        client.get("/api/v1/appointments?queue_only=true", headers=doc_headers).status_code
        == 200
    )

    del_pat = client.delete(f"/api/v1/patients/{pat['id']}", headers=admin_headers)
    assert del_pat.status_code == 200


def test_pharmacy_catalog_knowledge_engagement_and_sync_sub_entities(
    client: TestClient,
    staff_users: dict[str, object],
) -> None:
    """FR-PHARM, FR-KH Engagement, AI Conversations နှင့် Sync Child Entities Coverage Tests။"""
    _, admin_headers = staff_users["admin"]  # type: ignore[misc]
    doc_user, doc_headers = staff_users["doctor"]  # type: ignore[misc]
    _, author_headers = staff_users["author"]  # type: ignore[misc]
    _, reviewer_headers = staff_users["reviewer"]  # type: ignore[misc]
    _, publisher_headers = staff_users["publisher"]  # type: ignore[misc]
    _, pat_headers = staff_users["patient"]  # type: ignore[misc]

    # Medicine CRUD & Adjust
    med = client.post(
        "/api/v1/medicines",
        headers=admin_headers,
        json={
            "name": "Cetirizine",
            "generic_name": "Cetirizine",
            "strength": "10mg",
            "formulation": "Tablet",
            "unit_price": "100.00",
            "initial_stock_qty": 30,
            "reorder_level": 10,
            "batch_number": "CTZ-1",
            "expiry_date": (date.today() + timedelta(days=365)).isoformat(),
        },
    ).json()
    assert (
        client.patch(
            f"/api/v1/medicines/{med['id']}",
            headers=admin_headers,
            json={"unit_price": "120.00"},
        ).status_code
        == 200
    )
    assert (
        client.post(
            "/api/v1/inventory/adjust",
            headers=admin_headers,
            json={"medicine_id": med["id"], "qty_delta": -5, "reason": "Damaged blister pack"},
        ).status_code
        == 200
    )
    assert client.get("/api/v1/medicines", headers=doc_headers).status_code == 200
    assert client.get("/api/v1/inventory", headers=admin_headers).status_code == 200
    assert client.delete(f"/api/v1/medicines/{med['id']}", headers=admin_headers).status_code == 200

    # Knowledge draft update, review, publish, bookmark, reading history, feedback, expire check
    cats = client.get("/api/v1/knowledge/categories").json()
    src = client.post(
        "/api/v1/admin/knowledge/sources",
        headers=publisher_headers,
        json={
            "organization": "CDC",
            "title": "Healthy Sleep Guide",
            "source_url": "https://www.cdc.gov/sleep",
            "license_code": "PUBLIC-DOMAIN",
            "reuse_status": "APPROVED",
            "attribution_text": "Public domain guidance from CDC.",
        },
    ).json()
    draft = client.post(
        "/api/v1/admin/knowledge/articles",
        headers=author_headers,
        json={
            "category_id": cats[4]["id"],
            "source_id": src["id"],
            "slug": "healthy-sleep-habits",
            "language_code": "en",
            "title": "Healthy Sleep Habits",
            "summary": "Tips for better sleep hygiene and daily rest.",
            "body_json": {"overview": "Maintain a regular sleep schedule and limit caffeine."},
        },
    ).json()
    art_id = draft["article_id"]
    upd_draft = client.patch(
        f"/api/v1/admin/knowledge/articles/{art_id}",
        headers=author_headers,
        json={
            "language_code": "en",
            "title": "Healthy Sleep Habits Updated",
            "summary": "Updated tips for restorative sleep hygiene.",
            "body_json": {"overview": "Maintain a consistent sleep schedule every evening."},
        },
    ).json()
    ver_id = upd_draft["version"]["id"]
    client.post(
        f"/api/v1/admin/knowledge/articles/{art_id}/submit-review?version_id={ver_id}",
        headers=author_headers,
    )
    client.post(
        f"/api/v1/admin/knowledge/articles/{art_id}/approve",
        headers=reviewer_headers,
        json={"version_id": ver_id, "review_type": "MEDICAL", "decision": "APPROVED"},
    )
    client.post(
        f"/api/v1/admin/knowledge/articles/{art_id}/publish",
        headers=publisher_headers,
        json={"version_id": ver_id, "next_review_due": (date.today() - timedelta(days=1)).isoformat()},
    )

    assert client.get("/api/v1/knowledge/articles").status_code == 200
    assert client.get(f"/api/v1/knowledge/articles/{art_id}").status_code == 200
    assert client.get("/api/v1/knowledge/sync/manifest").status_code == 200

    # Bookmarks, reading history, feedback
    assert (
        client.post(
            "/api/v1/knowledge/bookmarks",
            headers=pat_headers,
            json={"article_id": art_id},
        ).status_code
        == 201
    )
    assert len(client.get("/api/v1/knowledge/bookmarks", headers=pat_headers).json()) == 1
    assert (
        client.put(
            "/api/v1/knowledge/reading-history",
            headers=pat_headers,
            json={"article_id": art_id},
        ).status_code
        == 200
    )
    assert (
        client.post(
            "/api/v1/knowledge/feedback",
            headers=pat_headers,
            json={"version_id": ver_id, "language_code": "en", "message": "Very helpful!"},
        ).status_code
        == 201
    )
    assert (
        client.delete(f"/api/v1/knowledge/bookmarks/{art_id}", headers=pat_headers).status_code
        == 200
    )

    # AI ask + conversation list/get/delete
    ask = client.post(
        "/api/v1/ai/ask",
        headers=pat_headers,
        json={"question": "How can I maintain healthy sleep habits?", "language_code": "en"},
    ).json()
    conv_id = ask["conversation_id"]
    assert len(client.get("/api/v1/ai/conversations", headers=pat_headers).json()) >= 1
    assert client.get(f"/api/v1/ai/conversations/{conv_id}", headers=pat_headers).status_code == 200
    assert client.delete(f"/api/v1/ai/conversations/{conv_id}", headers=pat_headers).status_code == 200

    # Expire overdue review check
    exp = client.post("/api/v1/admin/knowledge/expire-overdue", headers=admin_headers)
    assert exp.status_code == 200 and exp.json()["expired_count"] >= 1

    # Sync push child entities + status
    pat_id = str(uuid4())
    enc_id = str(uuid4())
    appt_id = str(uuid4())
    dev_id = str(uuid4())
    push = client.post(
        "/api/v1/sync/push",
        headers=doc_headers,
        json={
            "device_id": dev_id,
            "idempotency_key": str(uuid4()),
            "items": [
                {
                    "entity_type": "PATIENT",
                    "entity_id": pat_id,
                    "operation": "UPSERT",
                    "base_version": 0,
                    "payload": {
                        "full_name": "Sync Child Patient",
                        "dob": "1993-04-04",
                        "gender": "FEMALE",
                        "phone": "0910101010",
                    },
                },
                {
                    "entity_type": "APPOINTMENT",
                    "entity_id": appt_id,
                    "operation": "UPSERT",
                    "base_version": 0,
                    "payload": {
                        "patient_id": pat_id,
                        "doctor_id": str(doc_user.id),
                        "scheduled_at": (datetime.now(UTC) + timedelta(days=3)).isoformat(),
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
                        "chief_complaint": "Offline cough",
                    },
                },
                {
                    "entity_type": "VITAL_SIGN",
                    "entity_id": str(uuid4()),
                    "operation": "UPSERT",
                    "base_version": 0,
                    "payload": {
                        "encounter_id": enc_id,
                        "bp_systolic": 118,
                        "bp_diastolic": 76,
                        "weight_kg": 60,
                        "height_cm": 165,
                    },
                },
                {
                    "entity_type": "CLINICAL_NOTE",
                    "entity_id": str(uuid4()),
                    "operation": "UPSERT",
                    "base_version": 0,
                    "payload": {
                        "encounter_id": enc_id,
                        "note_type": "CLINICAL_SOAP",
                        "content": "Mild cough without fever.",
                    },
                },
                {
                    "entity_type": "PRESCRIPTION",
                    "entity_id": str(uuid4()),
                    "operation": "UPSERT",
                    "base_version": 0,
                    "payload": {
                        "patient_id": pat_id,
                        "encounter_id": enc_id,
                        "notes": "Draft offline rx",
                    },
                },
            ],
        },
    )
    assert push.status_code == 200
    assert all(r["status"] == "SYNCED" for r in push.json()["results"])
    assert client.get(f"/api/v1/sync/status?device_id={dev_id}", headers=doc_headers).status_code == 200
