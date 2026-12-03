"""Offline-First Outbox Sync Push (`idempotency_key`) နှင့် Monotonic `change_seq` Pull Schemas။"""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import Field

from app.schemas import ResponseSchema, StrictInputSchema


class SyncPushItem(StrictInputSchema):
    """Parent-before-Child အစဉ်အတိုင်း ပို့ဆောင်မည့် Outbox Record တစ်ခုချင်းစီ (FR-SYNC-003..009)။"""

    entity_type: str = Field(
        ...,
        pattern=r"^(PATIENT|APPOINTMENT|CLINICAL_ENCOUNTER|VITAL_SIGN|CLINICAL_NOTE|PRESCRIPTION)$",
    )
    entity_id: UUID
    operation: str = Field(..., pattern=r"^(UPSERT|DELETE)$")
    base_version: int = Field(default=0, ge=0)
    payload: dict[str, Any]


class SyncPushRequest(StrictInputSchema):
    """Idempotent Batch Sync Push Request (FR-SYNC-005, TC-010)။"""

    device_id: UUID | None = None
    idempotency_key: UUID
    items: list[SyncPushItem] = Field(..., min_length=1, max_length=100)


class SyncPushResultItem(ResponseSchema):
    entity_type: str
    entity_id: UUID
    status: str  # SYNCED, CONFLICT, REJECTED, FAILED_PERMANENT
    server_version: int | None = None
    conflict_server_snapshot: dict[str, Any] | None = None
    error_code: str | None = None
    error_message: str | None = None


class SyncPushResponse(ResponseSchema):
    idempotency_key: UUID
    status: str  # SYNCED, ALREADY_SYNCED, PARTIAL_CONFLICT
    results: list[SyncPushResultItem]


class SyncPullItem(ResponseSchema):
    change_seq: int
    entity_type: str
    entity_id: UUID
    operation: str
    version: int
    is_deleted: bool
    payload_snapshot: dict[str, Any] | None
    changed_at: datetime


class SyncPullResponse(ResponseSchema):
    """Monotonic `change_seq` Cursor Incremental Pull Response (FR-SYNC-010, TC-021)။"""

    cursor: int
    next_cursor: int
    has_more: bool
    changes: list[SyncPullItem]


class SyncStatusResponse(ResponseSchema):
    latest_change_seq: int
    latest_knowledge_seq: int
    device_last_change_seq: int
    pending_server_changes: int
