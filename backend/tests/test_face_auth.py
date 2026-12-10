"""Face Authentication Unit & API Tests (AES-GCM, 1:1 Matcher, Consent, Liveness, RBAC, Lockout)."""

from __future__ import annotations

import math
from typing import Any
from uuid import UUID

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config.biometric_crypto import decrypt_embedding, encrypt_embedding
from app.config.face_engine import FaceEngineClient, get_face_engine_client
from app.config.security import rate_limiter
from app.controllers.face_matcher import verify_1_to_1
from app.main import app
from app.models.face_model import FaceAuthAttempt, FaceTemplate
from app.models.sync_audit_model import AuditLog
from app.models.user_model import User


def _unit_vec(seed_idx: int, dim: int = 512) -> list[float]:
    vec = [0.0] * dim
    vec[seed_idx % dim] = 1.0
    vec[(seed_idx + 1) % dim] = 0.25
    norm = math.sqrt(sum(v * v for v in vec))
    return [v / norm for v in vec]


def _make_engine_client(
    *,
    embedding: list[float],
    pad_score: float = 0.92,
    quality_passed: bool = True,
    face_count: int = 1,
    yaws: list[float] | None = None,
    status_code: int = 200,
) -> FaceEngineClient:
    """Create a FaceEngineClient backed by httpx.MockTransport."""

    def _handler(request: httpx.Request) -> httpx.Response:
        if status_code != 200:
            return httpx.Response(status_code=status_code, json={"detail": "ENGINE_ERROR"})

        # Count multipart parts named 'frames'
        body = request.content.decode("latin-1")
        frame_count = max(body.count('name="frames"'), 1)
        frames_out: list[dict[str, Any]] = []
        for idx in range(frame_count):
            yaw = yaws[idx] if (yaws and idx < len(yaws)) else (0.0 if idx == 0 else 15.0)
            faces_list = []
            for _ in range(face_count):
                faces_list.append(
                    {
                        "bbox": [60.0, 60.0, 220.0, 240.0],
                        "det_score": 0.96,
                        "kps": [
                            [110.0, 120.0],
                            [170.0, 120.0],
                            [140.0, 155.0],
                            [115.0, 195.0],
                            [165.0, 195.0],
                        ],
                        "embedding": embedding,
                        "quality": {
                            "width_px": 160,
                            "height_px": 180,
                            "det_score": 0.96,
                            "blur_variance": 180.0,
                            "brightness": 125.0,
                            "yaw_deg": yaw,
                            "pitch_deg": 2.0,
                            "quality_score": 0.91 if quality_passed else 0.25,
                            "passed": quality_passed,
                            "reasons": [] if quality_passed else ["IMAGE_TOO_BLURRY"],
                        },
                        "pad_score": pad_score,
                    }
                )
            frames_out.append(
                {
                    "frame_index": idx,
                    "face_count": len(faces_list),
                    "faces": faces_list,
                }
            )
        return httpx.Response(
            status_code=200,
            json={
                "model_name": "buffalo_l",
                "model_version": "buffalo_l-w600k_r50-v1",
                "embedding_dim": len(embedding),
                "frames": frames_out,
            },
        )

    return FaceEngineClient(
        base_url="http://face-engine.test",
        api_key="test-key",
        transport=httpx.MockTransport(_handler),
    )


def _dummy_frames(count: int = 3) -> list[tuple[str, tuple[str, bytes, str]]]:
    return [("frames", (f"f{i}.jpg", b"\xff\xd8\xff\xe0fake-jpeg-bytes", "image/jpeg")) for i in range(count)]


def test_aes_gcm_roundtrip_and_tamper_detection() -> None:
    vec = _unit_vec(7)
    aad = b"face-template:user1:enr1"
    ct, nonce, key_id = encrypt_embedding(vec, aad=aad)
    recovered = decrypt_embedding(ct, nonce, expected_dim=512, aad=aad, key_id=key_id)
    assert len(recovered) == 512
    assert all(abs(a - b) < 1e-6 for a, b in zip(vec, recovered, strict=True))

    # Wrong AAD must fail authentication tag
    with pytest.raises(ValueError, match="FACE_TEMPLATE_INTEGRITY_ERROR"):
        decrypt_embedding(ct, nonce, expected_dim=512, aad=b"wrong-aad", key_id=key_id)


def test_matcher_1_to_1_accept_and_reject() -> None:
    v1 = _unit_vec(3)
    v_impostor = _unit_vec(100)
    ok, score = verify_1_to_1(v1, [v1], threshold=0.55)
    assert ok is True
    assert score > 0.99

    ok2, score2 = verify_1_to_1(v_impostor, [v1], threshold=0.55)
    assert ok2 is False
    assert score2 < 0.1


def test_enroll_requires_consent_and_step_up_password(
    client: TestClient,
    staff_users: dict[str, tuple[User, dict[str, str]]],
) -> None:
    doctor, headers = staff_users["doctor"]
    doc_vec = _unit_vec(10)
    app.dependency_overrides[get_face_engine_client] = lambda: _make_engine_client(embedding=doc_vec)

    ch = client.post(
        "/api/v1/face/challenge",
        json={"purpose": "ENROLL", "user_hint": str(doctor.id)},
    )
    assert ch.status_code == 200
    cid = ch.json()["challenge_id"]

    # Wrong password -> 403 STEP_UP_REQUIRED
    bad_pw = client.post(
        "/api/v1/face/enroll",
        headers=headers,
        data={"challenge_id": cid, "current_password": "WrongPassword!"},
        files=_dummy_frames(3),
    )
    assert bad_pw.status_code == 403
    assert bad_pw.json()["error"]["code"] == "STEP_UP_REQUIRED"

    # Correct password but no consent -> 403 CONSENT_REQUIRED
    no_consent = client.post(
        "/api/v1/face/enroll",
        headers=headers,
        data={"challenge_id": cid, "current_password": "ClinicPass123!"},
        files=_dummy_frames(3),
    )
    assert no_consent.status_code == 403
    assert no_consent.json()["error"]["code"] == "CONSENT_REQUIRED"


def test_full_enroll_and_1_to_1_verify_routine_role(
    client: TestClient,
    db_session: Session,
    staff_users: dict[str, tuple[User, dict[str, str]]],
) -> None:
    doctor, headers = staff_users["doctor"]
    doc_vec = _unit_vec(12)
    app.dependency_overrides[get_face_engine_client] = lambda: _make_engine_client(embedding=doc_vec)

    # 1. Grant consent
    c_res = client.post(
        "/api/v1/face/consent",
        headers=headers,
        json={"consent_version": "1.0", "granted_via": "mobile_app"},
    )
    assert c_res.status_code == 201

    # 2. Request enroll challenge & enroll 3 frames
    ch = client.post(
        "/api/v1/face/challenge",
        json={"purpose": "ENROLL", "user_hint": str(doctor.id)},
    ).json()
    e_res = client.post(
        "/api/v1/face/enroll",
        headers=headers,
        data={"challenge_id": ch["challenge_id"], "current_password": "ClinicPass123!"},
        files=_dummy_frames(3),
    )
    assert e_res.status_code == 201
    assert e_res.json()["template_count"] == 3

    # Verify encrypted templates exist in DB & audit log has no embedding vector
    tpls = db_session.scalars(select(FaceTemplate).where(FaceTemplate.user_id == doctor.id)).all()
    assert len(tpls) == 3
    audits = db_session.scalars(select(AuditLog).where(AuditLog.action == "FACE_ENROLLED")).all()
    assert len(audits) == 1
    assert "embedding" not in str(audits[0].before_after)

    # 3. Verify enrollment status
    st = client.get("/api/v1/face/enrollment", headers=headers)
    assert st.status_code == 200
    assert st.json()["enrolled"] is True
    assert st.json()["has_consent"] is True

    # 4. 1:1 Verify login (routine role -> face alone issues TokenResponse)
    v_ch = client.post(
        "/api/v1/face/challenge",
        json={"purpose": "VERIFY", "user_hint": doctor.email},
    ).json()
    v_res = client.post(
        "/api/v1/face/verify",
        data={
            "user_hint": doctor.email,
            "challenge_id": v_ch["challenge_id"],
            "device_name": "Pixel 8",
        },
        files=_dummy_frames(2),
    )
    assert v_res.status_code == 200
    body = v_res.json()
    assert body["access_token"]
    assert body["refresh_token"]
    assert body["user"]["email"] == doctor.email

    # 5. Challenge replay must fail with 401 CHALLENGE_INVALID
    replay = client.post(
        "/api/v1/face/verify",
        data={"user_hint": doctor.email, "challenge_id": v_ch["challenge_id"]},
        files=_dummy_frames(2),
    )
    assert replay.status_code == 401
    assert replay.json()["error"]["code"] == "CHALLENGE_INVALID"


