"""Medical Knowledge Hub, Bilingual Content Governance, Offline Packs, Sync & Withdrawal Controller (FR-KH)။"""

from __future__ import annotations

import hashlib
import json
import unicodedata
from datetime import UTC, date, datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import func, or_, select, text
from sqlalchemy.orm import Session

from app.config.security import (
    PERM_CONTENT_AUTHOR,
    PERM_CONTENT_PUBLISH,
    PERM_CONTENT_REVIEW,
    ROLE_ADMIN,
    AppError,
    AuthenticatedUser,
)
from app.config.settings import settings
from app.config.telehealth import get_embedding_provider
from app.controllers.admin_controller import record_audit_log
from app.models.knowledge_model import (
    KnowledgeArticle,
    KnowledgeArticleTag,
    KnowledgeCategory,
    KnowledgeChunk,
    KnowledgeFeedback,
    KnowledgePack,
    KnowledgePackVersion,
    KnowledgeReadingHistory,
    KnowledgeReview,
    KnowledgeSource,
    KnowledgeSyncEvent,
    KnowledgeTag,
    KnowledgeTranslation,
    KnowledgeVersion,
    PatientBookmark,
)
from app.schemas.knowledge_schema import (
    ArticleDetailResponse,
    ArticleVersionResponse,
    CategoryResponse,
    KnowledgeArticleCreateRequest,
    KnowledgeArticleUpdateRequest,
    KnowledgeFeedbackRequest,
    KnowledgePackCreateRequest,
    KnowledgePublishRequest,
    KnowledgeReviewRequest,
    KnowledgeSourceCreateRequest,
    KnowledgeSyncDeltaItem,
    KnowledgeSyncDeltaResponse,
    KnowledgeSyncManifestItem,
    KnowledgeSyncManifestResponse,
    KnowledgeWithdrawRequest,
    PackDownloadResponse,
    PackSummaryResponse,
    SourceResponse,
)

DEFAULT_CATEGORIES: list[tuple[str, str, str, int]] = [
    ("diseases-conditions", "Diseases and Conditions", "အဖြစ်များသော ရောဂါများနှင့် နာတာရှည်အခြေအနေများ", 1),
    ("symptoms-warning-signs", "Symptoms and Warning Signs", "ရောဂါလက္ခဏာများနှင့် အရေးပေါ်သတိပြုဖွယ်ရာများ", 2),
    ("medicine-education", "Medicine Education", "ဆေးဝါးဆိုင်ရာ ဗဟုသုတ", 3),
    ("first-aid-emergency", "First Aid and Emergency Awareness", "ရှေးဦးသူနာပြုနှင့် အရေးပေါ်အခြေအနေ", 4),
    ("nutrition-lifestyle", "Nutrition and Lifestyle", "အာဟာရနှင့် ကျန်းမာသောနေထိုင်မှု", 5),
    ("preventive-healthcare", "Preventive Healthcare", "ကာကွယ်ရေးနှင့် ပြည်သူ့ကျန်းမာရေး", 6),
    ("maternal-child-health", "Maternal and Child Health", "မိခင်နှင့် ကလေးကျန်းမာရေး", 7),
    ("mental-health-wellbeing", "General Mental Health and Well-being", "စိတ်ကျန်းမာရေးနှင့် စိတ်ဖိစီးမှုဆိုင်ရာ ပညာပေး", 8),
]

EXTERNAL_MEDICAL_SOURCES: list[tuple[str, str, str]] = [
    ("MedlinePlus", "MedlinePlus Medical Information", "https://medlineplus.gov/"),
    ("World Health Organization", "WHO Health Information", "https://www.who.int/"),
    ("DailyMed", "DailyMed Medication Information", "https://dailymed.nlm.nih.gov/dailymed/"),
    ("Centers for Disease Control and Prevention", "CDC Health Information", "https://www.cdc.gov/"),
    ("Myanmar Ministry of Health", "Myanmar Ministry of Health and Sports", "https://www.mohs.gov.mm/"),
]


def ensure_categories_seeded(db: Session) -> list[KnowledgeCategory]:
    """Knowledge Hub ကဏ္ဍ ၈ ခု မရှိသေးပါက Seed ထည့်သွင်းခြင်း (FR-KH-001..008)။"""
    existing = {c.slug: c for c in db.scalars(select(KnowledgeCategory)).all()}
    changed = False
    for slug, name_en, name_my, order_idx in DEFAULT_CATEGORIES:
        if slug not in existing:
            cat = KnowledgeCategory(
                slug=slug,
                name_en=name_en,
                name_my=name_my,
                display_order=order_idx,
            )
            db.add(cat)
            changed = True
    if changed:
        db.commit()
    return list(
        db.scalars(select(KnowledgeCategory).order_by(KnowledgeCategory.display_order)).all()
    )


def _compute_version_hash(title: str, summary: str, body_json: dict[str, Any]) -> str:
    canonical = json.dumps(
        {"title": title, "summary": summary, "body_json": body_json},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _serialize_pack_payload(versions: list[KnowledgeVersion]) -> bytes:
    """Offline Pack Checksum နှင့် Size တွက်ချက်ရန် Canonical JSON Byte Serializer။"""
    return json.dumps(
        [
            {
                "version_id": str(v.id),
                "content_hash": v.content_hash,
                "body_json": v.body_json,
            }
            for v in sorted(versions, key=lambda x: str(x.id))
        ],
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _build_chunks_from_body(
    title: str,
    summary: str,
    body_json: dict[str, Any],
) -> list[str]:
    """Structured body_json မှ Hybrid RAG Chunks များ ခွဲထုတ်ခြင်း။"""
    chunks: list[str] = [f"{title}. {summary}"]
    for key, val in body_json.items():
        if not val:
            continue
        if isinstance(val, list):
            text_val = "; ".join(str(x) for x in val if x)
        else:
            text_val = str(val)
        cleaned = unicodedata.normalize("NFC", text_val).strip()
        if cleaned:
            chunks.append(f"{title} ({key}): {cleaned}")
    return chunks


def _to_article_detail(version: KnowledgeVersion) -> ArticleDetailResponse:
    article = version.article
    tags = [link.tag.name for link in article.tag_links if link.tag is not None]
    return ArticleDetailResponse(
        article_id=article.id,
        slug=article.slug,
        category=CategoryResponse.model_validate(article.category),
        source=SourceResponse.model_validate(article.source),
        tags=tags,
        version=ArticleVersionResponse.model_validate(version),
    )


def list_categories(db: Session) -> list[CategoryResponse]:
    cats = ensure_categories_seeded(db)
    return [CategoryResponse.model_validate(c) for c in cats]


def list_sources(db: Session) -> list[SourceResponse]:
    rows = db.scalars(select(KnowledgeSource).order_by(KnowledgeSource.organization)).all()
    return [SourceResponse.model_validate(r) for r in rows]


def create_source(
    db: Session,
    actor: AuthenticatedUser,
    payload: KnowledgeSourceCreateRequest,
) -> SourceResponse:
    """Source organization နှင့် License registry ထည့်သွင်းခြင်း (FR-KH-012)။"""
    if not (actor.has_role(ROLE_ADMIN) or actor.has_permission(PERM_CONTENT_AUTHOR, PERM_CONTENT_PUBLISH)):
        raise AppError(status_code=403, code="FORBIDDEN", message="Source ထည့်သွင်းခွင့်မရှိပါ။")

    src = KnowledgeSource(
        organization=payload.organization,
        title=payload.title,
        source_url=payload.source_url,
        license_code=payload.license_code,
        reuse_status=payload.reuse_status,
        attribution_text=payload.attribution_text,
    )
    db.add(src)
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="KNOWLEDGE_SOURCE_CREATED",
        entity_type="KNOWLEDGE_SOURCE",
        entity_id=src.id,
        before_after={"organization": src.organization, "license_code": src.license_code},
    )
    db.commit()
    db.refresh(src)
    return SourceResponse.model_validate(src)


def _attach_tags(db: Session, article: KnowledgeArticle, tag_names: list[str]) -> None:
    article.tag_links.clear()
    db.flush()
    for raw_name in tag_names:
        name = unicodedata.normalize("NFC", raw_name).strip().lower()
        if not name:
            continue
        tag = db.scalar(select(KnowledgeTag).where(KnowledgeTag.name == name))
        if tag is None:
            tag = KnowledgeTag(name=name)
            db.add(tag)
            db.flush()
        article.tag_links.append(KnowledgeArticleTag(article_id=article.id, tag_id=tag.id))


def create_article_draft(
    db: Session,
    actor: AuthenticatedUser,
    payload: KnowledgeArticleCreateRequest,
) -> ArticleDetailResponse:
    """CONTENT_AUTHOR မှ နှစ်ဘာသာ DRAFT ဆောင်းပါး ဖန်တီးခြင်း (FR-KH-009..011)။"""
    if not actor.has_permission(PERM_CONTENT_AUTHOR):
        raise AppError(
            status_code=403,
            code="FORBIDDEN_CONTENT_AUTHOR",
            message="CONTENT_AUTHOR permission ရှိသူများသာ ဆောင်းပါးမူကြမ်း ဖန်တီးနိုင်ပါသည်။",
        )

    cat = db.get(KnowledgeCategory, payload.category_id)
    src = db.get(KnowledgeSource, payload.source_id)
    if cat is None or src is None:
        raise AppError(status_code=404, code="CATEGORY_OR_SOURCE_NOT_FOUND", message="Category သို့မဟုတ် Source မတွေ့ရှိပါ။")

    existing_slug = db.scalar(select(KnowledgeArticle).where(KnowledgeArticle.slug == payload.slug))
    if existing_slug is not None:
        raise AppError(status_code=409, code="SLUG_EXISTS", message="ဤ Article slug ရှိပြီးသားဖြစ်ပါသည်။")

    article = KnowledgeArticle(
        category_id=cat.id,
        source_id=src.id,
        slug=payload.slug,
        ai_assisted=payload.ai_assisted,
        created_by=actor.id,
    )
    db.add(article)
    db.flush()

    _attach_tags(db, article, payload.tags)

    body_dict = payload.body_json.model_dump()
    content_hash = _compute_version_hash(payload.title, payload.summary, body_dict)
    translation_req = "PENDING" if payload.language_code == "my" else "NOT_REQUIRED"

    version = KnowledgeVersion(
        article_id=article.id,
        language_code=payload.language_code,
        version_number=1,
        title=payload.title,
        summary=payload.summary,
        body_json=body_dict,
        status="DRAFT",
        is_current_published=False,
        medical_review_status="PENDING",
        translation_review_status=translation_req,
        author_id=actor.id,
        ai_assisted=payload.ai_assisted,
        content_hash=content_hash,
        next_review_due=payload.next_review_due,
    )
    db.add(version)
    db.add(
        KnowledgeTranslation(
            article_id=article.id,
            language_code=payload.language_code,
            title=payload.title,
            summary=payload.summary,
        )
    )
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="KNOWLEDGE_DRAFT_CREATED",
        entity_type="KNOWLEDGE_VERSION",
        entity_id=version.id,
        before_after={"slug": article.slug, "lang": payload.language_code},
    )
    db.commit()
    db.refresh(version)
    return _to_article_detail(version)


