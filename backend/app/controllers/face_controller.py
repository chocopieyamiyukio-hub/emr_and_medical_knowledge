"""Face Authentication Controller (Consent, Challenge, Enrollment, 1:1 Verify, Admin Audit)။"""

from __future__ import annotations

import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.config.biometric_crypto import decrypt_embedding, encrypt_embedding
from app.config.face_engine import (
    EngineAnalyzedFace,
    EngineAnalyzeResult,
    FaceEngineClient,
)
from app.config.security import (
    ROLE_ADMIN,
    AppError,
    AuthenticatedUser,
    rate_limiter,
    verify_password,
)
from app.config.settings import settings
from app.controllers.admin_controller import record_audit_log
from app.controllers.auth_controller import issue_token_pair
from app.controllers.face_matcher import verify_1_to_1
from app.models.face_model import (
    BiometricConsent,
    FaceAuthAttempt,
    FaceChallenge,
    FaceEnrollment,
    FaceTemplate,
)
from app.models.user_model import User, UserDevice
from app.schemas.auth_schema import TokenResponse
from app.schemas.face_schema import (
    BiometricConsentRequest,
    BiometricConsentResponse,
    FaceAuthAttemptResponse,
    FaceChallengeRequest,
    FaceChallengeResponse,
    FaceEnrollmentQualityItem,
    FaceEnrollmentResponse,
    FaceEnrollmentStatusResponse,
)

_ALLOWED_IMAGE_CONTENT_TYPES = {"image/jpeg", "image/jpg", "image/png", "application/octet-stream"}
_CHALLENGE_TURN_ACTIONS = ("turn_left", "turn_right")


def _utcnow() -> datetime:
    return datetime.now(UTC)


def _ensure_utc(dt: datetime) -> datetime:
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)


def _hash_ip(client_ip: str) -> str:
    return hashlib.sha256(client_ip.encode("utf-8")).hexdigest()[:32]


def _template_aad(user_id: UUID, enrollment_id: UUID) -> bytes:
    return f"face-template:{user_id}:{enrollment_id}".encode()


def _resolve_user_by_hint(db: Session, user_hint: str | None) -> User | None:
    if not user_hint or not user_hint.strip():
        return None
    cleaned = user_hint.strip()
    try:
        user_uuid = UUID(cleaned)
        return db.get(User, user_uuid)
    except ValueError:
        return db.scalar(select(User).where(User.email == cleaned.lower()))


def _validate_frame_uploads(
    frames: list[tuple[str, bytes, str]],
    min_frames: int,
    max_frames: int,
) -> None:
    if len(frames) < min_frames or len(frames) > max_frames:
        raise AppError(
            status_code=400,
            code="INVALID_FRAME_COUNT",
            message=f"ပုံအရေအတွက်သည် {min_frames} မှ {max_frames} ပုံကြား ဖြစ်ရမည်။",
        )
    for _filename, raw_bytes, content_type in frames:
        if len(raw_bytes) == 0:
            raise AppError(
                status_code=400,
                code="INVALID_FACE_IMAGE",
                message="ပုံဖိုင် ဗလာဖြစ်နေပါသည်။",
            )
        if len(raw_bytes) > settings.face_max_image_bytes:
            raise AppError(
                status_code=413,
                code="IMAGE_TOO_LARGE",
                message="ပုံအရွယ်အစား ကြီးလွန်းပါသည်။ (အများဆုံး 1 MB)",
            )
        if content_type and content_type.lower() not in _ALLOWED_IMAGE_CONTENT_TYPES:
            raise AppError(
                status_code=415,
                code="UNSUPPORTED_MEDIA",
                message="JPEG သို့မဟုတ် PNG ပုံဖိုင်သာ ပံ့ပိုးပါသည်။",
            )


def _consume_challenge(
    db: Session,
    challenge_id: UUID,
    expected_purpose: str,
    expected_user_id: UUID | None = None,
) -> FaceChallenge:
    challenge = db.get(FaceChallenge, challenge_id)
    now = _utcnow()
    if challenge is None or challenge.purpose != expected_purpose:
        raise AppError(
            status_code=401,
            code="CHALLENGE_INVALID",
            message="Liveness challenge မမှန်ကန်ပါ။ ပြန်လည်စတင်ပါ။",
        )
    if challenge.used_at is not None or _ensure_utc(challenge.expires_at) <= now:
        raise AppError(
            status_code=401,
            code="CHALLENGE_INVALID",
            message="Liveness challenge သက်တမ်းကုန်ဆုံးသွားပါပြီ သို့မဟုတ် အသုံးပြုပြီးဖြစ်ပါသည်။",
        )
    if (
        expected_user_id is not None
        and challenge.user_id is not None
        and challenge.user_id != expected_user_id
    ):
        raise AppError(
            status_code=401,
            code="CHALLENGE_INVALID",
            message="Liveness challenge သည် ဤအသုံးပြုသူနှင့် မကိုက်ညီပါ။",
        )
    challenge.used_at = now
    db.flush()
    return challenge


