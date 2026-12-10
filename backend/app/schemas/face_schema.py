"""Face Authentication Request/Response Schemas (`/api/v1/face`)။"""

from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import Field

from app.schemas import ResponseSchema, StrictInputSchema


class FaceChallengeRequest(StrictInputSchema):
    """Single-use Active Liveness Challenge တောင်းဆိုမှု Schema။"""

    purpose: Literal["VERIFY", "ENROLL"] = "VERIFY"
    user_hint: str | None = Field(default=None, max_length=255)
    device_name: str | None = Field(default=None, max_length=120)


class FaceChallengeResponse(ResponseSchema):
    """Server-issued Liveness Challenge Response။"""

    challenge_id: UUID
    purpose: str
    actions: list[str]
    expires_in_seconds: int


class BiometricConsentRequest(StrictInputSchema):
    """Biometric မျက်နှာဒေတာ အသုံးပြုခွင့်ပြုချက် Schema။"""

    consent_version: str = Field(default="1.0", min_length=1, max_length=32)
    granted_via: str = Field(default="mobile_app", min_length=2, max_length=40)


class BiometricConsentResponse(ResponseSchema):
    """Biometric Consent Confirmation Response။"""

    id: UUID
    consent_version: str
    granted_via: str
    granted_at: datetime


class FaceEnrollmentQualityItem(ResponseSchema):
    """Enrolled frame တစ်ခုချင်းစီ၏ Quality Summary။"""

    frame_index: int
    quality_score: float
    det_score: float
    pad_score: float


class FaceEnrollmentResponse(ResponseSchema):
    """Face Enrollment အောင်မြင်ကြောင်း Response။"""

    enrollment_id: UUID
    status: str
    model_name: str
    model_version: str
    template_count: int
    created_at: datetime
    quality: list[FaceEnrollmentQualityItem] = Field(default_factory=list)


class FaceEnrollmentStatusResponse(ResponseSchema):
    """လက်ရှိ User ၏ Face Enrollment အခြေအနေ Response။"""

    enrolled: bool
    has_consent: bool
    enrollment_id: UUID | None = None
    model_name: str | None = None
    model_version: str | None = None
    template_count: int = 0
    created_at: datetime | None = None


class FaceAuthAttemptResponse(ResponseSchema):
    """Admin FAR/FRR Monitoring အတွက် Face Auth Attempt မှတ်တမ်း Response။"""

    id: UUID
    mode: str
    claimed_user_id: UUID | None
    matched_user_id: UUID | None
    result: str
    failure_code: str | None
    best_score: float | None
    pad_score: float | None
    model_version: str | None
    device_name: str | None
    request_id: str | None
    created_at: datetime