def test_admin_requires_face_plus_password(
    client: TestClient,
    staff_users: dict[str, tuple[User, dict[str, str]]],
) -> None:
    admin, headers = staff_users["admin"]
    admin_vec = _unit_vec(25)
    app.dependency_overrides[get_face_engine_client] = lambda: _make_engine_client(embedding=admin_vec)

    client.post("/api/v1/face/consent", headers=headers, json={"consent_version": "1.0"})
    ch = client.post("/api/v1/face/challenge", json={"purpose": "ENROLL", "user_hint": str(admin.id)}).json()
    assert client.post(
        "/api/v1/face/enroll",
        headers=headers,
        data={"challenge_id": ch["challenge_id"], "current_password": "ClinicPass123!"},
        files=_dummy_frames(3),
    ).status_code == 201

    # Admin face without password -> 403 ADMIN_PASSWORD_REQUIRED
    v_ch1 = client.post("/api/v1/face/challenge", json={"purpose": "VERIFY", "user_hint": admin.email}).json()
    no_pw = client.post(
        "/api/v1/face/verify",
        data={"user_hint": admin.email, "challenge_id": v_ch1["challenge_id"]},
        files=_dummy_frames(2),
    )
    assert no_pw.status_code == 403
    assert no_pw.json()["error"]["code"] == "ADMIN_PASSWORD_REQUIRED"

    # Admin face + valid password -> 200 TokenResponse
    v_ch2 = client.post("/api/v1/face/challenge", json={"purpose": "VERIFY", "user_hint": admin.email}).json()
    ok = client.post(
        "/api/v1/face/verify",
        data={
            "user_hint": admin.email,
            "challenge_id": v_ch2["challenge_id"],
            "password": "ClinicPass123!",
        },
        files=_dummy_frames(2),
    )
    assert ok.status_code == 200
    assert ok.json()["user"]["email"] == admin.email


