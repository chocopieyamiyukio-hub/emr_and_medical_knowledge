"""Clinical Encounters, Vital Signs (Derived BMI), SOAP Notes, Diagnoses, Plans နှင့် Amendments Models။"""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import GUID, Base, JSONBType


def utcnow() -> datetime:
    """UTC timezone-aware လက်ရှိအချိန် ပြန်ပေးခြင်း။"""
    return datetime.now(UTC)


class ClinicalEncounter(Base):
    """လူနာနှင့် ဆရာဝန် တွေ့ဆုံစစ်ဆေးမှု (EMR Encounter) ဇယား (FR-EMR-001..014)။"""

    __tablename__ = "clinical_encounters"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    patient_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("patients.id", ondelete="CASCADE"), index=True, nullable=False
    )
    doctor_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    appointment_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("appointments.id", ondelete="SET NULL"), nullable=True
    )
    encounter_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, index=True, nullable=False
    )
    chief_complaint: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="DRAFT", nullable=False)
    finalized_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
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

    vitals: Mapped[list[VitalSign]] = relationship(
        back_populates="encounter", cascade="all, delete-orphan"
    )
    notes: Mapped[list[ClinicalNote]] = relationship(
        back_populates="encounter", cascade="all, delete-orphan"
    )
    diagnoses: Mapped[list[Diagnosis]] = relationship(
        back_populates="encounter", cascade="all, delete-orphan"
    )
    treatment_plans: Mapped[list[TreatmentPlan]] = relationship(
        back_populates="encounter", cascade="all, delete-orphan"
    )
    follow_ups: Mapped[list[FollowUpRecord]] = relationship(
        back_populates="encounter", cascade="all, delete-orphan"
    )
    amendments: Mapped[list[ClinicalAmendment]] = relationship(
        back_populates="encounter", cascade="all, delete-orphan"
    )


class VitalSign(Base):
    """Vital Signs နှင့် Clinical Plausibility Bounds DB CHECK Constraints ဇယား (Section 4.4.1)။"""

    __tablename__ = "vital_signs"
    __table_args__ = (
        CheckConstraint(
            "bp_systolic IS NULL OR (bp_systolic >= 40 AND bp_systolic <= 300)",
            name="ck_vital_bp_systolic",
        ),
        CheckConstraint(
            "bp_diastolic IS NULL OR (bp_diastolic >= 20 AND bp_diastolic <= 200)",
            name="ck_vital_bp_diastolic",
        ),
        CheckConstraint(
            "bp_systolic IS NULL OR bp_diastolic IS NULL OR bp_systolic > bp_diastolic",
            name="ck_vital_bp_invariant",
        ),
        CheckConstraint(
            "heart_rate IS NULL OR (heart_rate >= 25 AND heart_rate <= 250)",
            name="ck_vital_heart_rate",
        ),
        CheckConstraint(
            "temperature_c IS NULL OR (temperature_c >= 30.0 AND temperature_c <= 45.0)",
            name="ck_vital_temp_c",
        ),
        CheckConstraint(
            "respiratory_rate IS NULL OR (respiratory_rate >= 5 AND respiratory_rate <= 60)",
            name="ck_vital_resp_rate",
        ),
        CheckConstraint(
            "spo2_pct IS NULL OR (spo2_pct >= 40 AND spo2_pct <= 100)",
            name="ck_vital_spo2",
        ),
        CheckConstraint(
            "weight_kg IS NULL OR (weight_kg >= 0.5 AND weight_kg <= 350.0)",
            name="ck_vital_weight_kg",
        ),
        CheckConstraint(
            "height_cm IS NULL OR (height_cm >= 30.0 AND height_cm <= 250.0)",
            name="ck_vital_height_cm",
        ),
    )

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    encounter_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("clinical_encounters.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    recorded_by: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    bp_systolic: Mapped[int | None] = mapped_column(Integer, nullable=True)
    bp_diastolic: Mapped[int | None] = mapped_column(Integer, nullable=True)
    heart_rate: Mapped[int | None] = mapped_column(Integer, nullable=True)
    temperature_c: Mapped[Decimal | None] = mapped_column(Numeric(4, 1), nullable=True)
    respiratory_rate: Mapped[int | None] = mapped_column(Integer, nullable=True)
    spo2_pct: Mapped[int | None] = mapped_column(Integer, nullable=True)
    weight_kg: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    height_cm: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    derived_bmi: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    is_bmi_derived: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    unit_metadata: Mapped[dict[str, str]] = mapped_column(
        JSONBType,
        default=lambda: {
            "bp": "mmHg",
            "heart_rate": "bpm",
            "temperature": "°C",
            "respiratory_rate": "breaths/min",
            "spo2": "%",
            "weight": "kg",
            "height": "cm",
            "bmi": "kg/m²",
        },
        nullable=False,
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    measured_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    encounter: Mapped[ClinicalEncounter] = relationship(back_populates="vitals")


class ClinicalNote(Base):
    """Doctor Clinical Notes နှင့် Nurse Triage Notes ဇယား (FR-EMR-004)။"""

    __tablename__ = "clinical_notes"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    encounter_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("clinical_encounters.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    author_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    note_type: Mapped[str] = mapped_column(String(40), default="CLINICAL_SOAP", nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    encounter: Mapped[ClinicalEncounter] = relationship(back_populates="notes")


class Diagnosis(Base):
    """ဆရာဝန်တစ်ဦးတည်းသာ ရေးသားနိုင်သော Clinical Assessment & Diagnosis ဇယား (FR-EMR-005)။"""

    __tablename__ = "diagnoses"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    encounter_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("clinical_encounters.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    author_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    icd10_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    assessment: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    encounter: Mapped[ClinicalEncounter] = relationship(back_populates="diagnoses")


class TreatmentPlan(Base):
    """ဆရာဝန်တစ်ဦးတည်းသာ အတည်ပြုနိုင်သော Treatment / Management Plan ဇယား (FR-EMR-006)။"""

    __tablename__ = "treatment_plans"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    encounter_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("clinical_encounters.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    author_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    plan_text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    encounter: Mapped[ClinicalEncounter] = relationship(back_populates="treatment_plans")


class FollowUpRecord(Base):
    """နောက်ဆက်တွဲ ရက်ချိန်းနှင့် Follow-up ညွှန်ကြားချက် ဇယား (FR-EMR-010)။"""

    __tablename__ = "follow_up_records"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    encounter_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("clinical_encounters.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    author_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    instructions: Mapped[str] = mapped_column(Text, nullable=False)
    follow_up_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    encounter: Mapped[ClinicalEncounter] = relationship(back_populates="follow_ups")


class ClinicalAmendment(Base):
    """Finalized EMR များကို Silent Overwrite မလုပ်ဘဲ Versioned Diff ထိန်းသိမ်းသည့် Amendment ဇယား (FR-EMR-012)။"""

    __tablename__ = "clinical_amendments"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    encounter_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("clinical_encounters.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    amended_by: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    diff_payload: Mapped[dict[str, Any]] = mapped_column(JSONBType, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    base_version: Mapped[int] = mapped_column(Integer, nullable=False)
    new_version: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    encounter: Mapped[ClinicalEncounter] = relationship(back_populates="amendments")
