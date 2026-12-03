"""Offline-First Sync Push (`idempotency_key`) နှင့် Monotonic `change_seq` Pull Endpoints (`/api/v1/sync`)။"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.config.security import CurrentUser, DbSession
from app.controllers import sync_controller
from app.schemas.sync_schema import (
    SyncPullResponse,
    SyncPushRequest,
    SyncPushResponse,
    SyncStatusResponse,
)

router = APIRouter(prefix="/api/v1/sync", tags=["Synchronization"])


@router.post("/push", response_model=SyncPushResponse)
def sync_push(
    payload: SyncPushRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> SyncPushResponse:
    """Idempotent Batch Outbox Push Endpoint (TC-010, TC-011)။"""
    return sync_controller.push_sync_batch(db, current_user, payload)


@router.get("/pull", response_model=SyncPullResponse)
def sync_pull(
    current_user: CurrentUser,
    db: DbSession,
    cursor: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    device_id: Annotated[UUID | None, Query()] = None,
) -> SyncPullResponse:
    """Monotonic `change_seq` Cursor Incremental Pull (TC-021)။"""
    return sync_controller.pull_sync_changes(
        db, current_user, cursor=cursor, limit=limit, device_id=device_id
    )


@router.get("/status", response_model=SyncStatusResponse)
def sync_status(
    current_user: CurrentUser,
    db: DbSession,
    device_id: Annotated[UUID | None, Query()] = None,
) -> SyncStatusResponse:
    """Device Sync Cursors နှင့် Status ကြည့်ရှုခြင်း။"""
    return sync_controller.get_sync_status(db, current_user, device_id=device_id)