def _check_user_lockout(db: Session, user_id: UUID) -> None:
    """Per-user DB lockout after consecutive face failures within lockout window."""
    window_start = _utcnow() - timedelta(minutes=settings.face_lockout_minutes)
    recent = db.scalars(
        select(FaceAuthAttempt)
        .where(
            FaceAuthAttempt.mode == "VERIFY",
            FaceAuthAttempt.claimed_user_id == user_id,
            FaceAuthAttempt.created_at >= window_start,
        )
        .order_by(desc(FaceAuthAttempt.created_at))
        .limit(settings.face_lockout_max_failures)
    ).all()

    consecutive_failures = 0
    for row in recent:
        if row.result == "SUCCESS":
            break
        if row.result == "REJECT":
            consecutive_failures += 1
    if consecutive_failures >= settings.face_lockout_max_failures:
        raise AppError(
            status_code=429,
            code="FACE_LOCKED",
            message="Face Login မအောင်မြင်မှု များပြားသဖြင့် ယာယီပိတ်ထားပါသည်။ Password ဖြင့် Login ဝင်ပါ။",
        )


def _record_attempt(
    db: Session,
    *,
    mode: str,
    result: str,
    claimed_user_id: UUID | None = None,
    matched_user_id: UUID | None = None,
    failure_code: str | None = None,
    best_score: float | None = None,
    pad_score: float | None = None,
    model_version: str | None = None,
    device_name: str | None = None,
    client_ip: str = "unknown",
    request_id: str | None = None,
) -> None:
    db.add(
        FaceAuthAttempt(
            mode=mode,
            claimed_user_id=claimed_user_id,
            matched_user_id=matched_user_id,
            result=result,
            failure_code=failure_code,
            best_score=best_score,
            pad_score=pad_score,
            model_version=model_version,
            device_name=device_name,
            ip_hash=_hash_ip(client_ip),
            request_id=request_id,
        )
    )


def _extract_single_face_per_frame(
    analysis: EngineAnalyzeResult,
    *,
    strict_quality: bool,
) -> list[tuple[int, EngineAnalyzedFace]]:
    extracted: list[tuple[int, EngineAnalyzedFace]] = []
    for frame in analysis.frames:
        if frame.face_count == 0 or not frame.faces:
            raise AppError(
                status_code=400,
                code="FACE_NOT_DETECTED",
                message="ပုံတွင် မျက်နှာမတွေ့ရှိပါ။ အလင်းရောင်ကောင်းသောနေရာတွင် ပြန်လည်ရိုက်ကူးပါ။",
            )
        if frame.face_count > 1:
            raise AppError(
                status_code=400,
                code="MULTIPLE_FACES",
                message="ပုံတွင် မျက်နှာတစ်ခုထက်ပို၍ တွေ့ရှိပါသည်။ တစ်ဦးတည်းသာ ရိုက်ကူးပါ။",
            )
        face = frame.faces[0]
        if strict_quality and not face.quality.passed:
            raise AppError(
                status_code=400,
                code="FACE_QUALITY_LOW",
                message="ပုံအရည်အသွေး မလုံလောက်ပါ။ မျက်နှာကို ရှင်းလင်းစွာ ပြန်လည်ရိုက်ကူးပါ။",
                details={"reasons": face.quality.reasons},
            )
        extracted.append((frame.frame_index, face))
    return extracted


def _check_active_pose_challenge(
    actions: list[str],
    faces: list[tuple[int, EngineAnalyzedFace]],
) -> bool:
    """Server-side check of pose variation across multi-frame captures when turn action issued."""
    if len(faces) < 2:
        return True
    if any(act in _CHALLENGE_TURN_ACTIONS for act in actions):
        yaws = [f.quality.yaw_deg for _, f in faces]
        if (max(yaws) - min(yaws)) < 6.0:
            return False
    return True


