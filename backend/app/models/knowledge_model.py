"""Patient Medical Knowledge Hub, Bilingual Content Governance, Offline Packs နှင့် RAG Chunks Models။"""

from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import (
    GUID,
    Base,
    BigIntPKType,
    EmbeddingVectorType,
    JSONBType,
    TSVectorType,
)


def utcnow() -> datetime:
    """UTC timezone-aware လက်ရှိအချိန် ပြန်ပေးခြင်း။"""
    return datetime.now(UTC)


class KnowledgeCategory(Base):
    """ကျန်းမာရေးအသိပညာပေး ကဏ္ဍ ၈ ခု ဇယား (FR-KH-001..008)။"""

    __tablename__ = "knowledge_categories"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    slug: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    name_en: Mapped[str] = mapped_column(String(160), nullable=False)
    name_my: Mapped[str] = mapped_column(String(200), nullable=False)
    description_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_my: Mapped[str | None] = mapped_column(Text, nullable=True)
    display_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class KnowledgeSource(Base):
    """အသိပညာပေးဆောင်းပါးများ၏ မူရင်းအဖွဲ့အစည်းနှင့် License Registry ဇယား (FR-KH-012)။"""

    __tablename__ = "knowledge_sources"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    organization: Mapped[str] = mapped_column(String(200), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    source_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    license_code: Mapped[str] = mapped_column(String(80), nullable=False)
    reuse_status: Mapped[str] = mapped_column(String(40), default="APPROVED", nullable=False)
    attribution_text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )


