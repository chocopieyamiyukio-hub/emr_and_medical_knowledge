"""ရက်ချိန်း (Appointments)၊ Clinic Queue နှင့် Tele-Health Session Models (FR-APT, FR-TELE)။"""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import GUID, Base


def utcnow() -> datetime:
    """UTC timezone-aware လက်ရှိအချိန် ပြန်ပေးခြင်း။"""
    return datetime.now(UTC)


class Appointment(Base):
    """ဆေးခန်းရက်ချိန်းနှင့် Waiting Queue မှတ်တမ်းဇယား (FR-APT-001..008)။"""

    __tablename__ = "appointments"
    __table_args__ = (
        CheckConstraint("duration_minutes > 0", name="ck_appointments_duration_positive"),
        Index("ix_appointments_doctor_schedule", "doctor_id", "scheduled_at"),
    )

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    patient_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("patients.id", ondelete="CASCADE"), index=True, nullable=False
    )
    doctor_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    scheduled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), index=True, nullable=False
    )
    duration_minutes: Mapped[int] = mapped_column(Integer, default=15, nullable=False)
    visit_type: Mapped[str] = mapped_column(String(20), default="CLINIC", nullable=False)
    reason_for_visit: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(32), default="BOOKED", index=True, nullable=False
    )
    queue_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    telehealth_session: Mapped[TelehealthSession | None] = relationship(
        back_populates="appointment", uselist=False, cascade="all, delete-orphan"
    )


class TelehealthSession(Base):
    """Tele-Health Video Consultation Session နှင့် Access Protection ဇယား (FR-TELE-001..008)။"""

    __tablename__ = "telehealth_sessions"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    appointment_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("appointments.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    provider_name: Mapped[str] = mapped_column(String(64), default="Jitsi", nullable=False)
    meeting_url: Mapped[str] = mapped_column(String(512), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="SCHEDULED", nullable=False)
    connectivity_notice: Mapped[str] = mapped_column(
        Text,
        default="တည်ငြိမ်သော အင်တာနက်ချိတ်ဆက်မှု လိုအပ်ပါသည်။ / Stable internet connection required.",
        nullable=False,
    )
    emergency_guidance: Mapped[str] = mapped_column(
        Text,
        default="အရေးပေါ်အခြေအနေဖြစ်ပါက Tele-Health ကို မသုံးဘဲ နီးစပ်ရာ ဆေးရုံ/ဆေးခန်းသို့ ချက်ချင်းသွားရောက်ပါ။",
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    appointment: Mapped[Appointment] = relationship(back_populates="telehealth_session")