def create_challenge(
    db: Session,
    payload: FaceChallengeRequest,
    client_ip: str = "unknown",
) -> FaceChallengeResponse:
    """Single-use active liveness challenge ထုတ်ပေးခြင်း (60s TTL)။"""
    rate_key = f"face:challenge:{client_ip}"
    rate_limiter.check_or_raise(
        rate_key,
        max_attempts=settings.face_rate_limit_ip_max,
        window_seconds=settings.face_rate_limit_window_seconds,
    )
    rate_limiter.record_event(rate_key, settings.face_rate_limit_window_seconds)

    user = _resolve_user_by_hint(db, payload.user_hint)
    turn_action = secrets.choice(_CHALLENGE_TURN_ACTIONS)
    actions = ["blink", turn_action] if payload.purpose == "VERIFY" else ["neutral", turn_action]

    challenge = FaceChallenge(
        user_id=user.id if user is not None else None,
        purpose=payload.purpose,
        device_name=payload.device_name,
        actions=actions,
        expires_at=_utcnow() + timedelta(seconds=settings.face_challenge_ttl_seconds),
    )
    db.add(challenge)
    db.commit()
    db.refresh(challenge)
    return FaceChallengeResponse(
        challenge_id=challenge.id,
        purpose=challenge.purpose,
        actions=list(challenge.actions),
        expires_in_seconds=settings.face_challenge_ttl_seconds,
    )


def grant_consent(
    db: Session,
    current_user: AuthenticatedUser,
    payload: BiometricConsentRequest,
) -> BiometricConsentResponse:
    """အသုံးပြုသူ၏ Biometric မျက်နှာဒေတာ ခွင့်ပြုချက် မှတ်တမ်းတင်ခြင်း။"""
    consent = BiometricConsent(
        user_id=current_user.id,
        consent_version=payload.consent_version,
        granted_via=payload.granted_via,
    )
    db.add(consent)
    db.flush()
    record_audit_log(
        db=db,
        actor_id=current_user.id,
        action="BIOMETRIC_CONSENT_GRANTED",
        entity_type="BIOMETRIC_CONSENT",
        entity_id=consent.id,
        before_after={"consent_version": consent.consent_version, "granted_via": consent.granted_via},
    )
    db.commit()
    db.refresh(consent)
    return BiometricConsentResponse.model_validate(consent)


def get_enrollment_status(
    db: Session,
    current_user: AuthenticatedUser,
) -> FaceEnrollmentStatusResponse:
    """လက်ရှိ User ၏ Face Enrollment & Consent အခြေအနေ စစ်ဆေးခြင်း။"""
    active_consent = db.scalar(
        select(BiometricConsent)
        .where(
            BiometricConsent.user_id == current_user.id,
            BiometricConsent.revoked_at.is_(None),
        )
        .order_by(desc(BiometricConsent.granted_at))
    )
    enrollment = db.scalar(
        select(FaceEnrollment)
        .where(
            FaceEnrollment.user_id == current_user.id,
            FaceEnrollment.status == "ACTIVE",
        )
        .order_by(desc(FaceEnrollment.created_at))
    )
    if enrollment is None:
        return FaceEnrollmentStatusResponse(
            enrolled=False,
            has_consent=active_consent is not None,
        )
    return FaceEnrollmentStatusResponse(
        enrolled=True,
        has_consent=active_consent is not None,
        enrollment_id=enrollment.id,
        model_name=enrollment.model_name,
        model_version=enrollment.model_version,
        template_count=enrollment.template_count,
        created_at=enrollment.created_at,
    )


