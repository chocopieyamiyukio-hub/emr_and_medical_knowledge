"""Offline Sync Logs (`idempotency_key`), Monotonic `change_seq` နှင့် Immutable `audit_logs` Models။"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Integer, String, event
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import GUID, Base, BigIntPKType, JSONBType


def utcnow() -> datetime:
    """UTC timezone-aware လက်ရှိအချိန် ပြန်ပေးခြင်း။"""
    return datetime.now(UTC)


class SyncLog(Base):
    """Idempotent Push Sync Request မှတ်တမ်းဇယား (FR-SYNC-005, NFR-REL-002)။"""

    __tablename__ = "sync_logs"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    device_id: Mapped[UUID | None] = mapped_column(GUID(), nullable=True)
    idempotency_key: Mapped[UUID] = mapped_column(GUID(), unique=True, nullable=False)
    request_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    response_snapshot: Mapped[dict[str, Any] | None] = mapped_column(
        JSONBType, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )


class SyncChangeLog(Base):
    """Delta Pull Sync အတွက် Monotonic `change_seq` Cursor ဇယား (FR-SYNC-010, FR-SYNC-011)။"""

    __tablename__ = "sync_change_log"

    change_seq: Mapped[int] = mapped_column(
        BigIntPKType, primary_key=True, autoincrement=True
    )
    entity_type: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    entity_id: Mapped[UUID] = mapped_column(GUID(), index=True, nullable=False)
    operation: Mapped[str] = mapped_column(String(24), nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    payload_snapshot: Mapped[dict[str, Any] | None] = mapped_column(
        JSONBType, nullable=True
    )
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )


class DeviceSyncCursor(Base):
    """Device တစ်ခုချင်းစီ၏ နောက်ဆုံး Sync လုပ်ထားသော Cursor ဇယား။"""

    __tablename__ = "device_sync_cursors"

    device_id: Mapped[UUID] = mapped_column(GUID(), primary_key=True)
    user_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    last_change_seq: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    last_knowledge_seq: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )


class AuditLog(Base):
    """ပြင်ဆင်/ဖျက်ဆီး၍မရသော Immutable Append-Only Audit Trail ဇယား (FR-ADMIN-005, NFR-SEC-007)။"""

    __tablename__ = "audit_logs"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    actor_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True
    )
    action: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    entity_type: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    entity_id: Mapped[UUID | None] = mapped_column(GUID(), index=True, nullable=True)
    before_after: Mapped[dict[str, Any] | None] = mapped_column(
        JSONBType, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, index=True, nullable=False
    )


@event.listens_for(AuditLog, "before_update")
def _prevent_audit_log_update(_mapper: Any, _connection: Any, _target: Any) -> None:
    """AuditLog ကို Update လုပ်ခြင်းအား ORM အဆင့်တွင် ပိတ်ပင်ခြင်း (TC-020)။"""
    raise ValueError("audit_logs သည် Immutable ဖြစ်၍ ပြင်ဆင်ခွင့်မရှိပါ။")


@event.listens_for(AuditLog, "before_delete")
def _prevent_audit_log_delete(_mapper: Any, _connection: Any, _target: Any) -> None:
    """AuditLog ကို Delete လုပ်ခြင်းအား ORM အဆင့်တွင် ပိတ်ပင်ခြင်း (TC-020)။"""
    raise ValueError("audit_logs သည် Immutable ဖြစ်၍ ဖျက်ခွင့်မရှိပါ။")
