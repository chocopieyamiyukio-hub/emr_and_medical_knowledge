"""AI Health Assistant Conversations, Citations နှင့် Safety Events Models (FR-AI-001..014)။"""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import GUID, Base


def utcnow() -> datetime:
    """UTC timezone-aware လက်ရှိအချိန် ပြန်ပေးခြင်း။"""
    return datetime.now(UTC)


class AIConversation(Base):
    """AI Health Information Assistant စကားဝိုင်း ဇယား။"""

    __tablename__ = "ai_conversations"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    language_code: Mapped[str] = mapped_column(String(8), default="my", nullable=False)
    title: Mapped[str] = mapped_column(String(200), default="Health Q&A", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    deleted_by_user_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    messages: Mapped[list[AIMessage]] = relationship(
        back_populates="conversation", cascade="all, delete-orphan"
    )


class AIMessage(Base):
    """AI Assistant မေးခွန်း/အဖြေနှင့် Safety State ဇယား။"""

    __tablename__ = "ai_messages"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    conversation_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("ai_conversations.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    abstained: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    safety_state: Mapped[str] = mapped_column(
        String(48), default="SAFE_GROUNDED", nullable=False
    )
    disclaimer: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    conversation: Mapped[AIConversation] = relationship(back_populates="messages")
    sources: Mapped[list[AIMessageSource]] = relationship(
        back_populates="message", cascade="all, delete-orphan"
    )


class AIMessageSource(Base):
    """AI အဖြေတွင် ကိုးကားထားသော Knowledge Chunks နှင့် RRF Score ဇယား (FR-AI-003)။"""

    __tablename__ = "ai_message_sources"

    message_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("ai_messages.id", ondelete="CASCADE"), primary_key=True
    )
    chunk_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("knowledge_chunks.id", ondelete="CASCADE"), primary_key=True
    )
    rrf_score: Mapped[Decimal] = mapped_column(Numeric(10, 6), nullable=False)

    message: Mapped[AIMessage] = relationship(back_populates="sources")


class AISafetyEvent(Base):
    """Red-Flag, Diagnosis/Dosing Attempt နှင့် Prompt Injection ဖြစ်စဉ် မှတ်တမ်းဇယား (FR-AI-009, FR-AI-013)။"""

    __tablename__ = "ai_safety_events"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    user_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True
    )
    conversation_id: Mapped[UUID | None] = mapped_column(
        GUID(),
        ForeignKey("ai_conversations.id", ondelete="SET NULL"),
        nullable=True,
    )
    event_type: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    trigger_excerpt: Mapped[str] = mapped_column(Text, nullable=False)
    language_code: Mapped[str] = mapped_column(String(8), default="en", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