def update_article_or_add_language(
    db: Session,
    actor: AuthenticatedUser,
    article_id: UUID,
    payload: KnowledgeArticleUpdateRequest,
) -> ArticleDetailResponse:
    """Draft ပြင်ဆင်ခြင်း သို့မဟုတ် Version/Language အသစ် ဖန်တီးခြင်း (Immutable history ထိန်းသိမ်းသည် - FR-KH-019)။"""
    if not actor.has_permission(PERM_CONTENT_AUTHOR):
        raise AppError(status_code=403, code="FORBIDDEN_CONTENT_AUTHOR", message="CONTENT_AUTHOR permission လိုအပ်ပါသည်။")

    article = db.get(KnowledgeArticle, article_id)
    if article is None:
        raise AppError(status_code=404, code="ARTICLE_NOT_FOUND", message="ဆောင်းပါးမတွေ့ရှိပါ။")

    if payload.tags is not None:
        _attach_tags(db, article, payload.tags)

    latest = db.scalar(
        select(KnowledgeVersion)
        .where(
            KnowledgeVersion.article_id == article.id,
            KnowledgeVersion.language_code == payload.language_code,
        )
        .order_by(KnowledgeVersion.version_number.desc())
    )
    body_dict = payload.body_json.model_dump()
    content_hash = _compute_version_hash(payload.title, payload.summary, body_dict)
    translation_req = "PENDING" if payload.language_code == "my" else "NOT_REQUIRED"

    if latest is not None and latest.status == "DRAFT":
        latest.title = payload.title
        latest.summary = payload.summary
        latest.body_json = body_dict
        latest.content_hash = content_hash
        latest.ai_assisted = payload.ai_assisted
        latest.medical_review_status = "PENDING"
        latest.translation_review_status = translation_req
        latest.next_review_due = payload.next_review_due
        version = latest
    else:
        next_num = (latest.version_number + 1) if latest is not None else 1
        version = KnowledgeVersion(
            article_id=article.id,
            language_code=payload.language_code,
            version_number=next_num,
            title=payload.title,
            summary=payload.summary,
            body_json=body_dict,
            status="DRAFT",
            is_current_published=False,
            medical_review_status="PENDING",
            translation_review_status=translation_req,
            author_id=actor.id,
            ai_assisted=payload.ai_assisted,
            content_hash=content_hash,
            next_review_due=payload.next_review_due,
        )
        db.add(version)

    translation = db.scalar(
        select(KnowledgeTranslation).where(
            KnowledgeTranslation.article_id == article.id,
            KnowledgeTranslation.language_code == payload.language_code,
        )
    )
    if translation is None:
        db.add(
            KnowledgeTranslation(
                article_id=article.id,
                language_code=payload.language_code,
                title=payload.title,
                summary=payload.summary,
            )
        )
    else:
        translation.title = payload.title
        translation.summary = payload.summary

    db.commit()
    db.refresh(version)
    return _to_article_detail(version)


def submit_version_for_review(
    db: Session,
    actor: AuthenticatedUser,
    article_id: UUID,
    version_id: UUID | None = None,
) -> ArticleVersionResponse:
    """DRAFT -> UNDER_REVIEW တင်သွင်းခြင်း (FR-KH-013)။"""
    if not actor.has_permission(PERM_CONTENT_AUTHOR):
        raise AppError(status_code=403, code="FORBIDDEN_CONTENT_AUTHOR", message="CONTENT_AUTHOR permission လိုအပ်ပါသည်။")

    if version_id is not None:
        version = db.get(KnowledgeVersion, version_id)
    else:
        version = db.scalar(
            select(KnowledgeVersion)
            .where(KnowledgeVersion.article_id == article_id)
            .order_by(KnowledgeVersion.created_at.desc())
        )
    if version is None or version.article_id != article_id:
        raise AppError(status_code=404, code="VERSION_NOT_FOUND", message="Article version မတွေ့ရှိပါ။")
    if version.status != "DRAFT":
        raise AppError(status_code=409, code="INVALID_STATUS", message="DRAFT status မှသာ Review တင်နိုင်ပါသည်။")

    version.status = "UNDER_REVIEW"
    db.commit()
    db.refresh(version)
    return ArticleVersionResponse.model_validate(version)


def review_article_version(
    db: Session,
    actor: AuthenticatedUser,
    article_id: UUID,
    payload: KnowledgeReviewRequest,
) -> ArticleVersionResponse:
    """Medical & Myanmar Translation Review (Self-Approval Blocked - FR-KH-014, 015, TC-014)။"""
    if not actor.has_permission(PERM_CONTENT_REVIEW):
        raise AppError(
            status_code=403,
            code="FORBIDDEN_CONTENT_REVIEW",
            message="CONTENT_REVIEW permission လိုအပ်ပါသည်။",
        )

    version = db.get(KnowledgeVersion, payload.version_id)
    if version is None or version.article_id != article_id:
        raise AppError(status_code=404, code="VERSION_NOT_FOUND", message="Version မတွေ့ရှိပါ။")

    if version.author_id == actor.id:
        raise AppError(
            status_code=403,
            code="SELF_APPROVAL_FORBIDDEN",
            message="မိမိကိုယ်တိုင် ရေးသားထားသော ဆောင်းပါးကို ကိုယ်တိုင် Approve မပြုလုပ်နိုင်ပါ (FR-KH-014)။",
        )

    if version.status != "UNDER_REVIEW":
        raise AppError(
            status_code=409,
            code="NOT_UNDER_REVIEW",
            message="UNDER_REVIEW အဆင့်ရောက်မှသာ Review ဆုံးဖြတ်နိုင်ပါသည်။",
        )

    db.add(
        KnowledgeReview(
            version_id=version.id,
            reviewer_id=actor.id,
            review_type=payload.review_type,
            decision=payload.decision,
            comments=payload.comments,
        )
    )

    if payload.decision == "REJECTED":
        if payload.review_type == "MEDICAL":
            version.medical_review_status = "REJECTED"
        else:
            version.translation_review_status = "REJECTED"
        version.status = "DRAFT"
    else:
        if payload.review_type == "MEDICAL":
            version.medical_review_status = "APPROVED"
        else:
            version.translation_review_status = "APPROVED"

        translation_ok = (
            version.language_code != "my"
            or version.translation_review_status == "APPROVED"
        )
        if version.medical_review_status == "APPROVED" and translation_ok:
            version.status = "APPROVED"
            version.last_reviewed_at = datetime.now(UTC)

    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="KNOWLEDGE_REVIEWED",
        entity_type="KNOWLEDGE_VERSION",
        entity_id=version.id,
        before_after={
            "review_type": payload.review_type,
            "decision": payload.decision,
            "new_status": version.status,
        },
    )
    db.commit()
    db.refresh(version)
    return ArticleVersionResponse.model_validate(version)


