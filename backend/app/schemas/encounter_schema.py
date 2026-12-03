"""Clinical Encounters, Vital Signs (Plausibility Bounds + Derived BMI), SOAP Notes, Diagnoses နှင့် Amendments Schemas။"""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import Field, field_validator, model_validator

from app.schemas import ResponseSchema, StrictInputSchema, normalize_nfc


class VitalSignInput(StrictInputSchema):
    """Section 4.4.1 Vital Signs Clinical Plausibility Bounds နှင့် Derived BMI Input။"""

    bp_systolic: int | None = Field(default=None, ge=40, le=300)
    bp_diastolic: int | None = Field(default=None, ge=20, le=200)
    heart_rate: int | None = Field(default=None, ge=25, le=250)
    temperature_c: Decimal | None = Field(default=None, ge=Decimal("30.0"), le=Decimal("45.0"))
    respiratory_rate: int | None = Field(default=None, ge=5, le=60)
    spo2_pct: int | None = Field(default=None, ge=40, le=100)
    weight_kg: Decimal | None = Field(default=None, ge=Decimal("0.5"), le=Decimal("350.0"))
    height_cm: Decimal | None = Field(default=None, ge=Decimal("30.0"), le=Decimal("250.0"))
    notes: str | None = Field(default=None, max_length=1000)
    measured_at: datetime | None = None

    @model_validator(mode="after")
    def _validate_clinical_invariants(self) -> VitalSignInput:
        if (
            self.bp_systolic is not None
            and self.bp_diastolic is not None
            and self.bp_systolic <= self.bp_diastolic
        ):
            raise ValueError("bp_systolic သည် bp_diastolic ထက် ကြီးရမည် (Section 4.4.1)။")
        if (
            self.bp_systolic is None
            and self.bp_diastolic is None
            and self.heart_rate is None
            and self.temperature_c is None
            and self.respiratory_rate is None
            and self.spo2_pct is None
            and self.weight_kg is None
            and self.height_cm is None
        ):
            raise ValueError("အနည်းဆုံး Vital sign တစ်ခု ထည့်သွင်းရမည်။")
        return self

    def compute_derived_bmi(self) -> Decimal | None:
        """Weight (kg) နှင့် Height (cm) မှ Derived BMI (kg/m²) တွက်ချက်ခြင်း (Section 4.4.1)။"""
        if self.weight_kg is None or self.height_cm is None or self.height_cm <= 0:
            return None
        height_m = self.height_cm / Decimal(100)
        bmi = self.weight_kg / (height_m * height_m)
        return bmi.quantize(Decimal("0.01"))


class EncounterCreateRequest(StrictInputSchema):
    """Clinical Encounter အသစ်ဖန်တီးခြင်း (Doctor သို့မဟုတ် Pre-consult Nurse) Request။"""

    id: UUID | None = None
    patient_id: UUID
    doctor_id: UUID
    appointment_id: UUID | None = None
    chief_complaint: str = Field(..., min_length=2, max_length=2000)
    encounter_at: datetime | None = None

    @field_validator("chief_complaint")
    @classmethod
    def _norm(cls, v: str) -> str:
        return normalize_nfc(v)


class ClinicalNoteInput(StrictInputSchema):
    """Clinical / Nursing Triage Note Input (FR-EMR-004)။"""

    note_type: str = Field(
        default="CLINICAL_SOAP",
        pattern=r"^(CLINICAL_SOAP|NURSING_TRIAGE|TELEHEALTH_CONSULT)$",
    )
    content: str = Field(..., min_length=1, max_length=5000)

    @field_validator("content")
    @classmethod
    def _norm(cls, v: str) -> str:
        return normalize_nfc(v)


class DiagnosisInput(StrictInputSchema):
    """Doctor-Only Diagnosis, Assessment, Treatment Plan နှင့် Follow-up Input (FR-EMR-005, 006, 010)။"""

    icd10_code: str | None = Field(default=None, max_length=20)
    description: str = Field(..., min_length=2, max_length=2000)
    assessment: str | None = Field(default=None, max_length=3000)
    treatment_plan: str | None = Field(default=None, max_length=3000)
    follow_up_instructions: str | None = Field(default=None, max_length=2000)
    follow_up_date: date | None = None
    finalize: bool = False

    @field_validator("description")
    @classmethod
    def _norm(cls, v: str) -> str:
        return normalize_nfc(v)


class AmendmentCreateRequest(StrictInputSchema):
    """Finalized Encounter ကို Silent Overwrite မလုပ်ဘဲ Amendment ထည့်သွင်းခြင်း Request (FR-EMR-012)။"""

    base_version: int = Field(..., ge=1)
    reason: str = Field(..., min_length=3, max_length=1000)
    chief_complaint: str | None = Field(default=None, max_length=2000)
    diagnosis_description: str | None = Field(default=None, max_length=2000)
    treatment_plan: str | None = Field(default=None, max_length=3000)
    follow_up_instructions: str | None = Field(default=None, max_length=2000)


class VitalSignResponse(ResponseSchema):
    id: UUID
    encounter_id: UUID
    recorded_by: UUID
    bp_systolic: int | None
    bp_diastolic: int | None
    heart_rate: int | None
    temperature_c: Decimal | None
    respiratory_rate: int | None
    spo2_pct: int | None
    weight_kg: Decimal | None
    height_cm: Decimal | None
    derived_bmi: Decimal | None
    is_bmi_derived: bool
    unit_metadata: dict[str, str]
    notes: str | None
    measured_at: datetime


class ClinicalNoteResponse(ResponseSchema):
    id: UUID
    encounter_id: UUID
    author_id: UUID
    note_type: str
    content: str
    created_at: datetime


class DiagnosisResponse(ResponseSchema):
    id: UUID
    encounter_id: UUID
    author_id: UUID
    icd10_code: str | None
    description: str
    assessment: str | None
    created_at: datetime


class TreatmentPlanResponse(ResponseSchema):
    id: UUID
    encounter_id: UUID
    author_id: UUID
    plan_text: str
    created_at: datetime


class FollowUpResponse(ResponseSchema):
    id: UUID
    encounter_id: UUID
    author_id: UUID
    instructions: str
    follow_up_date: date | None
    created_at: datetime


class AmendmentResponse(ResponseSchema):
    id: UUID
    encounter_id: UUID
    amended_by: UUID
    diff_payload: dict[str, Any]
    reason: str
    base_version: int
    new_version: int
    created_at: datetime


class EncounterResponse(ResponseSchema):
    """Clinical Encounter အပြည့်အစုံ (Allergy Banner Metadata အပါအဝင်)။"""

    id: UUID
    patient_id: UUID
    doctor_id: UUID
    appointment_id: UUID | None
    encounter_at: datetime
    chief_complaint: str
    status: str
    finalized_at: datetime | None
    version: int
    created_at: datetime
    updated_at: datetime
    vitals: list[VitalSignResponse] = Field(default_factory=list)
    notes: list[ClinicalNoteResponse] = Field(default_factory=list)
    diagnoses: list[DiagnosisResponse] = Field(default_factory=list)
    treatment_plans: list[TreatmentPlanResponse] = Field(default_factory=list)
    follow_ups: list[FollowUpResponse] = Field(default_factory=list)
    amendments: list[AmendmentResponse] = Field(default_factory=list)
    patient_allergies: list[str] = Field(default_factory=list)


def default_measured_at() -> datetime:
    return datetime.now(UTC)