class KnowledgeArticle(Base):
    """ကျန်းမာရေးပညာပေး ဆောင်းပါးပင်မဇယား (FR-KH-009..020)။"""

    __tablename__ = "knowledge_articles"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    category_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("knowledge_categories.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    source_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("knowledge_sources.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    slug: Mapped[str] = mapped_column(String(140), unique=True, nullable=False)
    ai_assisted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_by: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    category: Mapped[KnowledgeCategory] = relationship()
    source: Mapped[KnowledgeSource] = relationship()
    versions: Mapped[list[KnowledgeVersion]] = relationship(
        back_populates="article", cascade="all, delete-orphan"
    )
    translations: Mapped[list[KnowledgeTranslation]] = relationship(
        back_populates="article", cascade="all, delete-orphan"
    )
    tag_links: Mapped[list[KnowledgeArticleTag]] = relationship(
        back_populates="article", cascade="all, delete-orphan"
    )


class KnowledgeTranslation(Base):
    """EN/MY ဘာသာစကားအလိုက် ဆောင်းပါး Metadata ဇယား (Section 6.2)။"""

    __tablename__ = "knowledge_translations"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    article_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("knowledge_articles.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    language_code: Mapped[str] = mapped_column(String(8), nullable=False)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    article: Mapped[KnowledgeArticle] = relationship(back_populates="translations")


class KnowledgeVersion(Base):
    """Immutable Versioned Bilingual Article Snapshots နှင့် Governance Lifecycle ဇယား (FR-KH-010..019)။"""

    __tablename__ = "knowledge_versions"
    __table_args__ = (
        Index(
            "uq_knowledge_current_pub",
            "article_id",
            "language_code",
            unique=True,
            postgresql_where=text("is_current_published = true"),
            sqlite_where=text("is_current_published = 1"),
        ),
    )

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    article_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("knowledge_articles.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    language_code: Mapped[str] = mapped_column(String(8), index=True, nullable=False)
    version_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    body_json: Mapped[dict[str, Any]] = mapped_column(JSONBType, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="DRAFT", index=True, nullable=False)
    is_current_published: Mapped[bool] = mapped_column(
        Boolean, default=False, index=True, nullable=False
    )
    medical_review_status: Mapped[str] = mapped_column(
        String(32), default="PENDING", nullable=False
    )
    translation_review_status: Mapped[str] = mapped_column(
        String(32), default="PENDING", nullable=False
    )
    author_id: Mapped[UUID | None] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    ai_assisted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    published_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    last_reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    next_review_due: Mapped[date | None] = mapped_column(Date, nullable=True)
    withdrawn_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    withdrawal_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    article: Mapped[KnowledgeArticle] = relationship(back_populates="versions")
    reviews: Mapped[list[KnowledgeReview]] = relationship(
        back_populates="version", cascade="all, delete-orphan"
    )
    chunks: Mapped[list[KnowledgeChunk]] = relationship(
        back_populates="version", cascade="all, delete-orphan"
    )


class KnowledgeReview(Base):
    """Medical နှင့် Myanmar Translation Reviewer ဆုံးဖြတ်ချက် မှတ်တမ်းဇယား (FR-KH-014, FR-KH-015)။"""

    __tablename__ = "knowledge_reviews"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    version_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("knowledge_versions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    reviewer_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    review_type: Mapped[str] = mapped_column(String(32), nullable=False)
    decision: Mapped[str] = mapped_column(String(32), nullable=False)
    comments: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    version: Mapped[KnowledgeVersion] = relationship(back_populates="reviews")


class KnowledgeTag(Base):
    """ဆောင်းပါး Tag အမည်များ ဇယား။"""

    __tablename__ = "knowledge_tags"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)


class KnowledgeArticleTag(Base):
    """Articles နှင့် Tags ချိတ်ဆက်ဇယား။"""

    __tablename__ = "knowledge_article_tags"

    article_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("knowledge_articles.id", ondelete="CASCADE"), primary_key=True
    )
    tag_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("knowledge_tags.id", ondelete="CASCADE"), primary_key=True
    )

    article: Mapped[KnowledgeArticle] = relationship(back_populates="tag_links")
    tag: Mapped[KnowledgeTag] = relationship()


class KnowledgePack(Base):
    """Offline Pack Bundles နှင့် SHA-256 Checksum ဇယား (FR-KH-027)။"""

    __tablename__ = "knowledge_packs"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    language_code: Mapped[str] = mapped_column(String(8), nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    version_tag: Mapped[str] = mapped_column(String(40), default="1.0.0", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    pack_versions: Mapped[list[KnowledgePackVersion]] = relationship(
        back_populates="pack", cascade="all, delete-orphan"
    )


class KnowledgePackVersion(Base):
    """Offline Pack နှင့် Knowledge Version ချိတ်ဆက်ဇယား။"""

    __tablename__ = "knowledge_pack_versions"

    pack_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("knowledge_packs.id", ondelete="CASCADE"), primary_key=True
    )
    version_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("knowledge_versions.id", ondelete="CASCADE"), primary_key=True
    )

    pack: Mapped[KnowledgePack] = relationship(back_populates="pack_versions")


class KnowledgeChunk(Base):
    """Hybrid RAG (pg_trgm + FTS + pgvector) အတွက် Indexed Article Chunks ဇယား (FR-AI-002, FR-AI-010)။"""

    __tablename__ = "knowledge_chunks"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    version_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("knowledge_versions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    chunk_text: Mapped[str] = mapped_column(Text, nullable=False)
    fts_vector: Mapped[str | None] = mapped_column(TSVectorType, nullable=True)
    embedding: Mapped[list[float] | None] = mapped_column(EmbeddingVectorType, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True, nullable=False)

    version: Mapped[KnowledgeVersion] = relationship(back_populates="chunks")


class KnowledgeMedia(Base):
    """ဆောင်းပါးတွင်း ပုံများနှင့် Attribution Metadata ဇယား။"""

    __tablename__ = "knowledge_media"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    version_id: Mapped[UUID] = mapped_column(
        GUID(),
        ForeignKey("knowledge_versions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    media_url: Mapped[str] = mapped_column(String(512), nullable=False)
    alt_text: Mapped[str] = mapped_column(String(255), nullable=False)
    license_note: Mapped[str] = mapped_column(String(255), nullable=False)


class KnowledgeSyncEvent(Base):
    """Knowledge Hub Delta Sync နှင့် Withdrawal Propagation ဇယား (Monotonic `knowledge_change_seq`)။"""

    __tablename__ = "knowledge_sync_events"

    knowledge_change_seq: Mapped[int] = mapped_column(
        BigIntPKType, primary_key=True, autoincrement=True
    )
    article_id: Mapped[UUID] = mapped_column(GUID(), index=True, nullable=False)
    version_id: Mapped[UUID] = mapped_column(GUID(), nullable=False)
    language_code: Mapped[str] = mapped_column(String(8), nullable=False)
    event_type: Mapped[str] = mapped_column(String(32), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )


class PatientBookmark(Base):
    """အသုံးပြုသူ၏ Bookmark မှတ်သားထားသော ဆောင်းပါးများ ဇယား (FR-KH-024)။"""

    __tablename__ = "patient_bookmarks"

    user_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    article_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("knowledge_articles.id", ondelete="CASCADE"), primary_key=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )


class KnowledgeReadingHistory(Base):
    """ဖတ်ရှုပြီးသား ဆောင်းပါး History ဇယား (FR-KH-025)။"""

    __tablename__ = "knowledge_reading_history"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    article_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("knowledge_articles.id", ondelete="CASCADE"), nullable=False
    )
    last_read_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )


class KnowledgeFeedback(Base):
    """လူနာများထံမှ ဆောင်းပါးဆိုင်ရာ Feedback ဇယား (FR-KH-026, FR-KH-020)။"""

    __tablename__ = "knowledge_feedback"

    id: Mapped[UUID] = mapped_column(GUID(), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    version_id: Mapped[UUID] = mapped_column(
        GUID(), ForeignKey("knowledge_versions.id", ondelete="CASCADE"), nullable=False
    )
    language_code: Mapped[str] = mapped_column(String(8), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="OPEN", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