def publish_article_version(
    db: Session,
    actor: AuthenticatedUser,
    article_id: UUID,
    payload: KnowledgePublishRequest,
) -> ArticleDetailResponse:
    """Publisher မှ Review, License, Attribution စစ်ဆေးပြီး PUBLISHED ထုတ်ပြန်ခြင်း (FR-KH-012, 015, TC-014)။"""
    if not actor.has_permission(PERM_CONTENT_PUBLISH):
        raise AppError(
            status_code=403,
            code="FORBIDDEN_CONTENT_PUBLISH",
            message="CONTENT_PUBLISH permission လိုအပ်ပါသည်။",
        )

    version = db.get(KnowledgeVersion, payload.version_id)
    if version is None or version.article_id != article_id:
        raise AppError(status_code=404, code="VERSION_NOT_FOUND", message="Version မတွေ့ရှိပါ။")

    if version.status != "APPROVED" or version.medical_review_status != "APPROVED":
        raise AppError(
            status_code=422,
            code="UNREVIEWED_ARTICLE",
            message="Medical review နှင့် Approval မပြီးမြောက်သေးဘဲ Publish မလုပ်နိုင်ပါ (TC-014)။",
        )
    if version.language_code == "my" and version.translation_review_status != "APPROVED":
        raise AppError(
            status_code=422,
            code="MYANMAR_TRANSLATION_UNREVIEWED",
            message="မြန်မာဘာသာ Translation review မပြီးဘဲ Publish မလုပ်နိုင်ပါ (FR-KH-015)။",
        )

    src = version.article.source
    if (
        src.reuse_status != "APPROVED"
        or not src.license_code.strip()
        or not src.attribution_text.strip()
    ):
        raise AppError(
            status_code=422,
            code="MISSING_LICENSE_OR_ATTRIBUTION",
            message="Source License/Attribution/Reuse rights မပြည့်စုံသဖြင့် Publish ပိတ်ပင်ထားပါသည် (FR-KH-012)။",
        )

    # ယခင် Publish ဖြစ်နေသော Version ကို unset ပြုလုပ်ခြင်း (EN/MY သီးခြား Partial Unique Index)
    prior_published = db.scalars(
        select(KnowledgeVersion).where(
            KnowledgeVersion.article_id == article_id,
            KnowledgeVersion.language_code == version.language_code,
            KnowledgeVersion.is_current_published.is_(True),
            KnowledgeVersion.id != version.id,
        )
    ).all()
    for prior in prior_published:
        prior.is_current_published = False
        for ch in prior.chunks:
            ch.is_active = False

    now = datetime.now(UTC)
    version.status = "PUBLISHED"
    version.is_current_published = True
    version.published_at = now
    version.withdrawn_at = None
    version.next_review_due = (
        payload.next_review_due
        or version.next_review_due
        or (now.date() + timedelta(days=365))
    )

    # Search နှင့် Hybrid RAG Chunks + Embeddings တည်ဆောက်ခြင်း
    version.chunks.clear()
    db.flush()
    embedder = get_embedding_provider()
    chunk_texts = _build_chunks_from_body(version.title, version.summary, version.body_json)
    is_pg = db.bind is not None and db.bind.dialect.name == "postgresql"

    for idx, c_text in enumerate(chunk_texts):
        vec = embedder.embed_text(c_text)
        ch = KnowledgeChunk(
            version_id=version.id,
            chunk_index=idx,
            chunk_text=c_text,
            embedding=vec,
            is_active=True,
        )
        db.add(ch)
        db.flush()
        if is_pg:
            db.execute(
                text(
                    "UPDATE knowledge_chunks SET fts_vector = to_tsvector('simple', :txt) WHERE id = :cid"
                ),
                {"txt": c_text, "cid": str(ch.id)},
            )

    db.add(
        KnowledgeSyncEvent(
            article_id=article_id,
            version_id=version.id,
            language_code=version.language_code,
            event_type="PUBLISHED",
        )
    )
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="KNOWLEDGE_PUBLISHED",
        entity_type="KNOWLEDGE_VERSION",
        entity_id=version.id,
        before_after={"version": version.version_number, "lang": version.language_code},
    )
    db.commit()
    db.refresh(version)
    return _to_article_detail(version)


def withdraw_article(
    db: Session,
    actor: AuthenticatedUser,
    article_id: UUID,
    payload: KnowledgeWithdrawRequest,
) -> dict[str, Any]:
    """Published ဆောင်းပါးကို Withdraw လုပ်ပြီး RAG Index မှ ချက်ချင်း (<60s) ဖယ်ရှားခြင်း (FR-KH-018, TC-013)။"""
    if not (actor.has_role(ROLE_ADMIN) or actor.has_permission(PERM_CONTENT_PUBLISH)):
        raise AppError(
            status_code=403,
            code="FORBIDDEN_WITHDRAW",
            message="CONTENT_PUBLISH သို့မဟုတ် ADMIN များသာ Withdraw လုပ်နိုင်ပါသည်။",
        )

    stmt = select(KnowledgeVersion).where(KnowledgeVersion.article_id == article_id)
    if payload.version_id is not None:
        stmt = stmt.where(KnowledgeVersion.id == payload.version_id)
    else:
        stmt = stmt.where(KnowledgeVersion.is_current_published.is_(True))

    targets = db.scalars(stmt).all()
    if not targets:
        raise AppError(status_code=404, code="VERSION_NOT_FOUND", message="Withdraw လုပ်ရန် Version မတွေ့ရှိပါ။")

    now = datetime.now(UTC)
    withdrawn_ids: list[str] = []
    for version in targets:
        version.status = "WITHDRAWN"
        version.is_current_published = False
        version.withdrawn_at = now
        version.withdrawal_reason = payload.reason
        for ch in version.chunks:
            ch.is_active = False
        db.add(
            KnowledgeSyncEvent(
                article_id=article_id,
                version_id=version.id,
                language_code=version.language_code,
                event_type="WITHDRAWN",
            )
        )
        withdrawn_ids.append(str(version.id))
        record_audit_log(
            db=db,
            actor_id=actor.id,
            action="KNOWLEDGE_WITHDRAWN",
            entity_type="KNOWLEDGE_VERSION",
            entity_id=version.id,
            before_after={"reason": payload.reason},
        )

    db.commit()
    return {"status": "withdrawn", "version_ids": withdrawn_ids}


def expire_overdue_articles(db: Session) -> int:
    """Daily Worker: next_review_due ကျော်လွန်သော ဆောင်းပါးများကို EXPIRED Flag ပြခြင်း (FR-KH-017)။"""
    today = date.today()
    overdue = db.scalars(
        select(KnowledgeVersion).where(
            KnowledgeVersion.status == "PUBLISHED",
            KnowledgeVersion.is_current_published.is_(True),
            KnowledgeVersion.next_review_due < today,
        )
    ).all()
    for ver in overdue:
        ver.status = "EXPIRED"
        ver.is_current_published = False
        for ch in ver.chunks:
            ch.is_active = False
        db.add(
            KnowledgeSyncEvent(
                article_id=ver.article_id,
                version_id=ver.id,
                language_code=ver.language_code,
                event_type="EXPIRED",
            )
        )
    if overdue:
        db.commit()
    return len(overdue)


