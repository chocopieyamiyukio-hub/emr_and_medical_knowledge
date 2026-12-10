"""Argon2id Password Hashing, JWT Rotation, RBAC/PBAC Guards, Rate Limiter နှင့် PHI Log Scrubbing။"""

from __future__ import annotations

import logging
import re
import threading
import time
from collections import defaultdict, deque
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Annotated, Any
from uuid import UUID, uuid4

import jwt
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError
from pwdlib.hashers.argon2 import Argon2Hasher
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.config.settings import settings

# Argon2id Password Hasher (FR-AUTH-002, NFR-SEC-001)
password_hasher = PasswordHash((Argon2Hasher(),))

bearer_scheme = HTTPBearer(auto_error=False)

# System Roles & Content Governance Permissions
ROLE_ADMIN = "ADMIN"
ROLE_DOCTOR = "DOCTOR"
ROLE_NURSE = "NURSE"
ROLE_RECEPTIONIST = "RECEPTIONIST"
ROLE_PATIENT = "PATIENT"
# Phase 2 (SC-EMR-SRS-004-MY) Roles
ROLE_PHARMACIST = "PHARMACIST"
ROLE_LAB_TECH = "LAB_TECH"
ROLE_CASHIER = "CASHIER"

ALL_ROLES = {
    ROLE_ADMIN,
    ROLE_DOCTOR,
    ROLE_NURSE,
    ROLE_RECEPTIONIST,
    ROLE_PATIENT,
    ROLE_PHARMACIST,
    ROLE_LAB_TECH,
    ROLE_CASHIER,
}

PERM_CONTENT_AUTHOR = "CONTENT_AUTHOR"
PERM_CONTENT_REVIEW = "CONTENT_REVIEW"
PERM_CONTENT_PUBLISH = "CONTENT_PUBLISH"
# Phase 2 (SC-EMR-SRS-004-MY) Permissions
PERM_LAB_VERIFY = "LAB_VERIFY"
PERM_DISCOUNT_APPROVE = "DISCOUNT_APPROVE"
PERM_INVOICE_VOID = "INVOICE_VOID"
PERM_STOCK_ADJUST_APPROVE = "STOCK_ADJUST_APPROVE"

ALL_PERMISSIONS = {
    PERM_CONTENT_AUTHOR,
    PERM_CONTENT_REVIEW,
    PERM_CONTENT_PUBLISH,
    PERM_LAB_VERIFY,
    PERM_DISCOUNT_APPROVE,
    PERM_INVOICE_VOID,
    PERM_STOCK_ADJUST_APPROVE,
}


class AppError(Exception):
    """SRS Section 5.3 စံနှုန်းမီ JSON Error Envelope ပြန်ပေးရန် Custom Exception။"""

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        details: Any = None,
    ) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message
        self.details = details
        super().__init__(message)


def hash_password(plain_password: str) -> str:
    """စကားဝှက်ကို Argon2id ဖြင့် Hash ပြုလုပ်ခြင်း။"""
    return password_hasher.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """စကားဝှက်နှင့် Argon2id Hash ကိုက်ညီမှု ရှိ/မရှိ စစ်ဆေးခြင်း။"""
    try:
        return password_hasher.verify(plain_password, hashed_password)
    except (UnknownHashError, ValueError, TypeError):
        return False