def enroll_face(
    db: Session,
    current_user: AuthenticatedUser,
    *,
    challenge_id: UUID,
    current_password: str,
    frames: list[tuple[str, bytes, str]],
    engine_client: FaceEngineClient,
    client_ip: str = "unknown",
    request_id: str | None = None,
) -> FaceEnrollmentResponse:
    """Step-up password + Consent + Liveness ဖြင့် 3..5 မျက်နှာ Template များ Encrypt သိမ်းဆည်းခြင်း။"""
    user = db.get(User, current_user.id)
    if user is None or not user.is_active:
        raise AppError(status_code=403, code="ACCOUNT_DISABLED", message="အကောင့်ကို ပိတ်သိမ်းထားပါသည်။")

    if not verify_password(current_password, user.password_hash):
        raise AppError(
            status_code=403,
            code="STEP_UP_REQUIRED",
            message="မျက်နှာမှတ်ပုံတင်ရန် လက်ရှိစကားဝှက်ကို မှန်ကန်စွာ ပြန်လည်ထည့်သွင်းပါ။",
        )

    active_consent = db.scalar(
        select(BiometricConsent).where(
            BiometricConsent.user_id == user.id,
            BiometricConsent.revoked_at.is_(None),
        )
    )
    if active_consent is None:
        raise AppError(
            status_code=403,
            code="CONSENT_REQUIRED",
            message="မျက်နှာမှတ်ပုံတင်ရန် Biometric ခွင့်ပြုချက် (Consent) ဦးစွာပေးရမည်။",
        )

    _validate_frame_uploads(
        frames,
        min_frames=settings.face_min_enroll_frames,
        max_frames=settings.face_max_enroll_frames,
    )
    _consume_challenge(
        db,
        challenge_id=challenge_id,
        expected_purpose="ENROLL",
        expected_user_id=user.id,
    )

    analysis = engine_client.analyze_frames(frames)
    faces = _extract_single_face_per_frame(analysis, strict_quality=True)

    # Check passive PAD on all enrollment frames
    min_pad = min(f.pad_score for _, f in faces)
    if min_pad < settings.face_pad_threshold:
        _record_attempt(
            db,
            mode="ENROLL",
            claimed_user_id=user.id,
            result="REJECT",
            failure_code="PAD_FAILED",
            pad_score=min_pad,
            model_version=analysis.model_version,
            client_ip=client_ip,
            request_id=request_id,
        )
        db.commit()
        raise AppError(
            status_code=400,
            code="FACE_QUALITY_LOW",
            message="Liveness စစ်ဆေးမှု မအောင်မြင်ပါ။ တိုက်ရိုက်ကင်မရာဖြင့် ပြန်လည်ရိုက်ကူးပါ။",
            details={"reasons": ["LIVENESS_CHECK_FAILED"]},
        )

    # Replace any previous active enrollments (hard-delete old encrypted templates)
    old_enrollments = db.scalars(
        select(FaceEnrollment).where(
            FaceEnrollment.user_id == user.id,
            FaceEnrollment.status == "ACTIVE",
        )
    ).all()
    now = _utcnow()
    for old in old_enrollments:
        old.status = "REVOKED"
        old.revoked_at = now
        for tpl in list(old.templates):
            db.delete(tpl)

    enrollment = FaceEnrollment(
        user_id=user.id,
        status="ACTIVE",
        model_name=analysis.model_name,
        model_version=analysis.model_version,
        template_count=len(faces),
        enrolled_by=current_user.id,
    )
    db.add(enrollment)
    db.flush()

    aad = _template_aad(user.id, enrollment.id)
    quality_items: list[FaceEnrollmentQualityItem] = []
    for frame_idx, face in faces:
        ciphertext, nonce, key_id = encrypt_embedding(face.embedding, aad=aad)
        db.add(
            FaceTemplate(
                enrollment_id=enrollment.id,
                user_id=user.id,
                embedding_ciphertext=ciphertext,
                nonce=nonce,
                key_id=key_id,
                dim=len(face.embedding),
                quality_score=face.quality.quality_score,
                det_score=face.det_score,
            )
        )
        quality_items.append(
            FaceEnrollmentQualityItem(
                frame_index=frame_idx,
                quality_score=face.quality.quality_score,
                det_score=face.det_score,
                pad_score=face.pad_score,
            )
        )

    _record_attempt(
        db,
        mode="ENROLL",
        claimed_user_id=user.id,
        matched_user_id=user.id,
        result="SUCCESS",
        pad_score=min_pad,
        model_version=analysis.model_version,
        client_ip=client_ip,
        request_id=request_id,
    )
    record_audit_log(
        db=db,
        actor_id=current_user.id,
        action="FACE_ENROLLED",
        entity_type="FACE_ENROLLMENT",
        entity_id=enrollment.id,
        before_after={
            "user_id": str(user.id),
            "model_name": enrollment.model_name,
            "model_version": enrollment.model_version,
            "template_count": enrollment.template_count,
        },
    )
    db.commit()
    db.refresh(enrollment)

    return FaceEnrollmentResponse(
        enrollment_id=enrollment.id,
        status=enrollment.status,
        model_name=enrollment.model_name,
        model_version=enrollment.model_version,
        template_count=enrollment.template_count,
        created_at=enrollment.created_at,
        quality=quality_items,
    )