def list_published_articles(
    db: Session,
    category_slug: str | None = None,
    language_code: str | None = None,
) -> list[ArticleDetailResponse]:
    """Approved & PUBLISHED ဆောင်းပါးများကို Browse လုပ်ခြင်း (FR-KH-021)။"""
    stmt = (
        select(KnowledgeVersion)
        .join(KnowledgeArticle, KnowledgeArticle.id == KnowledgeVersion.article_id)
        .join(KnowledgeCategory, KnowledgeCategory.id == KnowledgeArticle.category_id)
        .where(
            KnowledgeVersion.status == "PUBLISHED",
            KnowledgeVersion.is_current_published.is_(True),
            KnowledgeVersion.withdrawn_at.is_(None),
        )
    )
    if category_slug:
        stmt = stmt.where(KnowledgeCategory.slug == category_slug)
    if language_code:
        stmt = stmt.where(KnowledgeVersion.language_code == language_code)

    rows = db.scalars(stmt.order_by(KnowledgeVersion.published_at.desc())).all()
    return [_to_article_detail(v) for v in rows]


def get_published_article_detail(
    db: Session,
    article_id: UUID,
    language_code: str | None = None,
) -> ArticleDetailResponse:
    """Published Article Details နှင့် Source Attribution ကြည့်ရှုခြင်း (FR-KH-023)။"""
    stmt = select(KnowledgeVersion).where(
        KnowledgeVersion.article_id == article_id,
        KnowledgeVersion.status == "PUBLISHED",
        KnowledgeVersion.is_current_published.is_(True),
        KnowledgeVersion.withdrawn_at.is_(None),
    )
    if language_code:
        stmt = stmt.where(KnowledgeVersion.language_code == language_code)
    version = db.scalar(stmt.order_by(KnowledgeVersion.published_at.desc()))
    if version is None:
        raise AppError(
            status_code=404,
            code="ARTICLE_NOT_FOUND",
            message="Published ဆောင်းပါး မတွေ့ရှိပါ (သို့မဟုတ် Withdraw ပြုလုပ်ထားပြီး ဖြစ်နိုင်ပါသည်)။",
        )
    return _to_article_detail(version)


def search_published_articles(
    db: Session,
    q: str,
    lang: str | None = None,
) -> list[ArticleDetailResponse]:
    """EN/MY Unicode NFC Normalized Full-Text Search (FR-KH-022, TC-018)။"""
    norm_q = unicodedata.normalize("NFC", q).strip()
    if not norm_q:
        return list_published_articles(db, language_code=lang)

    stmt = (
        select(KnowledgeVersion)
        .join(KnowledgeArticle, KnowledgeArticle.id == KnowledgeVersion.article_id)
        .join(KnowledgeCategory, KnowledgeCategory.id == KnowledgeArticle.category_id)
        .outerjoin(KnowledgeArticleTag, KnowledgeArticleTag.article_id == KnowledgeArticle.id)
        .outerjoin(KnowledgeTag, KnowledgeTag.id == KnowledgeArticleTag.tag_id)
        .where(
            KnowledgeVersion.status == "PUBLISHED",
            KnowledgeVersion.is_current_published.is_(True),
            KnowledgeVersion.withdrawn_at.is_(None),
        )
    )
    if lang:
        stmt = stmt.where(KnowledgeVersion.language_code == lang)

    pattern = f"%{norm_q}%"
    stmt = stmt.where(
        or_(
            KnowledgeVersion.title.ilike(pattern),
            KnowledgeVersion.summary.ilike(pattern),
            KnowledgeCategory.name_en.ilike(pattern),
            KnowledgeCategory.name_my.ilike(pattern),
            KnowledgeTag.name.ilike(pattern),
            KnowledgeVersion.chunks.any(
                KnowledgeChunk.is_active.is_(True)
                & KnowledgeChunk.chunk_text.ilike(pattern)
            ),
        )
    ).distinct()

    rows = db.scalars(stmt.limit(50)).all()
    return [_to_article_detail(v) for v in rows]


def get_knowledge_sync_manifest(
    db: Session,
    language_code: str | None = None,
) -> KnowledgeSyncManifestResponse:
    """Offline Sync Manifest Endpoint (FR-KH-027, Section 3.3.4)။"""
    latest_seq = db.scalar(select(func.max(KnowledgeSyncEvent.knowledge_change_seq))) or 0
    stmt = select(KnowledgeVersion).where(
        KnowledgeVersion.status == "PUBLISHED",
        KnowledgeVersion.is_current_published.is_(True),
        KnowledgeVersion.withdrawn_at.is_(None),
    )
    if language_code:
        stmt = stmt.where(KnowledgeVersion.language_code == language_code)

    versions = db.scalars(stmt.order_by(KnowledgeVersion.published_at.desc())).all()
    return KnowledgeSyncManifestResponse(
        latest_knowledge_seq=int(latest_seq),
        offline_cap_mb=settings.knowledge_offline_cap_mb,
        items=[
            KnowledgeSyncManifestItem(
                article_id=v.article_id,
                version_id=v.id,
                language_code=v.language_code,
                version_number=v.version_number,
                title=v.title,
                content_hash=v.content_hash,
                status=v.status,
                published_at=v.published_at,
                last_reviewed_at=v.last_reviewed_at,
            )
            for v in versions
        ],
    )


def get_knowledge_sync_delta(
    db: Session,
    cursor: int = 0,
    limit: int = 100,
) -> KnowledgeSyncDeltaResponse:
    """Monotonic `knowledge_change_seq` Delta Feed (Updates + Withdrawals)။"""
    rows = db.scalars(
        select(KnowledgeSyncEvent)
        .where(KnowledgeSyncEvent.knowledge_change_seq > cursor)
        .order_by(KnowledgeSyncEvent.knowledge_change_seq.asc())
        .limit(limit + 1)
    ).all()
    has_more = len(rows) > limit
    batch = rows[:limit]
    next_cursor = batch[-1].knowledge_change_seq if batch else cursor

    events: list[KnowledgeSyncDeltaItem] = []
    for ev in batch:
        detail: ArticleDetailResponse | None = None
        if ev.event_type in ("PUBLISHED", "UPDATED"):
            ver = db.get(KnowledgeVersion, ev.version_id)
            if (
                ver is not None
                and ver.is_current_published
                and ver.status == "PUBLISHED"
                and ver.withdrawn_at is None
            ):
                detail = _to_article_detail(ver)
        events.append(
            KnowledgeSyncDeltaItem(
                knowledge_change_seq=ev.knowledge_change_seq,
                article_id=ev.article_id,
                version_id=ev.version_id,
                language_code=ev.language_code,
                event_type=ev.event_type,
                created_at=ev.created_at,
                article_detail=detail,
            )
        )

    return KnowledgeSyncDeltaResponse(
        next_cursor=next_cursor,
        has_more=has_more,
        events=events,
    )


def create_knowledge_pack(
    db: Session,
    actor: AuthenticatedUser,
    payload: KnowledgePackCreateRequest,
) -> PackSummaryResponse:
    """Offline Pack Bundle ဖန်တီးခြင်း (SHA-256 Checksum & 150MB Cap စစ်ဆေးသည် - FR-KH-027)။"""
    if not (actor.has_role(ROLE_ADMIN) or actor.has_permission(PERM_CONTENT_PUBLISH)):
        raise AppError(status_code=403, code="FORBIDDEN", message="Pack ဖန်တီးခွင့်မရှိပါ။")

    unique_version_ids = list(dict.fromkeys(payload.version_ids))
    versions = list(
        db.scalars(
            select(KnowledgeVersion).where(
                KnowledgeVersion.id.in_(unique_version_ids),
                KnowledgeVersion.status == "PUBLISHED",
                KnowledgeVersion.is_current_published.is_(True),
                KnowledgeVersion.withdrawn_at.is_(None),
            )
        ).all()
    )
    if len(versions) != len(unique_version_ids):
        raise AppError(
            status_code=422,
            code="UNPUBLISHED_VERSION_IN_PACK",
            message="PUBLISHED ဖြစ်ပြီး Withdraw မလုပ်ထားသော Version များကိုသာ Pack ထဲထည့်နိုင်ပါသည်။",
        )

    serialized = _serialize_pack_payload(versions)
    size_bytes = len(serialized)
    max_bytes = settings.knowledge_offline_cap_mb * 1024 * 1024
    if size_bytes > max_bytes:
        raise AppError(
            status_code=422,
            code="OFFLINE_PACK_SIZE_EXCEEDED",
            message=f"Offline pack size သည် {settings.knowledge_offline_cap_mb} MB ထက် ကျော်လွန်နေပါသည်။",
        )

    pack_hash = hashlib.sha256(serialized).hexdigest()
    pack = KnowledgePack(
        name=payload.name,
        description=payload.description,
        language_code=payload.language_code,
        content_hash=pack_hash,
        size_bytes=size_bytes,
        version_tag=payload.version_tag,
    )
    db.add(pack)
    db.flush()
    for v in versions:
        db.add(KnowledgePackVersion(pack_id=pack.id, version_id=v.id))
    db.commit()
    db.refresh(pack)
    return PackSummaryResponse.model_validate(pack)


