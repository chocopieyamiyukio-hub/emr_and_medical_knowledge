"""လူနာမှတ်တမ်း၊ အရေးပေါ်ဆက်သွယ်သူ၊ ဓာတ်မတည့်မှု (Allergies) နှင့် နာတာရှည်ရောဂါ Models။"""

from __future__ import annotations

from datetime import UTC, date, datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import GUID, Base


def utcnow() -> datetime:
    """UTC timezone-aware လက်ရှိအချိန် ပြန်ပေးခြင်း။"""
    return datetime.now(UTC)


class Patient(Base):
    """လူနာ Demographics နှင့် Optimistic Locking / Tombstone ပါဝင်သော ဇယား (FR-PAT-001..009)။"""

    __tablename__ = "patients"
    __table_args__ = (
        Index("ix_patients_duplicate_phone_dob", "normalized_phone", "dob"),
        Index("ix_patients_duplicate_name_dob", "full_name", "dob"),
    )

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    user_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="SET NULL"), unique=True, nullable=True
    )
    clinic_patient_no: Mapped[str] = mapped_column(
        String(40), unique=True, index=True, nullable=False
    )
    full_name: Mapped[str] = mapped_column(String(200), index=True, nullable=False)
    dob: Mapped[date] = mapped_column(Date, nullable=False)
    gender: Mapped[str] = mapped_column(String(32), nullable=False)
    phone: Mapped[str] = mapped_column(String(40), index=True, nullable=False)
    normalized_phone: Mapped[str] = mapped_column(String(40), index=True, nullable=False)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    blood_type: Mapped[str | None] = mapped_column(String(10), nullable=True)
    merged_into_patient_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("patients.id", ondelete="SET NULL"), nullable=True
    )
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

    contacts: Mapped[list[PatientContact]] = relationship(
        back_populates="patient", cascade="all, delete-orphan"
    )
    allergies: Mapped[list[PatientAllergy]] = relationship(
        back_populates="patient", cascade="all, delete-orphan"
    )
    conditions: Mapped[list[PatientCondition]] = relationship(
        back_populates="patient", cascade="all, delete-orphan"
    )


class PatientContact(Base):
    """လူနာ၏ အရေးပေါ်ဆက်သွယ်ရမည့်သူ မှတ်တမ်းဇယား (FR-PAT-004)။"""

    __tablename__ = "patient_contacts"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    patient_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("patients.id", ondelete="CASCADE"), index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    relationship_label: Mapped[str] = mapped_column("relationship", String(80), nullable=False)
    phone: Mapped[str] = mapped_column(String(40), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    patient: Mapped[Patient] = relationship(back_populates="contacts")


class PatientAllergy(Base):
    """လူနာ၏ ဓာတ်မတည့်မှု (Allergies) မှတ်တမ်းဇယား (FR-PAT-005, FR-EMR-008, FR-EMR-009)။"""

    __tablename__ = "patient_allergies"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    patient_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("patients.id", ondelete="CASCADE"), index=True, nullable=False
    )
    allergen_name: Mapped[str] = mapped_column(String(160), nullable=False)
    normalized_allergen: Mapped[str] = mapped_column(String(160), index=True, nullable=False)
    severity: Mapped[str] = mapped_column(String(40), default="MODERATE", nullable=False)
    reaction_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    patient: Mapped[Patient] = relationship(back_populates="allergies")


class PatientCondition(Base):
    """လူနာ၏ နာတာရှည်ရောဂါနှင့် ကျန်းမာရေးရာဇဝင် ဇယား (FR-PAT-005)။"""

    __tablename__ = "patient_conditions"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    patient_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("patients.id", ondelete="CASCADE"), index=True, nullable=False
    )
    condition_name: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="ACTIVE", nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    patient: Mapped[Patient] = relationship(back_populates="conditions")
