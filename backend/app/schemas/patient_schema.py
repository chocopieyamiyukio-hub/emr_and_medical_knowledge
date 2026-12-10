"""Patient Registration, Allergies, Conditions, Duplicate Guard နှင့် Merge Schemas (FR-PAT)။"""

from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from pydantic import Field, field_validator, model_validator

from app.schemas import ResponseSchema, StrictInputSchema, normalize_nfc, validate_email_format


class PatientContactInput(StrictInputSchema):
    """အရေးပေါ်ဆက်သွယ်ရမည့်သူ Input (FR-PAT-004)။"""

    name: str = Field(..., min_length=1, max_length=200)
    relationship: str = Field(..., min_length=1, max_length=80)
    phone: str = Field(..., min_length=5, max_length=40)

    @field_validator("name", "relationship")
    @classmethod
    def _norm(cls, v: str) -> str:
        return normalize_nfc(v)


class PatientAllergyInput(StrictInputSchema):
    """ဓာတ်မတည့်မှု Input (FR-PAT-005)။"""

    allergen_name: str = Field(..., min_length=1, max_length=160)
    severity: str = Field(default="MODERATE", pattern=r"^(MILD|MODERATE|SEVERE)$")
    reaction_notes: str | None = Field(default=None, max_length=1000)

    @field_validator("allergen_name")
    @classmethod
    def _norm(cls, v: str) -> str:
        return normalize_nfc(v)


class PatientConditionInput(StrictInputSchema):
    """နာတာရှည်ရောဂါအခြေအနေ Input (FR-PAT-005)။"""

    condition_name: str = Field(..., min_length=1, max_length=200)
    status: str = Field(default="ACTIVE", pattern=r"^(ACTIVE|CHRONIC|RESOLVED)$")
    notes: str | None = Field(default=None, max_length=1000)

    @field_validator("condition_name")
    @classmethod
    def _norm(cls, v: str) -> str:
        return normalize_nfc(v)


class PatientCreateRequest(StrictInputSchema):
    """လူနာအသစ် မှတ်ပုံတင်ခြင်း Request (Client UUIDv4 ပံ့ပိုးသည် - FR-PAT-001..005)။"""

    id: UUID | None = None
    full_name: str = Field(..., min_length=2, max_length=200)
    dob: date
    gender: str = Field(..., pattern=r"^(MALE|FEMALE|OTHER|UNSPECIFIED)$")
    phone: str = Field(..., min_length=5, max_length=40)
    address: str | None = Field(default=None, max_length=500)
    blood_type: str | None = Field(
        default=None, pattern=r"^(A\+|A-|B\+|B-|AB\+|AB-|O\+|O-)$"
    )
    emergency_contacts: list[PatientContactInput] = Field(default_factory=list)
    allergies: list[PatientAllergyInput] = Field(default_factory=list)
    conditions: list[PatientConditionInput] = Field(default_factory=list)
    acknowledge_duplicate: bool = False

    @field_validator("full_name")
    @classmethod
    def _norm_name(cls, v: str) -> str:
        return normalize_nfc(v)


class PatientUpdateRequest(StrictInputSchema):
    """လူနာ Demographics ပြင်ဆင်ခြင်း (Optimistic locking version ပါဝင်သည် - FR-PAT-007)။"""

    base_version: int = Field(..., ge=1)
    full_name: str | None = Field(default=None, min_length=2, max_length=200)
    dob: date | None = None
    gender: str | None = Field(
        default=None, pattern=r"^(MALE|FEMALE|OTHER|UNSPECIFIED)$"
    )
    phone: str | None = Field(default=None, min_length=5, max_length=40)
    address: str | None = Field(default=None, max_length=500)
    blood_type: str | None = Field(
        default=None, pattern=r"^(A\+|A-|B\+|B-|AB\+|AB-|O\+|O-)$"
    )

    @field_validator("full_name")
    @classmethod
    def _norm_name(cls, v: str | None) -> str | None:
        return normalize_nfc(v) if v is not None else None


class PatientMergeRequest(StrictInputSchema):
    """Duplicate လူနာမှတ်တမ်းများကို Audited Manual Merge ပြုလုပ်ခြင်း Request (FR-PAT-008)။"""

    source_patient_id: UUID
    target_patient_id: UUID
    reason: str = Field(..., min_length=3, max_length=500)


class LinkUserRequest(StrictInputSchema):
    """လူနာမှတ်တမ်းကို Portal User Account နှင့် ချိတ်ဆက်ခြင်း Request (FR-PAT-009)။"""

    user_id: UUID | None = None
    email: str | None = Field(default=None, min_length=5, max_length=255)

    @field_validator("email")
    @classmethod
    def _check_email(cls, v: str | None) -> str | None:
        return validate_email_format(v) if v is not None else None

    @model_validator(mode="after")
    def _require_user_id_or_email(self) -> LinkUserRequest:
        if self.user_id is None and self.email is None:
            raise ValueError("user_id သို့မဟုတ် email တစ်ခုခု ထည့်သွင်းရမည်။")
        return self


class PatientContactResponse(ResponseSchema):
    id: UUID
    name: str
    relationship: str = Field(validation_alias="relationship_label")
    phone: str


class PatientAllergyResponse(ResponseSchema):
    id: UUID
    allergen_name: str
    severity: str
    reaction_notes: str | None


class PatientConditionResponse(ResponseSchema):
    id: UUID
    condition_name: str
    status: str
    notes: str | None


class DuplicateCandidateResponse(ResponseSchema):
    """Duplicate ဖြစ်နိုင်ခြေရှိသော လူနာမှတ်တမ်း သတိပေးချက်။"""

    patient_id: UUID
    clinic_patient_no: str
    full_name: str
    dob: date
    phone: str
    match_reason: str


class PatientResponse(ResponseSchema):
    """လူနာမှတ်တမ်း အကျဉ်းနှင့် Duplicate Warning Status။"""

    id: UUID
    user_id: UUID | None
    clinic_patient_no: str
    full_name: str
    dob: date
    gender: str
    phone: str
    address: str | None
    blood_type: str | None
    version: int
    is_deleted: bool
    created_at: datetime
    updated_at: datetime
    duplicate_warnings: list[DuplicateCandidateResponse] = Field(default_factory=list)


class PatientDetailResponse(PatientResponse):
    """Contacts, Allergies နှင့် Conditions အပြည့်အစုံ ပါဝင်သော Patient Response။"""

    contacts: list[PatientContactResponse] = Field(default_factory=list)
    allergies: list[PatientAllergyResponse] = Field(default_factory=list)
    conditions: list[PatientConditionResponse] = Field(default_factory=list)