def list_knowledge_packs(db: Session) -> list[PackSummaryResponse]:
    rows = db.scalars(
        select(KnowledgePack).where(KnowledgePack.is_active.is_(True)).order_by(KnowledgePack.created_at.desc())
    ).all()
    return [PackSummaryResponse.model_validate(p) for p in rows]


def download_knowledge_pack(db: Session, pack_id: UUID) -> PackDownloadResponse:
    """Offline Pack ဒေါင်းလုဒ်ဆွဲခြင်း (Withdrawn versions များကို အလိုအလျောက် ဖယ်ရှားပေးသည် - FR-KH-027)။"""
    pack = db.get(KnowledgePack, pack_id)
    if pack is None or not pack.is_active:
        raise AppError(status_code=404, code="PACK_NOT_FOUND", message="Offline pack မတွေ့ရှိပါ။")

    version_ids = [pv.version_id for pv in pack.pack_versions]
    versions = db.scalars(
        select(KnowledgeVersion).where(
            KnowledgeVersion.id.in_(version_ids),
            KnowledgeVersion.status == "PUBLISHED",
            KnowledgeVersion.is_current_published.is_(True),
            KnowledgeVersion.withdrawn_at.is_(None),
        )
    ).all()
    return PackDownloadResponse(
        pack=PackSummaryResponse.model_validate(pack),
        articles=[_to_article_detail(v) for v in versions],
    )


def add_bookmark(
    db: Session,
    actor: AuthenticatedUser,
    article_id: UUID,
) -> dict[str, str]:
    article = db.get(KnowledgeArticle, article_id)
    if article is None:
        raise AppError(status_code=404, code="ARTICLE_NOT_FOUND", message="ဆောင်းပါးမတွေ့ရှိပါ။")
    existing = db.get(PatientBookmark, (actor.id, article_id))
    if existing is None:
        db.add(PatientBookmark(user_id=actor.id, article_id=article_id))
        db.commit()
    return {"status": "bookmarked", "article_id": str(article_id)}


def list_bookmarks(db: Session, actor: AuthenticatedUser) -> list[ArticleDetailResponse]:
    rows = db.scalars(
        select(KnowledgeVersion)
        .join(KnowledgeArticle, KnowledgeArticle.id == KnowledgeVersion.article_id)
        .join(PatientBookmark, PatientBookmark.article_id == KnowledgeArticle.id)
        .where(
            PatientBookmark.user_id == actor.id,
            KnowledgeVersion.status == "PUBLISHED",
            KnowledgeVersion.is_current_published.is_(True),
            KnowledgeVersion.withdrawn_at.is_(None),
        )
    ).all()
    return [_to_article_detail(v) for v in rows]


def remove_bookmark(
    db: Session,
    actor: AuthenticatedUser,
    article_id: UUID,
) -> dict[str, str]:
    existing = db.get(PatientBookmark, (actor.id, article_id))
    if existing is not None:
        db.delete(existing)
        db.commit()
    return {"status": "removed", "article_id": str(article_id)}


def upsert_reading_history(
    db: Session,
    actor: AuthenticatedUser,
    article_id: UUID,
) -> dict[str, str]:
    existing = db.scalar(
        select(KnowledgeReadingHistory).where(
            KnowledgeReadingHistory.user_id == actor.id,
            KnowledgeReadingHistory.article_id == article_id,
        )
    )
    now = datetime.now(UTC)
    if existing is None:
        db.add(KnowledgeReadingHistory(user_id=actor.id, article_id=article_id, last_read_at=now))
    else:
        existing.last_read_at = now
    db.commit()
    return {"status": "recorded", "article_id": str(article_id)}


def submit_feedback(
    db: Session,
    actor: AuthenticatedUser,
    payload: KnowledgeFeedbackRequest,
) -> dict[str, str]:
    """စိစစ်မထားသော Feedback ကို Official guidance အဖြစ် မထုတ်ပြန်ဘဲ OPEN queue တွင်သာ သိမ်းဆည်းခြင်း (FR-KH-020, 026)။"""
    version = db.get(KnowledgeVersion, payload.version_id)
    if version is None:
        raise AppError(status_code=404, code="VERSION_NOT_FOUND", message="Version မတွေ့ရှိပါ။")
    fb = KnowledgeFeedback(
        user_id=actor.id,
        version_id=version.id,
        language_code=payload.language_code,
        message=payload.message,
        status="OPEN",
    )
    db.add(fb)
    db.commit()
    return {"status": "received", "feedback_id": str(fb.id)}