def delete_enrollment(
    db: Session,
    *,
    actor_id: UUID,
    target_user_id: UUID,
    revoke_consent: bool = False,
) -> None:
    """Face Templates များကို Hard-delete ပြုလုပ်ပြီး Audit Log မှတ်တမ်းတင်ခြင်း။"""
    enrollments = db.scalars(
        select(FaceEnrollment).where(
            FaceEnrollment.user_id == target_user_id,
            FaceEnrollment.status == "ACTIVE",
        )
    ).all()
    now = _utcnow()
    deleted_templates = 0
    for enr in enrollments:
        enr.status = "REVOKED"
        enr.revoked_at = now
        for tpl in list(enr.templates):
            db.delete(tpl)
            deleted_templates += 1

    if revoke_consent:
        consents = db.scalars(
            select(BiometricConsent).where(
                BiometricConsent.user_id == target_user_id,
                BiometricConsent.revoked_at.is_(None),
            )
        ).all()
        for c in consents:
            c.revoked_at = now

    record_audit_log(
        db=db,
        actor_id=actor_id,
        action="FACE_ENROLLMENT_DELETED",
        entity_type="USER",
        entity_id=target_user_id,
        before_after={
            "revoked_enrollments": len(enrollments),
            "deleted_templates": deleted_templates,
            "consent_revoked": revoke_consent,
        },
    )
    db.commit()


