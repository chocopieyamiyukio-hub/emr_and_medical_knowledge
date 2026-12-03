"""Authentication, Registration, Token Rotation နှင့် Profile Update Schemas (FR-AUTH)။"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import Field, field_validator

from app.schemas import (
    ResponseSchema,
    StrictInputSchema,
    normalize_nfc,
    validate_email_format,
)


class RegisterRequest(StrictInputSchema):
    """Patient Self-Registration Request Schema (FR-AUTH-001)။"""

    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=200)
    phone: str | None = Field(default=None, max_length=40)

    @field_validator("email")
    @classmethod
    def _check_email(cls, v: str) -> str:
        return validate_email_format(v)

    @field_validator("full_name")
    @classmethod
    def _norm_name(cls, v: str) -> str:
        return normalize_nfc(v)


class LoginRequest(StrictInputSchema):
    """Login Request Schema (FR-AUTH-002, FR-AUTH-008)။"""

    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=1, max_length=128)
    device_name: str | None = Field(default=None, max_length=120)

    @field_validator("email")
    @classmethod
    def _check_email(cls, v: str) -> str:
        return validate_email_format(v)


class RefreshRequest(StrictInputSchema):
    """Refresh Token Rotation Request Schema (FR-AUTH-006)။"""

    refresh_token: str = Field(..., min_length=16)


class LogoutRequest(StrictInputSchema):
    """Logout နှင့် Token Family Revocation Request Schema (FR-AUTH-006)။"""

    refresh_token: str | None = Field(default=None)


class UpdateMeRequest(StrictInputSchema):
    """မိမိကိုယ်ပိုင် Profile ပြင်ဆင်ခွင့်ရှိသော Fields များ (FR-AUTH-005)။"""

    full_name: str | None = Field(default=None, min_length=2, max_length=200)
    phone: str | None = Field(default=None, max_length=40)

    @field_validator("full_name")
    @classmethod
    def _norm_name(cls, v: str | None) -> str | None:
        return normalize_nfc(v) if v is not None else None


class UserResponse(ResponseSchema):
    """Authenticated User အချက်အလက် Response။"""

    id: UUID
    email: str
    full_name: str
    phone: str | None
    is_active: bool
    roles: list[str]
    permissions: list[str]
    created_at: datetime


class TokenResponse(ResponseSchema):
    """Access Token, Rotating Refresh Token နှင့် Offline TTL Metadata Response။"""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in_seconds: int
    offline_session_max_hours: int
    user: UserResponse


class DoctorSummaryResponse(ResponseSchema):
    """ရက်ချိန်းယူရာတွင် ရွေးချယ်ရန် Active Doctor စာရင်း Response။"""

    id: UUID
    full_name: str
    email: str
