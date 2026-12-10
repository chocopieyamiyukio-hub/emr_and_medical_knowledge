"""အသုံးပြုသူ၊ Role များ (RBAC)၊ Governance Permissions (PBAC)၊ Refresh Tokens နှင့် Clinic Settings Models။"""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import GUID, Base


def utcnow() -> datetime:
    """UTC timezone-aware လက်ရှိအချိန် ပြန်ပေးခြင်း။"""
    return datetime.now(UTC)


class User(Base):
    """စနစ်အသုံးပြုသူများ (Admin, Doctor, Nurse, Receptionist, Patient) ဇယား။"""

    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(512), nullable=False)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(40), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    role_links: Mapped[list[UserRoleLink]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    permissions: Mapped[list[UserPermission]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    refresh_tokens: Mapped[list[RefreshToken]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    devices: Mapped[list[UserDevice]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class Role(Base):
    """Base Role များ (`ADMIN`, `DOCTOR`, `NURSE`, `RECEPTIONIST`, `PATIENT`) ဇယား။"""

    __tablename__ = "roles"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)

    user_links: Mapped[list[UserRoleLink]] = relationship(
        back_populates="role", cascade="all, delete-orphan"
    )


class UserRoleLink(Base):
    """Users နှင့် Roles ချိတ်ဆက်သည့် Many-to-Many ဇယား။"""

    __tablename__ = "user_roles"

    user_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    role_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True
    )

    user: Mapped[User] = relationship(back_populates="role_links")
    role: Mapped[Role] = relationship(back_populates="user_links")


class UserPermission(Base):
    """Content Governance PBAC Permissions (`CONTENT_AUTHOR`, `CONTENT_REVIEW`, `CONTENT_PUBLISH`) ဇယား။"""

    __tablename__ = "user_permissions"

    user_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    permission_code: Mapped[str] = mapped_column(String(64), primary_key=True)
    granted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    user: Mapped[User] = relationship(back_populates="permissions")


class RefreshToken(Base):
    """Rotating နှင့် Replay-Detection ပါဝင်သော Refresh Token မှတ်တမ်းဇယား (FR-AUTH-003, FR-AUTH-006)။"""

    __tablename__ = "refresh_tokens"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    jti: Mapped[UUID] = mapped_column(GUID(), unique=True, nullable=False)
    token_family_id: Mapped[UUID] = mapped_column(GUID(), index=True, nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    user: Mapped[User] = relationship(back_populates="refresh_tokens")


class UserDevice(Base):
    """Offline Device များနှင့် Sync Cursor ခြေရာခံဇယား။"""

    __tablename__ = "user_devices"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    device_name: Mapped[str] = mapped_column(String(120), nullable=False)
    is_kiosk: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    last_change_seq: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    last_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    user: Mapped[User] = relationship(back_populates="devices")


class ClinicSetting(Base):
    """ဆေးခန်းဆိုင်ရာ စနစ်သတ်မှတ်ချက်များ (Default appointment duration, 72h TTL, Emergency numbers) ဇယား (FR-ADMIN-004)။"""

    __tablename__ = "clinic_settings"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    setting_key: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    setting_value: Mapped[str] = mapped_column(Text, nullable=False)
    updated_by: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )
