"""Authentication, Argon2id Verification, Rotating Refresh Tokens, Replay Protection နှင့် Profile Controller။"""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config.security import (
    ROLE_DOCTOR,
    ROLE_PATIENT,
    AppError,
    AuthenticatedUser,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    rate_limiter,
    verify_password,
)
from app.config.settings import settings
from app.controllers.admin_controller import (
    ensure_roles_seeded,
    record_audit_log,
    serialize_user,
)
from app.models.user_model import RefreshToken, Role, User, UserDevice, UserRoleLink
from app.schemas.auth_schema import (
    DoctorSummaryResponse,
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UpdateMeRequest,
    UserResponse,
)


def issue_token_pair(
    db: Session,
    user: User,
    token_family_id: UUID | None = None,
) -> TokenResponse:
    """User အတွက် Access Token + Rotating Refresh Token အတွဲ ထုတ်ပေးခြင်း။"""
    family_id = token_family_id or uuid4()
    roles = sorted({link.role.code for link in user.role_links if link.role is not None})
    permissions = sorted({perm.permission_code for perm in user.permissions})

    access_token = create_access_token(
        user_id=user.id,
        roles=roles,
        permissions=permissions,
    )
    refresh_token_str, jti, expires_at = create_refresh_token(
        user_id=user.id,
        token_family_id=family_id,
    )
    db.add(
        RefreshToken(
            user_id=user.id,
            jti=jti,
            token_family_id=family_id,
            expires_at=expires_at,
        )
    )
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token_str,
        expires_in_seconds=settings.access_token_expire_minutes * 60,
        offline_session_max_hours=settings.offline_session_max_hours,
        user=serialize_user(user),
    )


_issue_token_pair = issue_token_pair


def register_patient(db: Session, payload: RegisterRequest) -> TokenResponse:
    """Policy ခွင့်ပြုပါက Patient Self-Registration ပြုလုပ်ခြင်း (FR-AUTH-001)။"""
    if not settings.allow_patient_self_registration:
        raise AppError(
            status_code=403,
            code="SELF_REGISTRATION_DISABLED",
            message="Patient self-registration ကို ပိတ်ထားပါသည်။",
        )

    existing = db.scalar(select(User).where(User.email == payload.email))
    if existing is not None:
        raise AppError(
            status_code=409,
            code="EMAIL_ALREADY_EXISTS",
            message="ဤ Email ဖြင့် အကောင့်ရှိပြီးသား ဖြစ်ပါသည်။",
        )

    roles_map = ensure_roles_seeded(db)
    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name,
        phone=payload.phone,
        is_active=True,
    )
    db.add(user)
    db.flush()
    db.add(UserRoleLink(user_id=user.id, role_id=roles_map[ROLE_PATIENT].id))
    db.flush()
    db.refresh(user)

    token_resp = _issue_token_pair(db, user)
    record_audit_log(
        db=db,
        actor_id=user.id,
        action="USER_REGISTERED",
        entity_type="USER",
        entity_id=user.id,
        before_after={"email": user.email, "role": ROLE_PATIENT},
    )
    db.commit()
    return token_resp


def login_user(
    db: Session,
    payload: LoginRequest,
    client_ip: str = "unknown",
) -> TokenResponse:
    """Rate Limit + Argon2id Password စစ်ဆေး၍ Login ဝင်ရောက်ခြင်း (FR-AUTH-002, 007, 008)။"""
    rate_key = f"login:{client_ip}:{payload.email}"
    rate_limiter.check_or_raise(
        rate_key,
        max_attempts=settings.login_rate_limit_max_attempts,
        window_seconds=settings.login_rate_limit_window_seconds,
    )

    user = db.scalar(select(User).where(User.email == payload.email))
    if user is None or not verify_password(payload.password, user.password_hash):
        rate_limiter.record_event(rate_key, settings.login_rate_limit_window_seconds)
        record_audit_log(
            db=db,
            actor_id=user.id if user is not None else None,
            action="LOGIN_FAILED",
            entity_type="USER",
            entity_id=user.id if user is not None else None,
            before_after={"email": payload.email},
        )
        db.commit()
        raise AppError(
            status_code=401,
            code="INVALID_CREDENTIALS",
            message="Email သို့မဟုတ် စကားဝှက် မှားယွင်းနေပါသည်။",
        )

    if not user.is_active:
        record_audit_log(
            db=db,
            actor_id=user.id,
            action="LOGIN_BLOCKED_INACTIVE",
            entity_type="USER",
            entity_id=user.id,
            before_after={"email": user.email},
        )
        db.commit()
        raise AppError(
            status_code=403,
            code="ACCOUNT_DISABLED",
            message="ဤအကောင့်ကို ပိတ်သိမ်းထားပါသည်။",
        )

    rate_limiter.reset_key(rate_key)
    if payload.device_name:
        existing_device = db.scalar(
            select(UserDevice).where(
                UserDevice.user_id == user.id,
                UserDevice.device_name == payload.device_name,
            )
        )
        if existing_device is None:
            db.add(UserDevice(user_id=user.id, device_name=payload.device_name))
        else:
            existing_device.last_seen_at = datetime.now(UTC)

    token_resp = _issue_token_pair(db, user)
    record_audit_log(
        db=db,
        actor_id=user.id,
        action="LOGIN_SUCCESS",
        entity_type="USER",
        entity_id=user.id,
        before_after={"device_name": payload.device_name},
    )
    db.commit()
    return token_resp


