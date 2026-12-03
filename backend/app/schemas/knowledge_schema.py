"""Medical Knowledge Hub, Content Governance, Bilingual EN/MY Articles, Offline Packs နှင့် Feedback Schemas။"""

from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from pydantic import Field, field_validator

from app.schemas import ResponseSchema, StrictInputSchema, normalize_nfc


class ArticleSectionsInput(StrictInputSchema):
    """Appendix B & Section 6.3 စံနှုန်းမီ Structured Article Sections Schema။"""

    overview: str = Field(..., min_length=10)
    what_it_is: str | None = None
    causes: str | None = None
    symptoms: str | None = None
    risk_factors: str | None = None
    prevention: str | None = None
    self_care: str | None = None
    when_to_seek_help: str | None = None
    emergency_signs: str | None = None
    medicine_usage_notes: str | None = None
    references: list[str] = Field(default_factory=list)


class KnowledgeSourceCreateRequest(StrictInputSchema):
    """Source & License Registry Request Schema (FR-KH-012)။"""

    organization: str = Field(..., min_length=2, max_length=200)
    title: str = Field(..., min_length=2, max_length=255)
    source_url: str | None = Field(default=None, max_length=512)
    license_code: str = Field(..., min_length=2, max_length=80)
    reuse_status: str = Field(
        default="APPROVED", pattern=r"^(APPROVED|LINK_ONLY|RESTRICTED|PENDING)$"
    )
    attribution_text: str = Field(..., min_length=3, max_length=1000)


class KnowledgeArticleCreateRequest(StrictInputSchema):
    """Bilingual EN/MY Draft ဆောင်းပါး ဖန်တီးခြင်း Request (FR-KH-009..011)။"""

    category_id: UUID
    source_id: UUID
    slug: str = Field(..., min_length=3, max_length=140, pattern=r"^[a-z0-9-]+$")
    language_code: str = Field(..., pattern=r"^(en|my)$")
    title: str = Field(..., min_length=3, max_length=300)
    summary: str = Field(..., min_length=10, max_length=2000)
    body_json: ArticleSectionsInput
    tags: list[str] = Field(default_factory=list)
    ai_assisted: bool = False
    next_review_due: date | None = None

    @field_validator("title", "summary")
    @classmethod
    def _norm(cls, v: str) -> str:
        return normalize_nfc(v)


class KnowledgeArticleUpdateRequest(StrictInputSchema):
    """Draft သို့မဟုတ် Version အသစ် ပြင်ဆင်ဖန်တီးခြင်း Request။"""

    language_code: str = Field(..., pattern=r"^(en|my)$")
    title: str = Field(..., min_length=3, max_length=300)
    summary: str = Field(..., min_length=10, max_length=2000)
    body_json: ArticleSectionsInput
    tags: list[str] | None = None
    ai_assisted: bool = False
    next_review_due: date | None = None

    @field_validator("title", "summary")
    @classmethod
    def _norm(cls, v: str) -> str:
        return normalize_nfc(v)


class KnowledgeReviewRequest(StrictInputSchema):
    """Medical / Myanmar Translation Reviewer Decision Request (FR-KH-014, 015)။"""

    version_id: UUID
    review_type: str = Field(..., pattern=r"^(MEDICAL|TRANSLATION)$")
    decision: str = Field(..., pattern=r"^(APPROVED|REJECTED)$")
    comments: str | None = Field(default=None, max_length=1500)


class KnowledgePublishRequest(StrictInputSchema):
    """Publisher မှ Published ပြုလုပ်ခြင်း Request (FR-KH-012, 015)။"""

    version_id: UUID
    next_review_due: date | None = None


class KnowledgeWithdrawRequest(StrictInputSchema):
    """Published ဆောင်းပါးကို Withdraw/Archive လုပ်ခြင်း Request (FR-KH-018)။"""

    version_id: UUID | None = None
    reason: str = Field(..., min_length=3, max_length=1000)


class KnowledgePackCreateRequest(StrictInputSchema):
    """Offline Pack Bundle ဖန်တီးခြင်း Request (FR-KH-027)။"""

    name: str = Field(..., min_length=2, max_length=180)
    description: str | None = Field(default=None, max_length=1000)
    language_code: str = Field(..., pattern=r"^(en|my)$")
    version_ids: list[UUID] = Field(..., min_length=1)
    version_tag: str = Field(default="1.0.0", max_length=40)


class BookmarkRequest(StrictInputSchema):
    article_id: UUID


class ReadingHistoryRequest(StrictInputSchema):
    article_id: UUID


class KnowledgeFeedbackRequest(StrictInputSchema):
    """Version/Language နှင့်ချိတ်၍ Feedback ပေးပို့ခြင်း (FR-KH-026)။"""

    version_id: UUID
    language_code: str = Field(..., pattern=r"^(en|my)$")
    message: str = Field(..., min_length=3, max_length=2000)


class CategoryResponse(ResponseSchema):
    id: UUID
    slug: str
    name_en: str
    name_my: str
    description_en: str | None
    description_my: str | None
    display_order: int


class SourceResponse(ResponseSchema):
    id: UUID
    organization: str
    title: str
    source_url: str | None
    license_code: str
    reuse_status: str
    attribution_text: str


class ArticleVersionResponse(ResponseSchema):
    id: UUID
    article_id: UUID
    language_code: str
    version_number: int
    title: str
    summary: str
    body_json: dict[str, object]
    status: str
    is_current_published: bool
    medical_review_status: str
    translation_review_status: str
    ai_assisted: bool
    content_hash: str
    published_at: datetime | None
    last_reviewed_at: datetime | None
    next_review_due: date | None
    withdrawn_at: datetime | None
    withdrawal_reason: str | None


class ArticleDetailResponse(ResponseSchema):
    """Public/Patient Knowledge Hub Article Response (Source Attribution + Disclaimer ပါ)။"""

    article_id: UUID
    slug: str
    category: CategoryResponse
    source: SourceResponse
    tags: list[str]
    version: ArticleVersionResponse
    educational_disclaimer: str = (
        "ဤဆောင်းပါးသည် အထွေထွေကျန်းမာရေးပညာပေးသက်သက်သာ ဖြစ်ပါသည်။ ဆေးဘက်ဆိုင်ရာ ကုသမှုအတွက် ဆရာဝန်နှင့် တိုင်ပင်ပါ။"
    )


class KnowledgeSyncManifestItem(ResponseSchema):
    article_id: UUID
    version_id: UUID
    language_code: str
    version_number: int
    title: str
    content_hash: str
    status: str
    published_at: datetime | None
    last_reviewed_at: datetime | None


class KnowledgeSyncManifestResponse(ResponseSchema):
    latest_knowledge_seq: int
    offline_cap_mb: int
    items: list[KnowledgeSyncManifestItem]


class KnowledgeSyncDeltaItem(ResponseSchema):
    knowledge_change_seq: int
    article_id: UUID
    version_id: UUID
    language_code: str
    event_type: str
    created_at: datetime
    article_detail: ArticleDetailResponse | None = None


class KnowledgeSyncDeltaResponse(ResponseSchema):
    next_cursor: int
    has_more: bool
    events: list[KnowledgeSyncDeltaItem]


class PackSummaryResponse(ResponseSchema):
    id: UUID
    name: str
    description: str | None
    language_code: str
    content_hash: str
    size_bytes: int
    version_tag: str


class PackDownloadResponse(ResponseSchema):
    pack: PackSummaryResponse
    articles: list[ArticleDetailResponse]