def verify_face_login(
    db: Session,
    *,
    user_hint: str,
    challenge_id: UUID,
    frames: list[tuple[str, bytes, str]],
    engine_client: FaceEngineClient,
    password: str | None = None,
    device_name: str | None = None,
    client_ip: str = "unknown",
    request_id: str | None = None,
) -> TokenResponse:
    """1:1 Face Verification Login (Routine roles: face only; ADMIN: face + password)။"""
    ip_key = f"face:verify:ip:{client_ip}"
    user_key = f"face:verify:user:{user_hint.strip().lower()}"
    rate_limiter.check_or_raise(
        ip_key,
        max_attempts=settings.face_rate_limit_ip_max,
        window_seconds=settings.face_rate_limit_window_seconds,
    )
    rate_limiter.check_or_raise(
        user_key,
        max_attempts=settings.face_rate_limit_user_max,
        window_seconds=settings.face_rate_limit_window_seconds,
    )

    _validate_frame_uploads(frames, min_frames=1, max_frames=3)
    user = _resolve_user_by_hint(db, user_hint)

    if user is not None:
        _check_user_lockout(db, user.id)

    challenge = _consume_challenge(
        db,
        challenge_id=challenge_id,
        expected_purpose="VERIFY",
        expected_user_id=user.id if user is not None else None,
    )

    # Always run engine analysis first so capture errors return clear guidance,
    # while identity/liveness mismatches return a uniform 401.
    analysis = engine_client.analyze_frames(frames)
    faces = _extract_single_face_per_frame(analysis, strict_quality=False)

    def _reject_uniform(
        failure_code: str,
        best_score: float | None = None,
        pad_score: float | None = None,
    ) -> TokenResponse:
        rate_limiter.record_event(ip_key, settings.face_rate_limit_window_seconds)
        rate_limiter.record_event(user_key, settings.face_rate_limit_window_seconds)
        _record_attempt(
            db,
            mode="VERIFY",
            claimed_user_id=user.id if user is not None else None,
            result="REJECT",
            failure_code=failure_code,
            best_score=best_score,
            pad_score=pad_score,
            model_version=analysis.model_version,
            device_name=device_name,
            client_ip=client_ip,
            request_id=request_id,
        )
        record_audit_log(
            db=db,
            actor_id=user.id if user is not None else None,
            action="FACE_LOGIN_FAILED",
            entity_type="USER",
            entity_id=user.id if user is not None else None,
            before_after={"failure_code": failure_code, "device_name": device_name},
        )
        db.commit()
        raise AppError(
            status_code=401,
            code="FACE_VERIFICATION_FAILED",
            message="မျက်နှာစစ်ဆေးမှု မအောင်မြင်ပါ။ ပြန်လည်ကြိုးစားပါ သို့မဟုတ် Password ဖြင့် Login ဝင်ပါ။",
        )

    # Liveness checks (passive PAD + server-side pose delta)
    min_pad = min(f.pad_score for _, f in faces)
    if min_pad < settings.face_pad_threshold:
        return _reject_uniform("PAD_FAILED", pad_score=min_pad)
    if not _check_active_pose_challenge(list(challenge.actions), faces):
        return _reject_uniform("ACTIVE_CHALLENGE_FAILED", pad_score=min_pad)

    if user is None:
        return _reject_uniform("USER_NOT_FOUND", pad_score=min_pad)
    if not user.is_active:
        raise AppError(
            status_code=403,
            code="ACCOUNT_DISABLED",
            message="ဤအကောင့်ကို ပိတ်သိမ်းထားပါသည်။",
        )

    enrollment = db.scalar(
        select(FaceEnrollment)
        .where(
            FaceEnrollment.user_id == user.id,
            FaceEnrollment.status == "ACTIVE",
        )
        .order_by(desc(FaceEnrollment.created_at))
    )
    if enrollment is None or not enrollment.templates:
        return _reject_uniform("NOT_ENROLLED", pad_score=min_pad)

    if enrollment.model_version != analysis.model_version:
        return _reject_uniform("MODEL_VERSION_MISMATCH", pad_score=min_pad)

    # Decrypt user's enrolled templates in memory only
    aad = _template_aad(user.id, enrollment.id)
    try:
        enrolled_vectors = [
            decrypt_embedding(
                ciphertext=tpl.embedding_ciphertext,
                nonce=tpl.nonce,
                expected_dim=tpl.dim,
                aad=aad,
                key_id=tpl.key_id,
            )
            for tpl in enrollment.templates
        ]
    except ValueError:
        return _reject_uniform("TEMPLATE_DECRYPT_FAILED", pad_score=min_pad)

    # Use highest-quality probe frame for 1:1 matching
    best_probe_face = max((f for _, f in faces), key=lambda f: f.quality.quality_score)
    matched, best_score = verify_1_to_1(
        probe=best_probe_face.embedding,
        enrolled_templates=enrolled_vectors,
        threshold=settings.face_threshold_verify,
    )
    if not matched:
        return _reject_uniform("SCORE_BELOW_THRESHOLD", best_score=best_score, pad_score=min_pad)

    # Factor policy: ADMIN requires face + password
    user_roles = {link.role.code for link in user.role_links if link.role is not None}
    if settings.face_require_password_for_admin and ROLE_ADMIN in user_roles:
        if not password:
            _record_attempt(
                db,
                mode="VERIFY",
                claimed_user_id=user.id,
                matched_user_id=user.id,
                result="REJECT",
                failure_code="ADMIN_PASSWORD_REQUIRED",
                best_score=best_score,
                pad_score=min_pad,
                model_version=analysis.model_version,
                device_name=device_name,
                client_ip=client_ip,
                request_id=request_id,
            )
            db.commit()
            raise AppError(
                status_code=403,
                code="ADMIN_PASSWORD_REQUIRED",
                message="ADMIN အကောင့်အတွက် Face + Password နှစ်မျိုးလုံး လိုအပ်ပါသည်။",
            )
        if not verify_password(password, user.password_hash):
            return _reject_uniform(
                "ADMIN_PASSWORD_INVALID",
                best_score=best_score,
                pad_score=min_pad,
            )

    rate_limiter.reset_key(user_key)
    if device_name:
        existing_device = db.scalar(
            select(UserDevice).where(
                UserDevice.user_id == user.id,
                UserDevice.device_name == device_name,
            )
        )
        if existing_device is None:
            db.add(UserDevice(user_id=user.id, device_name=device_name))
        else:
            existing_device.last_seen_at = _utcnow()

    token_resp = issue_token_pair(db, user)
    _record_attempt(
        db,
        mode="VERIFY",
        claimed_user_id=user.id,
        matched_user_id=user.id,
        result="SUCCESS",
        best_score=best_score,
        pad_score=min_pad,
        model_version=analysis.model_version,
        device_name=device_name,
        client_ip=client_ip,
        request_id=request_id,
    )
    record_audit_log(
        db=db,
        actor_id=user.id,
        action="FACE_LOGIN_SUCCESS",
        entity_type="USER",
        entity_id=user.id,
        before_after={"device_name": device_name, "model_version": analysis.model_version},
    )
    db.commit()
    return token_resp


def list_face_attempts(
    db: Session,
    *,
    limit: int = 50,
    offset: int = 0,
    result_filter: str | None = None,
) -> list[FaceAuthAttemptResponse]:
    """Admin FAR/FRR monitoring အတွက် Face Auth Attempts စာရင်းရယူခြင်း။"""
    stmt = select(FaceAuthAttempt).order_by(desc(FaceAuthAttempt.created_at))
    if result_filter:
        stmt = stmt.where(FaceAuthAttempt.result == result_filter.upper())
    rows = db.scalars(stmt.offset(offset).limit(min(limit, 200))).all()
    return [FaceAuthAttemptResponse.model_validate(r) for r in rows]
