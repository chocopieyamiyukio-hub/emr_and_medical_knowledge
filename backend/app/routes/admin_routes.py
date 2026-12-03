"""Admin Users, Settings, Immutable Audit Logs, Reports နှင့် Content Governance Endpoints (`/api/v1/admin`)။"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.config.security import (
    ROLE_ADMIN,
    AuthenticatedUser,
    CurrentUser,
    DbSession,
    require_roles,
)
from app.controllers import admin_controller, knowledge_controller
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
from app.schemas.knowledge_schema import (
    ArticleDetailResponse,
    ArticleVersionResponse,
    KnowledgeArticleCreateRequest,
    KnowledgeArticleUpdateRequest,
    KnowledgePublishRequest,
    KnowledgeReviewRequest,
    KnowledgeSourceCreateRequest,
    KnowledgeWithdrawRequest,
    SourceResponse,
)

router = APIRouter(prefix="/api/v1/admin", tags=["Administration & Governance"])
AdminUser = Annotated[AuthenticatedUser, Depends(require_roles(ROLE_ADMIN))]


@router.get("/users", response_model=list[UserResponse])
def list_users(
    _admin: AdminUser,
    db: DbSession,
) -> list[UserResponse]:
    return admin_controller.list_users(db)


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: AdminUserCreateRequest,
    admin: AdminUser,
    db: DbSession,
) -> UserResponse:
    return admin_controller.create_user_by_admin(db, admin, payload)


@router.patch("/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: UUID,
    payload: AdminUserUpdateRequest,
    admin: AdminUser,
    db: DbSession,
) -> UserResponse:
    return admin_controller.update_user_by_admin(db, admin, user_id, payload)


@router.get("/settings", response_model=list[ClinicSettingResponse])
def get_settings(
    _admin: AdminUser,
    db: DbSession,
) -> list[ClinicSettingResponse]:
    return admin_controller.list_clinic_settings(db)


@router.patch("/settings/{setting_key}", response_model=ClinicSettingResponse)
def update_setting(
    setting_key: str,
    payload: ClinicSettingUpdateRequest,
    admin: AdminUser,
    db: DbSession,
) -> ClinicSettingResponse:
    return admin_controller.upsert_clinic_setting(db, admin, setting_key, payload)


@router.get("/audit-logs", response_model=list[AuditLogResponse])
def get_audit_logs(
    _admin: AdminUser,
    db: DbSession,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    entity_type: Annotated[str | None, Query()] = None,
) -> list[AuditLogResponse]:
    """Read-only Immutable Audit Logs စစ်ဆေးခြင်း (TC-020)။"""
    return admin_controller.list_audit_logs(db, limit=limit, entity_type=entity_type)


@router.get("/reports/operations", response_model=OperationsReportResponse)
def get_operations_report(
    _admin: AdminUser,
    db: DbSession,
) -> OperationsReportResponse:
    """No-PII Clinic Operations & Pharmacy Valuation Report (FR-ADMIN-002, 003, 007)။"""
    return admin_controller.get_operations_report(db)


@router.get("/reports/knowledge", response_model=KnowledgeGovernanceReportResponse)
def get_knowledge_report(
    _admin: AdminUser,
    db: DbSession,
) -> KnowledgeGovernanceReportResponse:
    """Knowledge Governance & Overdue Review Report (FR-ADMIN-006)။"""
    return admin_controller.get_knowledge_governance_report(db)


@router.get("/knowledge/sources", response_model=list[SourceResponse])
def list_sources(
    _current_user: CurrentUser,
    db: DbSession,
) -> list[SourceResponse]:
    return knowledge_controller.list_sources(db)


@router.post("/knowledge/sources", response_model=SourceResponse, status_code=status.HTTP_201_CREATED)
def create_source(
    payload: KnowledgeSourceCreateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> SourceResponse:
    return knowledge_controller.create_source(db, current_user, payload)


@router.post("/knowledge/articles", response_model=ArticleDetailResponse, status_code=status.HTTP_201_CREATED)
def create_article(
    payload: KnowledgeArticleCreateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> ArticleDetailResponse:
    return knowledge_controller.create_article_draft(db, current_user, payload)


@router.patch("/knowledge/articles/{article_id}", response_model=ArticleDetailResponse)
def update_article(
    article_id: UUID,
    payload: KnowledgeArticleUpdateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> ArticleDetailResponse:
    return knowledge_controller.update_article_or_add_language(db, current_user, article_id, payload)


@router.post("/knowledge/articles/{article_id}/submit-review", response_model=ArticleVersionResponse)
def submit_review(
    article_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
    version_id: Annotated[UUID | None, Query()] = None,
) -> ArticleVersionResponse:
    return knowledge_controller.submit_version_for_review(db, current_user, article_id, version_id)


@router.post("/knowledge/articles/{article_id}/approve", response_model=ArticleVersionResponse)
def approve_or_reject(
    article_id: UUID,
    payload: KnowledgeReviewRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> ArticleVersionResponse:
    return knowledge_controller.review_article_version(db, current_user, article_id, payload)


@router.post("/knowledge/articles/{article_id}/publish", response_model=ArticleDetailResponse)
def publish_article(
    article_id: UUID,
    payload: KnowledgePublishRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> ArticleDetailResponse:
    return knowledge_controller.publish_article_version(db, current_user, article_id, payload)


@router.post("/knowledge/articles/{article_id}/withdraw")
def withdraw_article(
    article_id: UUID,
    payload: KnowledgeWithdrawRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> dict[str, object]:
    return knowledge_controller.withdraw_article(db, current_user, article_id, payload)


@router.post("/knowledge/expire-overdue")
def expire_overdue(
    _admin: AdminUser,
    db: DbSession,
) -> dict[str, int]:
    """သက်တမ်းလွန်ဆောင်းပါးများကို EXPIRED Flag ပြုလုပ်ခြင်း (FR-KH-017)။"""
    expired_count = knowledge_controller.expire_overdue_articles(db)
    return {"expired_count": expired_count}


@router.post("/knowledge/seed-mvp")
def seed_mvp_knowledge(
    _admin: AdminUser,
    db: DbSession,
) -> dict[str, int]:
    """Thesis MVP အတွက် Bilingual Verified Articles (EN/MY) နှင့် Offline Packs ထည့်သွင်းခြင်း (Section 11.1)။"""
    return knowledge_controller.seed_thesis_mvp_knowledge(db)