def rotate_refresh_token(db: Session, payload: RefreshRequest) -> TokenResponse:
    """Refresh Token Rotation နှင့် Revoked Token Replay Detection (FR-AUTH-006, TC-023)။"""
    decoded = decode_token(payload.refresh_token, expected_type="refresh")
    try:
        jti = UUID(str(decoded["jti"]))
        family_id = UUID(str(decoded["token_family_id"]))
        user_id = UUID(str(decoded["sub"]))
    except (KeyError, ValueError) as exc:
        raise AppError(
            status_code=401,
            code="INVALID_REFRESH_TOKEN",
            message="Refresh token မမှန်ကန်ပါ။",
        ) from exc

    token_row = db.scalar(select(RefreshToken).where(RefreshToken.jti == jti))
    now = datetime.now(UTC)

    # Revoked refresh token ကို ထပ်သုံးပါက Token family တစ်ခုလုံးကို ချက်ချင်း Revoke လုပ်ခြင်း (TC-023)
    if token_row is None or token_row.revoked_at is not None or token_row.user_id != user_id:
        family_tokens = db.scalars(
            select(RefreshToken).where(
                RefreshToken.token_family_id == family_id,
                RefreshToken.revoked_at.is_(None),
            )
        ).all()
        for row in family_tokens:
            row.revoked_at = now
        record_audit_log(
            db=db,
            actor_id=user_id,
            action="REFRESH_TOKEN_REPLAY_DETECTED",
            entity_type="AUTH",
            entity_id=user_id,
            before_after={"token_family_id": str(family_id), "replayed_jti": str(jti)},
        )
        db.commit()
        raise AppError(
            status_code=401,
            code="REFRESH_TOKEN_REUSE_DETECTED",
            message="Revoked refresh token ပြန်လည်အသုံးပြုမှု တွေ့ရှိသဖြင့် Session အားလုံးကို ပိတ်သိမ်းလိုက်ပါသည်။",
        )

    expires_at = token_row.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if expires_at <= now:
        token_row.revoked_at = now
        db.commit()
        raise AppError(
            status_code=401,
            code="REFRESH_TOKEN_EXPIRED",
            message="Refresh token သက်တမ်းကုန်ဆုံးသွားပါပြီ။",
        )

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise AppError(
            status_code=403,
            code="ACCOUNT_DISABLED",
            message="အကောင့်ကို ပိတ်သိမ်းထားပါသည်။",
        )

    token_row.revoked_at = now
    token_resp = _issue_token_pair(db, user, token_family_id=family_id)
    db.commit()
    return token_resp


def logout_user(
    db: Session,
    current_user: AuthenticatedUser,
    payload: LogoutRequest,
) -> dict[str, str]:
    """Logout တွင် Refresh Token Family ကို Revoke လုပ်ခြင်း (FR-AUTH-006)။"""
    now = datetime.now(UTC)
    family_id: UUID | None = None
    if payload.refresh_token:
        try:
            decoded = decode_token(payload.refresh_token, expected_type="refresh")
            if str(decoded.get("sub")) == str(current_user.id):
                family_id = UUID(str(decoded["token_family_id"]))
        except (AppError, KeyError, ValueError):
            family_id = None

    if family_id is not None:
        tokens = db.scalars(
            select(RefreshToken).where(
                RefreshToken.user_id == current_user.id,
                RefreshToken.token_family_id == family_id,
                RefreshToken.revoked_at.is_(None),
            )
        ).all()
    else:
        tokens = db.scalars(
            select(RefreshToken).where(
                RefreshToken.user_id == current_user.id,
                RefreshToken.revoked_at.is_(None),
            )
        ).all()

    for row in tokens:
        row.revoked_at = now

    record_audit_log(
        db=db,
        actor_id=current_user.id,
        action="LOGOUT",
        entity_type="USER",
        entity_id=current_user.id,
        before_after={"revoked_count": len(tokens)},
    )
    db.commit()
    return {"status": "logged_out"}


def get_me(db: Session, current_user: AuthenticatedUser) -> UserResponse:
    """လက်ရှိ Authenticated User Profile ရယူခြင်း။"""
    user = db.get(User, current_user.id)
    if user is None:
        raise AppError(status_code=404, code="USER_NOT_FOUND", message="User မတွေ့ရှိပါ။")
    return serialize_user(user)


def update_me(
    db: Session,
    current_user: AuthenticatedUser,
    payload: UpdateMeRequest,
) -> UserResponse:
    """မိမိကိုယ်ပိုင် Profile Fields များ ပြင်ဆင်ခြင်း (FR-AUTH-005)။"""
    user = db.get(User, current_user.id)
    if user is None:
        raise AppError(status_code=404, code="USER_NOT_FOUND", message="User မတွေ့ရှိပါ။")

    before = {"full_name": user.full_name, "phone": user.phone}
    if payload.full_name is not None:
        user.full_name = payload.full_name
    if payload.phone is not None:
        user.phone = payload.phone
    after = {"full_name": user.full_name, "phone": user.phone}

    record_audit_log(
        db=db,
        actor_id=current_user.id,
        action="USER_PROFILE_UPDATED",
        entity_type="USER",
        entity_id=user.id,
        before_after={"before": before, "after": after},
    )
    db.commit()
    db.refresh(user)
    return serialize_user(user)


def list_doctors(db: Session) -> list[DoctorSummaryResponse]:
    """Active ဖြစ်သော ဆရာဝန်စာရင်း ရယူခြင်း။"""
    stmt = (
        select(User)
        .join(UserRoleLink, UserRoleLink.user_id == User.id)
        .join(Role, Role.id == UserRoleLink.role_id)
        .where(Role.code == ROLE_DOCTOR, User.is_active.is_(True))
        .order_by(User.full_name)
    )
    doctors = db.scalars(stmt).all()
    return [
        DoctorSummaryResponse(id=d.id, full_name=d.full_name, email=d.email)
        for d in doctors
    ]