def test_uniform_401_and_lockout_and_admin_endpoints(
    client: TestClient,
    db_session: Session,
    staff_users: dict[str, tuple[User, dict[str, str]]],
) -> None:
    nurse, nurse_headers = staff_users["nurse"]
    _, admin_headers = staff_users["admin"]
    nurse_vec = _unit_vec(30)
    impostor_vec = _unit_vec(200)

    # Enroll nurse
    app.dependency_overrides[get_face_engine_client] = lambda: _make_engine_client(embedding=nurse_vec)
    client.post("/api/v1/face/consent", headers=nurse_headers, json={"consent_version": "1.0"})
    ch = client.post("/api/v1/face/challenge", json={"purpose": "ENROLL", "user_hint": str(nurse.id)}).json()
    assert client.post(
        "/api/v1/face/enroll",
        headers=nurse_headers,
        data={"challenge_id": ch["challenge_id"], "current_password": "ClinicPass123!"},
        files=_dummy_frames(3),
    ).status_code == 201

    # Switch engine to impostor vector and fail 5 times -> uniform 401 then 429 FACE_LOCKED
    app.dependency_overrides[get_face_engine_client] = lambda: _make_engine_client(embedding=impostor_vec)
    for _ in range(5):
        rate_limiter.clear_all()
        v_ch = client.post("/api/v1/face/challenge", json={"purpose": "VERIFY", "user_hint": nurse.email}).json()
        res = client.post(
            "/api/v1/face/verify",
            data={"user_hint": nurse.email, "challenge_id": v_ch["challenge_id"]},
            files=_dummy_frames(2),
        )
        assert res.status_code == 401
        assert res.json()["error"]["code"] == "FACE_VERIFICATION_FAILED"

    # 6th attempt -> 429 FACE_LOCKED (DB-backed lockout)
    rate_limiter.clear_all()
    v_ch_lock = client.post("/api/v1/face/challenge", json={"purpose": "VERIFY", "user_hint": nurse.email}).json()
    locked = client.post(
        "/api/v1/face/verify",
        data={"user_hint": nurse.email, "challenge_id": v_ch_lock["challenge_id"]},
        files=_dummy_frames(2),
    )
    assert locked.status_code == 429
    assert locked.json()["error"]["code"] == "FACE_LOCKED"

    # Admin can inspect attempts; nurse cannot
    assert client.get("/api/v1/face/admin/attempts", headers=nurse_headers).status_code == 403
    attempts_res = client.get("/api/v1/face/admin/attempts", headers=admin_headers)
    assert attempts_res.status_code == 200
    assert len(attempts_res.json()) >= 5

    # Admin deletes nurse face enrollment -> hard-deletes templates
    del_res = client.delete(f"/api/v1/face/admin/users/{UUID(str(nurse.id))}", headers=admin_headers)
    assert del_res.status_code == 204
    remaining = db_session.scalars(select(FaceTemplate).where(FaceTemplate.user_id == nurse.id)).all()
    assert len(remaining) == 0
    assert db_session.scalars(select(FaceAuthAttempt)).first() is not None


def test_pad_and_pose_challenge_and_engine_unavailable(
    client: TestClient,
    staff_users: dict[str, tuple[User, dict[str, str]]],
) -> None:
    doctor, _ = staff_users["doctor"]
    vec = _unit_vec(40)

    # Low PAD score -> uniform 401
    app.dependency_overrides[get_face_engine_client] = lambda: _make_engine_client(
        embedding=vec, pad_score=0.10
    )
    ch1 = client.post("/api/v1/face/challenge", json={"purpose": "VERIFY", "user_hint": doctor.email}).json()
    r1 = client.post(
        "/api/v1/face/verify",
        data={"user_hint": doctor.email, "challenge_id": ch1["challenge_id"]},
        files=_dummy_frames(2),
    )
    assert r1.status_code == 401
    assert r1.json()["error"]["code"] == "FACE_VERIFICATION_FAILED"

    # Static yaw across frames (photo replay) -> uniform 401
    app.dependency_overrides[get_face_engine_client] = lambda: _make_engine_client(
        embedding=vec, pad_score=0.95, yaws=[1.0, 1.5]
    )
    ch2 = client.post("/api/v1/face/challenge", json={"purpose": "VERIFY", "user_hint": doctor.email}).json()
    r2 = client.post(
        "/api/v1/face/verify",
        data={"user_hint": doctor.email, "challenge_id": ch2["challenge_id"]},
        files=_dummy_frames(2),
    )
    assert r2.status_code == 401
    assert r2.json()["error"]["code"] == "FACE_VERIFICATION_FAILED"

    # Engine 500 -> 503 FACE_ENGINE_UNAVAILABLE
    app.dependency_overrides[get_face_engine_client] = lambda: _make_engine_client(
        embedding=vec, status_code=500
    )
    ch3 = client.post("/api/v1/face/challenge", json={"purpose": "VERIFY", "user_hint": doctor.email}).json()
    r3 = client.post(
        "/api/v1/face/verify",
        data={"user_hint": doctor.email, "challenge_id": ch3["challenge_id"]},
        files=_dummy_frames(1),
    )
    assert r3.status_code == 503
    assert r3.json()["error"]["code"] == "FACE_ENGINE_UNAVAILABLE"
