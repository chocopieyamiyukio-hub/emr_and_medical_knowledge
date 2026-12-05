"""AI Health Information Assistant Schemas (Citations, Red-Flag Escalation, Abstention)။"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import ConfigDict, Field, field_validator

from app.schemas import ResponseSchema, StrictInputSchema, normalize_nfc


class AIAskRequest(StrictInputSchema):
    """AI Health Information Assistant မေးခွန်း Request (FR-AI-001, FR-AI-010)။"""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "question": "What are common diseases?",
                "language_code": "en",
            }
        },
    )

    question: str = Field(..., min_length=2, max_length=2000)
    conversation_id: UUID | None = Field(
        default=None,
        description="Omit this field to start a new conversation.",
    )
    language_code: str | None = Field(default=None, pattern=r"^(en|my)$")

    @field_validator("question")
    @classmethod
    def _norm(cls, v: str) -> str:
        return normalize_nfc(v)


class CitationItem(ResponseSchema):
    """Pre-Display Citation Validator ဖြင့် စစ်ဆေးပြီးသား ကိုးကားချက် (FR-AI-003)။"""

    chunk_id: UUID
    article_id: UUID
    version_id: UUID
    version_number: int
    language_code: str
    title: str
    source_organization: str
    source_url: str | None
    last_reviewed_at: str | None
    rrf_score: Decimal


class AIAskResponse(ResponseSchema):
    """Safety-Gated Hybrid RAG AI Response (FR-AI-003..014)။"""

    conversation_id: UUID
    message_id: UUID
    language_code: str
    answer: str
    abstained: bool
    safety_state: str
    emr_isolated: bool = True
    disclaimer: str
    emergency_alert: str | None = None
    fallback_search_suggested: bool = False
    citations: list[CitationItem] = Field(default_factory=list)


class AIMessageResponse(ResponseSchema):
    id: UUID
    role: str
    content: str
    abstained: bool
    safety_state: str
    disclaimer: str | None
    created_at: datetime
    citations: list[CitationItem] = Field(default_factory=list)


class AIConversationResponse(ResponseSchema):
    id: UUID
    language_code: str
    title: str
    created_at: datetime
    messages: list[AIMessageResponse] = Field(default_factory=list)
