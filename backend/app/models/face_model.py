"""Biometric Consent, Face Enrollments, AES-256-GCM Face Templates, Challenges နှင့် Auth Attempts Models။"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    LargeBinary,
    SmallInteger,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import GUID, Base, JSONBType


def utcnow() -> datetime:
    """UTC timezone-aware လက်ရှိအချိန် ပြန်ပေးခြင်း။"""
    return datetime.now(UTC)


class BiometricConsent(Base):
    """အသုံးပြုသူ၏ Biometric မျက်နှာမှတ်ပုံတင်ခွင့်ပြုချက် မှတ်တမ်းဇယား။"""

    __tablename__ = "biometric_consents"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    consent_version: Mapped[str] = mapped_column(String(32), nullable=False)
    granted_via: Mapped[str] = mapped_column(String(40), default="mobile_app", nullable=False)
    granted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class FaceEnrollment(Base):
    """အသုံးပြုသူတစ်ဦးချင်းစီ၏ မျက်နှာ Enrollment Metadata ဇယား (No raw images stored)။"""

    __tablename__ = "face_enrollments"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    status: Mapped[str] = mapped_column(String(24), default="ACTIVE", index=True, nullable=False)
    model_name: Mapped[str] = mapped_column(String(80), nullable=False)
    model_version: Mapped[str] = mapped_column(String(80), nullable=False)
    template_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    enrolled_by: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    templates: Mapped[list[FaceTemplate]] = relationship(
        back_populates="enrollment", cascade="all, delete-orphan"
    )


class FaceTemplate(Base):
    """AES-256-GCM ဖြင့် Encrypt လုပ်ထားသော 512-d မျက်နှာ Embedding Template ဇယား။"""

    __tablename__ = "face_templates"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    enrollment_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("face_enrollments.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    embedding_ciphertext: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    nonce: Mapped[bytes] = mapped_column(LargeBinary(12), nullable=False)
    key_id: Mapped[str] = mapped_column(String(64), nullable=False)
    dim: Mapped[int] = mapped_column(SmallInteger, default=512, nullable=False)
    quality_score: Mapped[float] = mapped_column(Float, nullable=False)
    det_score: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    enrollment: Mapped[FaceEnrollment] = relationship(back_populates="templates")


class FaceChallenge(Base):
    """Single-use Active Liveness Challenge (60s TTL) ဇယား။"""

    __tablename__ = "face_challenges"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    user_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=True
    )
    purpose: Mapped[str] = mapped_column(String(24), nullable=False)  # VERIFY | ENROLL
    device_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    actions: Mapped[list[str]] = mapped_column(JSONBType, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )


class FaceAuthAttempt(Base):
    """Face Enroll / Verify ကြိုးစားမှု မှတ်တမ်းဇယား (FAR/FRR monitoring & lockout; no images/vectors)။"""

    __tablename__ = "face_auth_attempts"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    mode: Mapped[str] = mapped_column(String(24), index=True, nullable=False)  # VERIFY | ENROLL
    claimed_user_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True
    )
    matched_user_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True
    )
    result: Mapped[str] = mapped_column(String(24), index=True, nullable=False)  # SUCCESS | REJECT | ERROR
    failure_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    best_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    pad_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    model_version: Mapped[str | None] = mapped_column(String(80), nullable=True)
    device_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    ip_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    request_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    meta: Mapped[dict[str, Any] | None] = mapped_column(JSONBType, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, index=True, nullable=False
    )