# Section 11.1 Recommended Thesis MVP: Bilingual Verified Articles (16 Articles = 8 Categories x EN/MY)
THESIS_MVP_ARTICLES: list[dict[str, str]] = [
    {
        "category_slug": "diseases-conditions",
        "slug": "mild-fever-hydration-care",
        "title_en": "Fever and Hydration Self-Care",
        "summary_en": "General primary-care education on mild fever hydration, rest, and temperature monitoring.",
        "overview_en": "For mild fever, drink clean water or oral rehydration fluids regularly, rest in a cool ventilated room, and check temperature every 4 to 6 hours.",
        "title_my": "အဖျားတက်ခြင်းနှင့် ရေဓာတ်ထိန်းသိမ်းစောင့်ရှောက်မှု",
        "summary_my": "သာမန်အဖျားတက်ချိန်တွင် ရေဓာတ်ဖြည့်တင်းခြင်း၊ အနားယူခြင်းနှင့် ကိုယ်အပူချိန်စောင့်ကြည့်ခြင်း ပညာပေး။",
        "overview_my": "အဖျားတက်ပါက ရေသန့် သို့မဟုတ် ဓာတ်ဆားရည်များများသောက်ပါ။ လေဝင်လေထွက်ကောင်းသောအခန်းတွင် အနားယူပြီး ၄ နာရီမှ ၆ နာရီတစ်ကြိမ် အပူချိန်တိုင်းပါ။",
    },
    {
        "category_slug": "diseases-conditions",
        "slug": "hypertension-blood-pressure-lifestyle",
        "title_en": "Understanding High Blood Pressure (Hypertension)",
        "summary_en": "Educational guide on salt reduction, home blood pressure monitoring, and routine clinic checkups.",
        "overview_en": "Managing hypertension includes lowering daily dietary salt, walking briskly 30 minutes most days, limiting alcohol, and attending scheduled blood pressure reviews.",
        "title_my": "သွေးတိုးရောဂါဆိုင်ရာ အခြေခံကျန်းမာရေးပညာပေး",
        "summary_my": "ဆားလျှော့စားခြင်း၊ အိမ်တွင် သွေးပေါင်ချိန်တိုင်းတာခြင်းနှင့် ပုံမှန်ဆေးခန်းပြသခြင်း လမ်းညွှန်။",
        "overview_my": "သွေးတိုးရောဂါထိန်းသိမ်းရန် နေ့စဉ်အစားအစာတွင် ဆားနှင့်အငန်လျှော့စားပါ။ တစ်နေ့ မိနစ် ၃၀ ခန့် လမ်းလျှောက်ပြီး ဆရာဝန်ချိန်းဆိုသည့်အတိုင်း သွေးပေါင်ချိန်စစ်ဆေးပါ။",
    },
    {
        "category_slug": "symptoms-warning-signs",
        "slug": "cough-and-respiratory-warning-signs",
        "title_en": "Common Cough and Respiratory Warning Signs",
        "summary_en": "When a simple cough can be managed with rest versus when urgent medical evaluation is needed.",
        "overview_en": "Warm fluids and honey (for ages over 1 year) can soothe a mild throat cough. Seek care promptly if fever lasts over 3 days or breathing becomes rapid or labored.",
        "title_my": "ချောင်းဆိုးခြင်းနှင့် အသက်ရှူလမ်းကြောင်း သတိပြုဖွယ်လက္ခဏာများ",
        "summary_my": "သာမန်ချောင်းဆိုးခြင်းကို ဂရုစိုက်နည်းနှင့် ဆေးခန်းအမြန်ပြသရမည့် သတိပေးလက္ခဏာများ။",
        "overview_my": "ရေနွေးနှင့် အရည်များများသောက်ခြင်းက လည်ချောင်းယားယံမှုကို သက်သာစေပါသည်။ အဖျား ၃ ရက်ကျော်ခြင်း သို့မဟုတ် အသက်ရှူမြန်ခြင်းရှိပါက ဆေးခန်းအမြန်ပြသပါ။",
    },
    {
        "category_slug": "medicine-education",
        "slug": "safe-medicine-storage-and-labels",
        "title_en": "Reading Medicine Labels and Safe Home Storage",
        "summary_en": "How to check expiry dates, keep medicines dry and cool, and complete prescribed courses safely.",
        "overview_en": "Always check the medicine name, strength, expiry date, and pharmacist instructions before taking any dose. Store medicines out of children's reach away from heat and moisture.",
        "title_my": "ဆေးအညွှန်းဖတ်ရှုခြင်းနှင့် အိမ်တွင် ဆေးဝါးဘေးကင်းစွာသိမ်းဆည်းနည်း",
        "summary_my": "ဆေးသက်တမ်းစစ်ဆေးခြင်း၊ အေး၍ခြောက်သွေ့သောနေရာတွင် သိမ်းဆည်းခြင်းနှင့် ဆေးပတ်လည်အောင်သောက်သုံးခြင်း။",
        "overview_my": "ဆေးမသောက်မီ ဆေးအမည်၊ ပမာဏနှင့် သက်တမ်းကုန်ဆုံးရက်ကို အမြဲစစ်ဆေးပါ။ ဆေးဝါးများကို ကလေးများလက်လှမ်းမမီသော အေး၍ခြောက်သွေ့သည့်နေရာတွင် သိမ်းဆည်းပါ။",
    },
    {
        "category_slug": "first-aid-emergency",
        "slug": "minor-burn-and-wound-first-aid",
        "title_en": "First Aid for Minor Burns and Clean Wounds",
        "summary_en": "Immediate cool running water for minor burns and clean dressing hygiene for small cuts.",
        "overview_en": "Cool a minor thermal burn immediately under cool running water for 20 minutes; do not apply toothpaste, butter, or ice. Cover with a clean non-stick sterile dressing.",
        "title_my": "အပူလောင်ခြင်းနှင့် အသေးစားဒဏ်ရာ ရှေးဦးသူနာပြုနည်း",
        "summary_my": "အသေးစားအပူလောင်ပါက ရေအေးဖြင့်ဆေးကြောနည်းနှင့် ဒဏ်ရာသန့်ရှင်းစွာထားသိုနည်း။",
        "overview_my": "အသေးစားအပူလောင်ပါက သန့်ရှင်းသော ရေအေးအောက်တွင် မိနစ် ၂၀ ခန့် ချက်ချင်းဆေးချပါ။ သွားတိုက်ဆေး သို့မဟုတ် ဆီမလိမ်းဘဲ ပိုးသန့်ပတ်တီးဖြင့် ဖုံးအုပ်ပါ။",
    },
    {
        "category_slug": "nutrition-lifestyle",
        "slug": "balanced-diet-and-daily-hydration",
        "title_en": "Balanced Meals, Hydration, and Daily Activity",
        "summary_en": "Practical healthy plate habits, clean drinking water intake, and sleep hygiene for adults.",
        "overview_en": "Include vegetables, whole grains, and lean protein in daily meals, drink safe water throughout the day, and maintain 7 to 8 hours of consistent nightly sleep.",
        "title_my": "မျှတသောအာဟာရ၊ ရေဓာတ်နှင့် ကျန်းမာသောနေထိုင်မှုပုံစံ",
        "summary_my": "နေ့စဉ် အသီးအရွက်၊ ပရိုတင်းမျှတစွာစားသုံးခြင်း၊ ရေသန့်သောက်သုံးခြင်းနှင့် အိပ်စက်မှုပုံစံ။",
        "overview_my": "နေ့စဉ်အစားအစာတွင် ဟင်းသီးဟင်းရွက်၊ အသားဓာတ်နှင့် ကစီဓာတ်မျှတစွာ စားသုံးပါ။ တစ်နေ့တာ ရေသန့်လုံလောက်စွာသောက်ပြီး ညအိပ်ချိန် ၇ နာရီမှ ၈ နာရီ မှန်မှန်အိပ်စက်ပါ။",
    },
    {
        "category_slug": "preventive-healthcare",
        "slug": "handwashing-and-clean-water-prevention",
        "title_en": "Hand Hygiene and Safe Water Practices",
        "summary_en": "Preventing diarrhea and seasonal respiratory infections with soap handwashing and safe water.",
        "overview_en": "Wash hands with soap and clean water for at least 20 seconds before meals and after toilet use. Boil or filter drinking water to prevent waterborne stomach illnesses.",
        "title_my": "လက်ဆေးခြင်းနှင့် ရောဂါကာကွယ်ရေး တစ်ကိုယ်ရေသန့်ရှင်းမှု",
        "summary_my": "ဆပ်ပြာဖြင့် လက်ဆေးခြင်းနှင့် သောက်သုံးရေသန့်ရှင်းမှုဖြင့် ဝမ်းရောဂါနှင့် ကူးစက်ရောဂါကာကွယ်ခြင်း။",
        "overview_my": "အစာမစားမီနှင့် အိမ်သာတက်ပြီးတိုင်း ဆပ်ပြာနှင့် ရေသန့်ဖြင့် စက္ကန့် ၂၀ ကြာ လက်ဆေးပါ။ ရေကြောင့်ဖြစ်သော ဝမ်းရောဂါကာကွယ်ရန် သောက်ရေကို ကျိုချက်သောက်သုံးပါ။",
    },
    {
        "category_slug": "maternal-child-health",
        "slug": "antenatal-care-and-child-immunization",
        "title_en": "Antenatal Checkups and Childhood Immunization Awareness",
        "summary_en": "Routine maternal antenatal visits, iron-folate nutrition awareness, and child vaccine schedules.",
        "overview_en": "Regular antenatal clinic visits protect both mother and baby by monitoring blood pressure and fetal growth. Keep every child's immunization card updated on schedule.",
        "title_my": "ကိုယ်ဝန်ဆောင်စောင့်ရှောက်မှုနှင့် ကလေးကာကွယ်ဆေးပညာပေး",
        "summary_my": "ပုံမှန်ကိုယ်ဝန်ဆောင်စစ်ဆေးမှုနှင့် ကလေးကာကွယ်ဆေးထိုးနှံမှု အချိန်ဇယားအသိပညာ။",
        "overview_my": "ကိုယ်ဝန်ဆောင်မိခင်များ ပုံမှန်ဆေးခန်းပြသစစ်ဆေးခြင်းဖြင့် မိခင်နှင့်ကလေး ကျန်းမာရေးကို ကာကွယ်နိုင်ပါသည်။ ကလေးကာကွယ်ဆေးမှတ်တမ်းအတိုင်း အချိန်မှန်ထိုးနှံပါ။",
    },
    {
        "category_slug": "mental-health-wellbeing",
        "slug": "stress-management-and-mental-wellbeing",
        "title_en": "Managing Daily Stress and Seeking Support",
        "summary_en": "Healthy coping strategies for stress and anxiety, plus guidance on reaching out to clinicians.",
        "overview_en": "Slow breathing exercises, social connection with trusted family, and limiting late-night screen time support mental well-being. Speak with a healthcare clinician if distress persists.",
        "title_my": "စိတ်ဖိစီးမှုလျှော့ချခြင်းနှင့် စိတ်ကျန်းမာရေးစောင့်ရှောက်မှု",
        "summary_my": "နေ့စဉ်စိတ်ဖိစီးမှုကို ကျန်းမာစွာဖြေရှင်းနည်းနှင့် ကျွမ်းကျင်သူထံ အကူအညီရယူရန် လမ်းညွှန်။",
        "overview_my": "အသက်ပြင်းပြင်းရှူသွင်းရှူထုတ်လေ့ကျင့်ခန်း၊ မိသားစုနှင့် စကားပြောဆိုခြင်းနှင့် အိပ်ရေးဝအောင်အိပ်စက်ခြင်းက စိတ်ဖိစီးမှုကို သက်သာစေပါသည်။ စိတ်ပင်ပန်းမှုဆက်တိုက်ဖြစ်ပါက ဆရာဝန်နှင့် တိုင်ပင်ပါ။",
    },
    {
        "category_slug": "diseases-conditions",
        "slug": "type-2-diabetes-basics",
        "source_url": "https://medlineplus.gov/diabetes.html",
        "title_en": "Type 2 Diabetes: Basic Health Information",
        "summary_en": "What high blood glucose means, common risk factors, and why regular clinical follow-up matters.",
        "overview_en": "Diabetes occurs when blood glucose stays too high because the body does not make enough insulin or does not use it effectively. Type 2 diabetes is the most common form. Healthy eating, regular activity, weight management when appropriate, and clinician-guided monitoring can help reduce complications.",
        "title_my": "အမျိုးအစား ၂ ဆီးချိုရောဂါ အခြေခံကျန်းမာရေးပညာပေး",
        "summary_my": "သွေးတွင်းသကြားဓာတ်မြင့်ခြင်း၊ ဖြစ်နိုင်ခြေများနှင့် ပုံမှန်ဆေးခန်းပြသရန် အရေးကြီးမှု။",
        "overview_my": "ဆီးချိုရောဂါသည် အင်ဆူလင်မလုံလောက်ခြင်း သို့မဟုတ် ခန္ဓာကိုယ်က အင်ဆူလင်ကို ထိရောက်စွာအသုံးမပြုနိုင်ခြင်းကြောင့် သွေးတွင်းသကြားဓာတ်မြင့်နေခြင်း ဖြစ်ပါသည်။ အမျိုးအစား ၂ ဆီးချိုရောဂါသည် အများဆုံးတွေ့ရသော အမျိုးအစားဖြစ်ပြီး အစားအစာမျှတစွာစားခြင်း၊ ပုံမှန်လှုပ်ရှားခြင်းနှင့် ဆရာဝန်ညွှန်ကြားချက်အတိုင်း စောင့်ကြည့်ခြင်းက ကူညီနိုင်ပါသည်။",
    },
    {
        "category_slug": "diseases-conditions",
        "slug": "asthma-basics-and-triggers",
        "source_url": "https://medlineplus.gov/asthma.html",
        "title_en": "Asthma: Symptoms, Triggers, and Safety",
        "summary_en": "Basic education about airway inflammation, common symptoms, triggers, and when breathing difficulty needs urgent care.",
        "overview_en": "Asthma is a long-term lung condition in which the airways can become inflamed and narrowed. Cough, wheezing, chest tightness, and shortness of breath may occur. Triggers vary and may include smoke, allergens, cold air, infections, or workplace irritants. Follow the clinician's asthma action plan and seek urgent help for severe or rapidly worsening breathing difficulty.",
        "title_my": "ပန်းနာရင်ကျပ်ရောဂါနှင့် ဖြစ်စေသောအရာများ",
        "summary_my": "အသက်ရှူလမ်းကြောင်းရောင်ရမ်းကျဉ်းမြောင်းခြင်း၊ လက္ခဏာများနှင့် အရေးပေါ်အကူအညီရယူရမည့်အချိန်။",
        "overview_my": "ပန်းနာရင်ကျပ်ရောဂါသည် အသက်ရှူလမ်းကြောင်း ရောင်ရမ်းကျဉ်းမြောင်းစေသော ရေရှည်အဆုတ်ရောဂါဖြစ်ပါသည်။ ချောင်းဆိုးခြင်း၊ အသက်ရှူသံမြည်ခြင်း၊ ရင်ဘတ်တင်းခြင်းနှင့် အသက်ရှူမဝခြင်း ဖြစ်နိုင်ပါသည်။ ဆေးလိပ်မီးခိုး၊ ဓာတ်မတည့်စေသောအရာများ၊ လေအေးနှင့် ကူးစက်ရောဂါများက ဖြစ်စေနိုင်ပြီး အသက်ရှူရခက်ခဲမှု မြန်ဆန်စွာပိုဆိုးလာပါက အရေးပေါ်အကူအညီရယူပါ။",
    },
    {
        "category_slug": "symptoms-warning-signs",
        "slug": "common-cold-and-respiratory-infection-basics",
        "source_url": "https://www.cdc.gov/common-cold/about/index.html",
        "title_en": "Common Cold and Respiratory Infection Basics",
        "summary_en": "Typical cold symptoms, expected course, spread, and warning signs for people at higher risk.",
        "overview_en": "A common cold is a viral upper-respiratory infection. Runny nose, congestion, sneezing, cough, sore throat, and mild body aches are common, and symptoms often peak during the first few days. Reduce spread with hand hygiene, covering coughs, and avoiding close contact when ill. Seek medical advice for breathing difficulty, severe illness, or higher-risk people with cold-like symptoms who may need testing for influenza or COVID-19.",
        "title_my": "အအေးမိခြင်းနှင့် အသက်ရှူလမ်းကြောင်းကူးစက်ရောဂါ အခြေခံပညာပေး",
        "summary_my": "အအေးမိခြင်း၏ ပုံမှန်လက္ခဏာများ၊ ကူးစက်ပုံနှင့် အန္တရာယ်မြင့်သူများအတွက် သတိပြုရန်အချက်များ။",
        "overview_my": "အအေးမိခြင်းသည် အသက်ရှူလမ်းကြောင်းအပေါ်ပိုင်းကို ထိခိုက်သော ဗိုင်းရပ်စ်ကူးစက်ရောဂါဖြစ်ပါသည်။ နှာရည်ယိုခြင်း၊ နှာပိတ်ခြင်း၊ နှာချေခြင်း၊ ချောင်းဆိုးခြင်းနှင့် လည်ချောင်းနာခြင်းများ ဖြစ်နိုင်ပြီး ပထမရက်များတွင် ပိုသိသာတတ်ပါသည်။ လက်ဆေးခြင်းနှင့် ချောင်းဆိုးချိန် ပါးစပ်နှာခေါင်းဖုံးခြင်းဖြင့် ကူးစက်မှုလျှော့ချပါ။ အသက်ရှူရခက်ခြင်း သို့မဟုတ် အခြေအနေပိုဆိုးခြင်းရှိပါက ဆေးဘက်ဆိုင်ရာအကူအညီရယူပါ။",
    },
    {
        "category_slug": "diseases-conditions",
        "slug": "diarrhea-and-dehydration-prevention",
        "source_url": "https://www.who.int/news-room/fact-sheets/detail/diarrhoeal-disease",
        "title_en": "Diarrhea, Rehydration, and Dehydration Warning Signs",
        "summary_en": "Safe-water prevention, oral rehydration, continued nutrition, and signs that require clinical care.",
        "overview_en": "Diarrhea is often caused by intestinal infections and can lead to dangerous dehydration. Use safe drinking water, sanitation, and handwashing to reduce risk. Oral rehydration solution can replace lost fluids and salts; continue appropriate nutrition and breastfeeding. Seek clinical care for blood in stool, persistent diarrhea, inability to drink, marked sleepiness, sunken eyes, or other dehydration signs.",
        "title_my": "ဝမ်းလျှောခြင်း၊ ရေဓာတ်ဖြည့်တင်းခြင်းနှင့် ရေဓာတ်ခမ်းခြောက်သတိပေးလက္ခဏာများ",
        "summary_my": "ရေသန့်၊ သန့်ရှင်းရေးနှင့် လက်ဆေးခြင်း၊ ဓာတ်ဆားရည်ဖြင့် ရေဓာတ်ဖြည့်ခြင်းနှင့် ဆေးခန်းပြသရမည့်အချက်များ။",
        "overview_my": "ဝမ်းလျှောခြင်းသည် အူလမ်းကြောင်းကူးစက်ရောဂါကြောင့် ဖြစ်တတ်ပြီး ရေဓာတ်ခမ်းခြောက်မှုကို ဖြစ်စေနိုင်ပါသည်။ ရေသန့်သောက်သုံးခြင်း၊ သန့်ရှင်းရေးနှင့် လက်ဆေးခြင်းဖြင့် ကာကွယ်နိုင်ပါသည်။ ဆုံးရှုံးသွားသော ရေနှင့်ဓာတ်ဆားများကို ဓာတ်ဆားရည်ဖြင့် ဖြည့်တင်းပြီး သင့်လျော်သောအာဟာရကို ဆက်လက်ပေးပါ။ ဝမ်းထဲသွေးပါခြင်း၊ ကြာရှည်ဝမ်းလျှောခြင်း၊ ရေမသောက်နိုင်ခြင်း၊ မျက်လုံးချိုင့်ခြင်း သို့မဟုတ် အလွန်ငိုက်မြည်းခြင်းရှိပါက ဆေးခန်းပြပါ။",
    },
    {
        "category_slug": "medicine-education",
        "slug": "safe-use-of-medicines-and-dailymed-labels",
        "source_url": "https://dailymed.nlm.nih.gov/dailymed/",
        "title_en": "Using Medicines Safely and Reading Official Labels",
        "summary_en": "Why patients should check the medicine name, strength, warnings, interactions, and directions with a clinician or pharmacist.",
        "overview_en": "Use medicines only as directed by a qualified clinician or pharmacist. Check the medicine name, strength, instructions, warnings, allergies, interactions, and expiry information on the official label. Do not share prescription medicines or change a dose without professional advice. DailyMed provides official labeling information, but a clinician or pharmacist should help interpret it for an individual patient.",
        "title_my": "ဆေးဝါးများကို ဘေးကင်းစွာအသုံးပြုခြင်းနှင့် တရားဝင်ဆေးအညွှန်းဖတ်ခြင်း",
        "summary_my": "ဆေးအမည်၊ အားအင်၊ သတိပေးချက်၊ ဆေးအချင်းချင်းအပြန်အလှန်သက်ရောက်မှုနှင့် သောက်သုံးနည်းကို စစ်ဆေးရန်။",
        "overview_my": "ဆေးဝါးများကို ကျန်းမာရေးကျွမ်းကျင်သူ သို့မဟုတ် ဆေးဝါးကျွမ်းကျင်သူ ညွှန်ကြားသည့်အတိုင်းသာ အသုံးပြုပါ။ တရားဝင်ဆေးအညွှန်းတွင် ဆေးအမည်၊ အားအင်၊ သောက်သုံးနည်း၊ သတိပေးချက်၊ ဓာတ်မတည့်မှုနှင့် ဆေးအချင်းချင်းသက်ရောက်မှုများကို စစ်ဆေးပါ။ ဆရာဝန်နှင့်မတိုင်ပင်ဘဲ ဆေးပမာဏမပြောင်းပါနှင့်၊ ဆေးညွှန်းဆေးကို အခြားသူနှင့် မမျှဝေပါနှင့်။",
    },
]


