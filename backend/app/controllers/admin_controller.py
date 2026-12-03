"""Admin Users, Roles, Permissions, Clinic Settings, Audit Logs နှင့် Operational Reports Controller။"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config.security import (
    ALL_PERMISSIONS,
    ALL_ROLES,
    AppError,
    AuthenticatedUser,
    hash_password,
)
from app.models.ai_model import AISafetyEvent
from app.models.appointment_model import Appointment
from app.models.encounter_model import ClinicalEncounter
from app.models.knowledge_model import (
    KnowledgeArticle,
    KnowledgeFeedback,
    KnowledgeVersion,
)
from app.models.pharmacy_model import Medicine, MedicineBatch
from app.models.sync_audit_model import AuditLog, SyncChangeLog
from app.models.user_model import (
    ClinicSetting,
    Role,
    User,
    UserPermission,
    UserRoleLink,
)
from app.schemas.admin_schema import (
    AdminUserCreateRequest,
    AdminUserUpdateRequest,
    AuditLogResponse,
    ClinicSettingResponse,
    ClinicSettingUpdateRequest,
    KnowledgeGovernanceReportResponse,
    OperationsReportResponse,
)
from app.schemas.auth_schema import UserResponse


def record_audit_log(
    db: Session,
    actor_id: UUID | None,
    action: str,
    entity_type: str,
    entity_id: UUID | None = None,
    before_after: dict[str, Any] | None = None,
) -> AuditLog:
    """Immutable audit_logs ဇယားသို့ ဖြစ်စဉ်အသစ် ထည့်သွင်းခြင်း (NFR-SEC-007)။"""
    entry = AuditLog(
        actor_id=actor_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        before_after=before_after,
    )
    db.add(entry)
    return entry


def record_sync_change(
    db: Session,
    entity_type: str,
    entity_id: UUID,
    operation: str,
    version: int,
    is_deleted: bool = False,
    payload_snapshot: dict[str, Any] | None = None,
) -> SyncChangeLog:
    """Monotonic change_seq Delta Pull Sync ဇယားသို့ ပြောင်းလဲမှု မှတ်တမ်းတင်ခြင်း (FR-SYNC-010)။"""
    entry = SyncChangeLog(
        entity_type=entity_type,
        entity_id=entity_id,
        operation=operation,
        version=version,
        is_deleted=is_deleted,
        payload_snapshot=payload_snapshot,
    )
    db.add(entry)
    return entry


def serialize_user(user: User) -> UserResponse:
    """User ORM ကို UserResponse Schema အဖြစ် ပြောင်းလဲခြင်း။"""
    roles = sorted({link.role.code for link in user.role_links if link.role is not None})
    permissions = sorted({perm.permission_code for perm in user.permissions})
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        phone=user.phone,
        is_active=user.is_active,
        roles=roles,
        permissions=permissions,
        created_at=user.created_at,
    )


def ensure_roles_seeded(db: Session) -> dict[str, Role]:
    """Base Roles ၅ ခု Database ထဲတွင် ရှိ/မရှိ စစ်ဆေး၍ လိုအပ်ပါက ဖန်တီးခြင်း။"""
    existing = {r.code: r for r in db.scalars(select(Role)).all()}
    for code in sorted(ALL_ROLES):
        if code not in existing:
            role = Role(code=code, description=f"{code} base role")
            db.add(role)
            db.flush()
            existing[code] = role
    return existing


def list_users(db: Session) -> list[UserResponse]:
    """User စာရင်းအားလုံးကို Admin မှ ကြည့်ရှုခြင်း (FR-ADMIN-001)။"""
    users = db.scalars(select(User).order_by(User.created_at.desc())).all()
    return [serialize_user(u) for u in users]


def create_user_by_admin(
    db: Session,
    actor: AuthenticatedUser,
    payload: AdminUserCreateRequest,
) -> UserResponse:
    """Admin မှ Staff သို့မဟုတ် Patient အကောင့် ဖန်တီးပေးခြင်း (FR-AUTH-001, FR-ADMIN-001)။"""
    existing = db.scalar(select(User).where(User.email == payload.email))
    if existing is not None:
        raise AppError(
            status_code=409,
            code="EMAIL_ALREADY_EXISTS",
            message="ဤ Email ဖြင့် အကောင့်ရှိပြီးသား ဖြစ်ပါသည်။",
        )

    invalid_roles = set(payload.roles) - ALL_ROLES
    if invalid_roles:
        raise AppError(
            status_code=422,
            code="INVALID_ROLE",
            message=f"မမှန်ကန်သော Role များ: {sorted(invalid_roles)}",
        )
    invalid_perms = set(payload.permissions) - ALL_PERMISSIONS
    if invalid_perms:
        raise AppError(
            status_code=422,
            code="INVALID_PERMISSION",
            message=f"မမှန်ကန်သော Permissions များ: {sorted(invalid_perms)}",
        )

    roles_map = ensure_roles_seeded(db)
    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name,
        phone=payload.phone,
        is_active=payload.is_active,
    )
    db.add(user)
    db.flush()

    for code in sorted(set(payload.roles)):
        db.add(UserRoleLink(user_id=user.id, role_id=roles_map[code].id))
    for perm in sorted(set(payload.permissions)):
        db.add(UserPermission(user_id=user.id, permission_code=perm))

    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="USER_CREATED",
        entity_type="USER",
        entity_id=user.id,
        before_after={
            "after": {
                "email": user.email,
                "roles": sorted(set(payload.roles)),
                "permissions": sorted(set(payload.permissions)),
                "is_active": user.is_active,
            }
        },
    )
    db.commit()
    db.refresh(user)
    return serialize_user(user)


def update_user_by_admin(
    db: Session,
    actor: AuthenticatedUser,
    user_id: UUID,
    payload: AdminUserUpdateRequest,
) -> UserResponse:
    """Admin မှ User Role, PBAC Permissions နှင့် Active Status ပြင်ဆင်ခြင်း (FR-AUTH-007, FR-ADMIN-001)။"""
    user = db.get(User, user_id)
    if user is None:
        raise AppError(status_code=404, code="USER_NOT_FOUND", message="User မတွေ့ရှိပါ။")

    before_state = {
        "full_name": user.full_name,
        "phone": user.phone,
        "is_active": user.is_active,
        "roles": sorted({link.role.code for link in user.role_links if link.role}),
        "permissions": sorted({p.permission_code for p in user.permissions}),
    }

    if payload.full_name is not None:
        user.full_name = payload.full_name
    if payload.phone is not None:
        user.phone = payload.phone
    if payload.is_active is not None:
        user.is_active = payload.is_active

    if payload.roles is not None:
        invalid_roles = set(payload.roles) - ALL_ROLES
        if invalid_roles:
            raise AppError(
                status_code=422,
                code="INVALID_ROLE",
                message=f"မမှန်ကန်သော Role များ: {sorted(invalid_roles)}",
            )
        roles_map = ensure_roles_seeded(db)
        user.role_links.clear()
        db.flush()
        for code in sorted(set(payload.roles)):
            user.role_links.append(UserRoleLink(user_id=user.id, role_id=roles_map[code].id))

    if payload.permissions is not None:
        invalid_perms = set(payload.permissions) - ALL_PERMISSIONS
        if invalid_perms:
            raise AppError(
                status_code=422,
                code="INVALID_PERMISSION",
                message=f"မမှန်ကန်သော Permissions များ: {sorted(invalid_perms)}",
            )
        user.permissions.clear()
        db.flush()
        for perm in sorted(set(payload.permissions)):
            user.permissions.append(UserPermission(user_id=user.id, permission_code=perm))

    db.flush()
    after_state = {
        "full_name": user.full_name,
        "phone": user.phone,
        "is_active": user.is_active,
        "roles": sorted({link.role.code for link in user.role_links if link.role}),
        "permissions": sorted({p.permission_code for p in user.permissions}),
    }
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="USER_ROLE_PERMISSION_UPDATED",
        entity_type="USER",
        entity_id=user.id,
        before_after={"before": before_state, "after": after_state},
    )
    db.commit()
    db.refresh(user)
    return serialize_user(user)


def list_clinic_settings(db: Session) -> list[ClinicSettingResponse]:
    """ဆေးခန်း Settings များ ကြည့်ရှုခြင်း (FR-ADMIN-004)။"""
    rows = db.scalars(select(ClinicSetting).order_by(ClinicSetting.setting_key)).all()
    return [ClinicSettingResponse.model_validate(r) for r in rows]


def upsert_clinic_setting(
    db: Session,
    actor: AuthenticatedUser,
    setting_key: str,
    payload: ClinicSettingUpdateRequest,
) -> ClinicSettingResponse:
    """ဆေးခန်း Settings များ ပြင်ဆင်သိမ်းဆည်းခြင်း (FR-ADMIN-004)။"""
    row = db.scalar(select(ClinicSetting).where(ClinicSetting.setting_key == setting_key))
    before_val = row.setting_value if row is not None else None
    if row is None:
        row = ClinicSetting(
            setting_key=setting_key,
            setting_value=payload.setting_value,
            updated_by=actor.id,
        )
        db.add(row)
    else:
        row.setting_value = payload.setting_value
        row.updated_by = actor.id
    db.flush()
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="CLINIC_SETTING_UPDATED",
        entity_type="CLINIC_SETTING",
        entity_id=row.id,
        before_after={"key": setting_key, "before": before_val, "after": row.setting_value},
    )
    db.commit()
    db.refresh(row)
    return ClinicSettingResponse.model_validate(row)


def list_audit_logs(
    db: Session,
    limit: int = 100,
    entity_type: str | None = None,
) -> list[AuditLogResponse]:
    """Read-only Immutable Audit Logs များ စစ်ဆေးခြင်း (FR-ADMIN-005)။"""
    stmt = select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)
    if entity_type:
        stmt = stmt.where(AuditLog.entity_type == entity_type)
    rows = db.scalars(stmt).all()
    return [AuditLogResponse.model_validate(r) for r in rows]


def get_operations_report(db: Session) -> OperationsReportResponse:
    """Patient PII လုံးဝမပါဝင်သော Operational နှင့် Pharmacy Valuation Report (FR-ADMIN-002, 003, 007)။"""
    appts = db.scalars(select(Appointment).where(Appointment.is_deleted.is_(False))).all()
    by_status: dict[str, int] = {}
    for appt in appts:
        by_status[appt.status] = by_status.get(appt.status, 0) + 1

    total_encounters = (
        db.scalar(
            select(func.count(ClinicalEncounter.id)).where(
                ClinicalEncounter.is_deleted.is_(False)
            )
        )
        or 0
    )

    medicines = db.scalars(select(Medicine).where(Medicine.is_deleted.is_(False))).all()
    low_stock_count = sum(1 for m in medicines if m.stock_qty <= m.reorder_level)
    valuation = sum(
        (m.unit_price * Decimal(m.stock_qty) for m in medicines),
        Decimal("0.00"),
    ).quantize(Decimal("0.01"))

    today = date.today()
    soon_cutoff = today + timedelta(days=30)
    batches = db.scalars(select(MedicineBatch).where(MedicineBatch.batch_qty > 0)).all()
    expired_count = sum(1 for b in batches if b.expiry_date < today)
    expiring_soon_count = sum(
        1 for b in batches if today <= b.expiry_date <= soon_cutoff
    )

    safety_events_count = db.scalar(select(func.count(AISafetyEvent.id))) or 0

    return OperationsReportResponse(
        total_appointments=len(appts),
        appointments_by_status=by_status,
        total_encounters=int(total_encounters),
        total_medicines=len(medicines),
        low_stock_medicine_count=low_stock_count,
        expiring_soon_batch_count=expiring_soon_count,
        expired_batch_count=expired_count,
        total_inventory_valuation=valuation,
        ai_safety_event_count=int(safety_events_count),
    )


def get_knowledge_governance_report(db: Session) -> KnowledgeGovernanceReportResponse:
    """Knowledge Hub Governance နှင့် Overdue Review Summary Report (FR-ADMIN-006, FR-KH-017)။"""
    total_articles = db.scalar(select(func.count(KnowledgeArticle.id))) or 0
    versions = db.scalars(select(KnowledgeVersion)).all()
    versions_by_status: dict[str, int] = {}
    overdue_ids: list[UUID] = []
    today = datetime.now(UTC).date()

    for v in versions:
        versions_by_status[v.status] = versions_by_status.get(v.status, 0) + 1
        if (
            v.status == "PUBLISHED"
            and v.next_review_due is not None
            and v.next_review_due < today
        ):
            overdue_ids.append(v.id)

    open_feedback = (
        db.scalar(
            select(func.count(KnowledgeFeedback.id)).where(
                KnowledgeFeedback.status == "OPEN"
            )
        )
        or 0
    )

    return KnowledgeGovernanceReportResponse(
        total_articles=int(total_articles),
        versions_by_status=versions_by_status,
        overdue_review_count=len(overdue_ids),
        overdue_version_ids=overdue_ids,
        open_feedback_count=int(open_feedback),
    )