def create_access_token(
    user_id: UUID,
    roles: list[str],
    permissions: list[str],
    expires_delta: timedelta | None = None,
) -> str:
    """သက်တမ်းတို JWT Access Token (15-30 mins) ထုတ်ပေးခြင်း (FR-AUTH-003)။"""
    now = datetime.now(UTC)
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=settings.access_token_expire_minutes)
    )
    payload: dict[str, Any] = {
        "sub": str(user_id),
        "roles": roles,
        "permissions": permissions,
        "token_type": "access",
        "jti": str(uuid4()),
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(
    user_id: UUID,
    token_family_id: UUID,
    jti: UUID | None = None,
    expires_delta: timedelta | None = None,
) -> tuple[str, UUID, datetime]:
    """Rotating Refresh Token (7 days) ထုတ်ပေးခြင်း (FR-AUTH-003, FR-AUTH-006)။"""
    now = datetime.now(UTC)
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(days=settings.refresh_token_expire_days)
    )
    token_jti = jti or uuid4()
    payload: dict[str, Any] = {
        "sub": str(user_id),
        "token_family_id": str(token_family_id),
        "token_type": "refresh",
        "jti": str(token_jti),
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    token_str = jwt.encode(
        payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm
    )
    return token_str, token_jti, expire


def decode_token(token: str, expected_type: str = "access") -> dict[str, Any]:
    """JWT Token ကို စစ်ဆေးဖတ်ရှုပြီး မမှန်ကန်ပါက 401 Unauthorized ပြန်ပေးခြင်း။"""
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.PyJWTError as exc:
        raise AppError(
            status_code=401,
            code="INVALID_TOKEN",
            message="Token မမှန်ကန်ပါ သို့မဟုတ် သက်တမ်းကုန်ဆုံးသွားပါပြီ။",
        ) from exc

    if payload.get("token_type") != expected_type:
        raise AppError(
            status_code=401,
            code="INVALID_TOKEN_TYPE",
            message="Token အမျိုးအစား မှားယွင်းနေပါသည်။",
        )
    return dict(payload)


class SlidingWindowRateLimiter:
    """Login နှင့် AI endpoint များအတွက် Sliding Window Rate Limiter (FR-AUTH-008, NFR-SEC-009)။"""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._events: dict[str, deque[float]] = defaultdict(deque)

    def check_or_raise(self, key: str, max_attempts: int, window_seconds: int) -> None:
        """သတ်မှတ်ကန့်သတ်ချက် ကျော်လွန်ပါက 429 Too Many Requests ပြန်ပေးခြင်း။"""
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            dq = self._events[key]
            while dq and dq[0] < cutoff:
                dq.popleft()
            if len(dq) >= max_attempts:
                raise AppError(
                    status_code=429,
                    code="RATE_LIMIT_EXCEEDED",
                    message="တောင်းဆိုမှုအကြိမ်ရေ များပြားလွန်းသဖြင့် ခေတ္တစောင့်ဆိုင်းပြီးမှ ပြန်လည်ကြိုးစားပါ။",
                )

    def record_event(self, key: str, window_seconds: int) -> None:
        """မအောင်မြင်သော Login သို့မဟုတ် Request ကို မှတ်တမ်းတင်ခြင်း။"""
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            dq = self._events[key]
            while dq and dq[0] < cutoff:
                dq.popleft()
            dq.append(now)

    def reset_key(self, key: str) -> None:
        """အောင်မြင်စွာ Login ဝင်ပြီးနောက် Counter ပြန်လည်ရှင်းလင်းခြင်း။"""
        with self._lock:
            self._events.pop(key, None)

    def clear_all(self) -> None:
        """Test suite အတွက် Rate limiter state အားလုံး ရှင်းလင်းခြင်း။"""
        with self._lock:
            self._events.clear()


rate_limiter = SlidingWindowRateLimiter()


# Diagnostic logs များမှ Passwords, Tokens နှင့် PHI များ Scrub လုပ်ခြင်း (NFR-SEC-008)
_SENSITIVE_PATTERNS = [
    (re.compile(r"(Bearer\s+)[A-Za-z0-9\-._~+/]+=*", re.IGNORECASE), r"\1[REDACTED]"),
    (
        re.compile(
            r'(["\']?(?:password|password_hash|refresh_token|access_token|secret|token|embedding|face_template_key|face_engine_key)["\']?\s*[:=]\s*["\']?)[^"\'\s,}]+(["\']?)',
            re.IGNORECASE,
        ),
        r"\1[REDACTED]\2",
    ),
    (re.compile(r"\b\d{9,15}\b"), "[PHONE_REDACTED]"),
]


def scrub_sensitive_data(text: str) -> str:
    """Log message အတွင်းရှိ Tokens, Passwords နှင့် Sensitive PHI များကို ဖုံးကွယ်ခြင်း။"""
    cleaned = text
    for pattern, repl in _SENSITIVE_PATTERNS:
        cleaned = pattern.sub(repl, cleaned)
    return cleaned


class SensitiveDataLoggingFilter(logging.Filter):
    """Logging handler များတွင် PHI နှင့် Credentials မပေါက်ကြားစေရန် စစ်ထုတ်သည့် Filter။"""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = scrub_sensitive_data(record.msg)
        if record.args:
            if isinstance(record.args, dict):
                record.args = {
                    k: scrub_sensitive_data(v) if isinstance(v, str) else v
                    for k, v in record.args.items()
                }
            elif isinstance(record.args, tuple):
                record.args = tuple(
                    scrub_sensitive_data(a) if isinstance(a, str) else a
                    for a in record.args
                )
        return True


@dataclass
class AuthenticatedUser:
    """Request context အတွင်း အသုံးပြုမည့် Authenticated User Principal။"""

    id: UUID
    email: str
    full_name: str
    is_active: bool
    roles: set[str] = field(default_factory=set)
    permissions: set[str] = field(default_factory=set)

    def has_role(self, *roles: str) -> bool:
        return bool(self.roles.intersection(roles))

    def has_permission(self, *perms: str) -> bool:
        return bool(self.permissions.intersection(perms))


def _record_security_deny_audit(
    db: Session,
    actor_id: UUID | None,
    action: str,
    path: str,
    reason: str,
) -> None:
    """ခွင့်ပြုချက်မရှိသော ဝင်ရောက်မှုကို immutable audit_logs တွင် မှတ်တမ်းတင်ခြင်း (TC-005, TC-020)။"""
    from app.models.sync_audit_model import AuditLog

    audit_entry = AuditLog(
        actor_id=actor_id,
        action=action,
        entity_type="SECURITY",
        entity_id=actor_id,
        before_after={"path": path, "reason": reason},
    )
    db.add(audit_entry)
    db.commit()


def get_current_user(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> AuthenticatedUser:
    """Bearer JWT Token မှ User, Roles နှင့် PBAC Permissions များကို Server-side စစ်ဆေးရယူခြင်း။"""
    if credentials is None or not credentials.credentials:
        raise AppError(
            status_code=401,
            code="UNAUTHORIZED",
            message="Authentication token လိုအပ်ပါသည်။",
        )

    payload = decode_token(credentials.credentials, expected_type="access")
    try:
        user_id = UUID(str(payload["sub"]))
    except (KeyError, ValueError) as exc:
        raise AppError(
            status_code=401,
            code="INVALID_TOKEN_SUBJECT",
            message="Token တွင် User ID မမှန်ကန်ပါ။",
        ) from exc

    from app.models.user_model import User

    user = db.get(User, user_id)
    if user is None:
        raise AppError(
            status_code=401,
            code="USER_NOT_FOUND",
            message="အကောင့်မတွေ့ရှိပါ။",
        )
    if not user.is_active:
        raise AppError(
            status_code=403,
            code="ACCOUNT_DISABLED",
            message="ဤအကောင့်ကို ပိတ်သိမ်းထားပါသည်။",
        )

    roles = {link.role.code for link in user.role_links if link.role is not None}
    permissions = {perm.permission_code for perm in user.permissions}
    principal = AuthenticatedUser(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        roles=roles,
        permissions=permissions,
    )
    request.state.current_user_id = str(user.id)
    return principal


def require_roles(*allowed_roles: str) -> Any:
    """သတ်မှတ် Base Roles များသာ Endpoint ဝင်ခွင့်ပြုသည့် RBAC Dependency။"""

    def _guard(
        request: Request,
        current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
        db: Annotated[Session, Depends(get_db)],
    ) -> AuthenticatedUser:
        if not current_user.has_role(*allowed_roles):
            _record_security_deny_audit(
                db=db,
                actor_id=current_user.id,
                action="ACCESS_DENIED_RBAC",
                path=request.url.path,
                reason=f"Required roles {allowed_roles}, got {sorted(current_user.roles)}",
            )
            raise AppError(
                status_code=403,
                code="FORBIDDEN",
                message="ဤလုပ်ဆောင်ချက်အတွက် ခွင့်ပြုချက် (Role) မရှိပါ။",
            )
        return current_user

    return _guard


def require_permissions(*required_permissions: str) -> Any:
    """Content Governance PBAC Permissions စစ်ဆေးသည့် Dependency။"""

    def _guard(
        request: Request,
        current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
        db: Annotated[Session, Depends(get_db)],
    ) -> AuthenticatedUser:
        if not current_user.has_permission(*required_permissions):
            _record_security_deny_audit(
                db=db,
                actor_id=current_user.id,
                action="ACCESS_DENIED_PBAC",
                path=request.url.path,
                reason=f"Required permissions {required_permissions}, got {sorted(current_user.permissions)}",
            )
            raise AppError(
                status_code=403,
                code="FORBIDDEN_PERMISSION",
                message="ဤ Content Governance လုပ်ဆောင်ချက်အတွက် Permission မရှိပါ။",
            )
        return current_user

    return _guard


DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[AuthenticatedUser, Depends(get_current_user)]