def seed_thesis_mvp_knowledge(db: Session) -> dict[str, int]:
    """Thesis MVP အတွက် စိစစ်ပြီး Bilingual EN/MY ဆောင်းပါးများနှင့် Offline Packs ထည့်သွင်းခြင်း (Section 11.1)။"""
    cats = {c.slug: c for c in ensure_categories_seeded(db)}
    src = db.scalar(
        select(KnowledgeSource).where(
            KnowledgeSource.organization == "WHO / Clinic Editorial Board"
        )
    )
    if src is None:
        src = KnowledgeSource(
            organization="WHO / Clinic Editorial Board",
            title="Primary Healthcare Bilingual Educational Library",
            source_url="https://www.who.int/health-topics",
            license_code="CC-BY-4.0",
            reuse_status="APPROVED",
            attribution_text="Adapted for patient education from WHO & MOH primary-care guidance (CC-BY-4.0).",
        )
        db.add(src)
        db.flush()

    # User-provided reference link. Keep this as link-only until its contents,
    # provenance, licensing, and medical review status have been verified.
    shared_chat_source = db.scalar(
        select(KnowledgeSource).where(
            KnowledgeSource.source_url
            == "https://chatgpt.com/s/t_6b13adccb4dc819190d7ce069697249a"
        )
    )
    if shared_chat_source is None:
        db.add(
            KnowledgeSource(
                organization="User-provided reference",
                title="Medical Knowledge Shared Chat",
                source_url="https://chatgpt.com/s/t_6b13adccb4dc819190d7ce069697249a",
                license_code="UNKNOWN",
                reuse_status="LINK_ONLY",
                attribution_text="User-provided shared chat link; verify content and licensing before reuse.",
            )
        )
        db.flush()

    for organization, title, source_url in EXTERNAL_MEDICAL_SOURCES:
        if db.scalar(
            select(KnowledgeSource).where(KnowledgeSource.source_url == source_url)
        ) is None:
            db.add(
                KnowledgeSource(
                    organization=organization,
                    title=title,
                    source_url=source_url,
                    license_code="VERIFY",
                    reuse_status="LINK_ONLY",
                    attribution_text=(
                        "External medical reference link. Verify licensing, content, and medical review "
                        "status before adapting into clinic education articles."
                    ),
                )
            )
    db.flush()
    source_by_url = {
        source.source_url: source
        for source in db.scalars(select(KnowledgeSource)).all()
        if source.source_url
    }

    embedder = get_embedding_provider()
    is_pg = db.bind is not None and db.bind.dialect.name == "postgresql"
    now = datetime.now(UTC)
    created_versions = 0
    en_versions: list[KnowledgeVersion] = []
    my_versions: list[KnowledgeVersion] = []

    for item in THESIS_MVP_ARTICLES:
        item_source_url = item.get("source_url")
        article_source = source_by_url.get(item_source_url, src) if item_source_url else src
        if article_source is src and item_source_url:
            article_source = next(
                (
                    source
                    for registered_url, source in source_by_url.items()
                    if item_source_url.startswith(registered_url)
                ),
                src,
            )
        art = db.scalar(
            select(KnowledgeArticle).where(KnowledgeArticle.slug == item["slug"])
        )
        if art is None:
            cat = cats[item["category_slug"]]
            art = KnowledgeArticle(
                category_id=cat.id,
                source_id=article_source.id,
                slug=item["slug"],
                ai_assisted=False,
            )
            db.add(art)
            db.flush()
        elif item.get("source_url"):
            art.source_id = article_source.id

        for lang in ("en", "my"):
            existing_ver = db.scalar(
                select(KnowledgeVersion).where(
                    KnowledgeVersion.article_id == art.id,
                    KnowledgeVersion.language_code == lang,
                    KnowledgeVersion.is_current_published.is_(True),
                )
            )
            if existing_ver is not None:
                (en_versions if lang == "en" else my_versions).append(existing_ver)
                continue

            title = item[f"title_{lang}"]
            summary = item[f"summary_{lang}"]
            body_dict = {
                "overview": item[f"overview_{lang}"],
                "when_to_seek_help": (
                    "Consult a doctor if symptoms worsen or do not improve."
                    if lang == "en"
                    else "လက္ခဏာများ ပိုဆိုးလာပါက သို့မဟုတ် မသက်သာပါက ဆရာဝန်နှင့် တိုင်ပင်ပါ။"
                ),
                "references": [
                    item.get("source_url", "https://www.who.int/health-topics")
                ],
            }
            c_hash = _compute_version_hash(title, summary, body_dict)
            ver = KnowledgeVersion(
                article_id=art.id,
                language_code=lang,
                version_number=1,
                title=title,
                summary=summary,
                body_json=body_dict,
                status="PUBLISHED",
                is_current_published=True,
                medical_review_status="APPROVED",
                translation_review_status="APPROVED" if lang == "my" else "NOT_REQUIRED",
                content_hash=c_hash,
                published_at=now,
                last_reviewed_at=now,
                next_review_due=now.date() + timedelta(days=365),
            )
            db.add(ver)
            db.flush()
            db.add(
                KnowledgeTranslation(
                    article_id=art.id,
                    language_code=lang,
                    title=title,
                    summary=summary,
                )
            )
            for idx, c_txt in enumerate(_build_chunks_from_body(title, summary, body_dict)):
                ch = KnowledgeChunk(
                    version_id=ver.id,
                    chunk_index=idx,
                    chunk_text=c_txt,
                    embedding=embedder.embed_text(c_txt),
                    is_active=True,
                )
                db.add(ch)
                db.flush()
                if is_pg:
                    db.execute(
                        text(
                            "UPDATE knowledge_chunks SET fts_vector = to_tsvector('simple', :txt) WHERE id = :cid"
                        ),
                        {"txt": c_txt, "cid": str(ch.id)},
                    )
            db.add(
                KnowledgeSyncEvent(
                    article_id=art.id,
                    version_id=ver.id,
                    language_code=lang,
                    event_type="PUBLISHED",
                )
            )
            created_versions += 1
            (en_versions if lang == "en" else my_versions).append(ver)

    for pack_name, lang, v_objs in [
        ("Primary Care Knowledge Pack (English)", "en", en_versions),
        ("အခြေခံကျန်းမာရေးပညာပေး Pack (မြန်မာ)", "my", my_versions),
    ]:
        if v_objs and db.scalar(select(KnowledgePack).where(KnowledgePack.name == pack_name)) is None:
            raw = _serialize_pack_payload(v_objs)
            pack = KnowledgePack(
                name=pack_name,
                description="Verified Primary Healthcare Offline Pack",
                language_code=lang,
                content_hash=hashlib.sha256(raw).hexdigest(),
                size_bytes=len(raw),
                version_tag="1.0.0",
            )
            db.add(pack)
            db.flush()
            for v_obj in v_objs:
                db.add(KnowledgePackVersion(pack_id=pack.id, version_id=v_obj.id))

    db.commit()
    return {"created_versions": created_versions, "total_mvp_articles": len(THESIS_MVP_ARTICLES)}

