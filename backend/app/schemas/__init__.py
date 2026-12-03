"""Pydantic v2 Base Schemas (Strict extra='forbid' Validation နှင့် Myanmar NFC Normalization)။"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

from pydantic import BaseModel, ConfigDict

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def normalize_nfc(value: str) -> str:
    """မြန်မာ Unicode နှင့် စာသားများကို NFC Normalization ပြုလုပ်ခြင်း (FR-KH-010, NFR-USE-002)။"""
    return unicodedata.normalize("NFC", value).strip()


def validate_email_format(value: str) -> str:
    """Email ပုံစံ မှန်ကန်မှု စစ်ဆေးခြင်း။"""
    cleaned = value.strip().lower()
    if not _EMAIL_RE.match(cleaned):
        raise ValueError("Email format မမှန်ကန်ပါ။")
    return cleaned


class StrictInputSchema(BaseModel):
    """Input Request အားလုံးအတွက် extra='forbid' ကန့်သတ်ထားသော Base Schema (NFR-SEC-009)။"""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ResponseSchema(BaseModel):
    """ORM Model များမှ JSON Response ပြောင်းလဲရန် Base Schema။"""

    model_config = ConfigDict(from_attributes=True)


class ErrorDetailSchema(ResponseSchema):
    """SRS Section 5.3 စံနှုန်းမီ Error Body Schema။"""

    code: str
    message: str
    details: Any = None
    request_id: str


class ErrorEnvelopeSchema(ResponseSchema):
    """API Error Envelope Wrapper။"""

    error: ErrorDetailSchema
