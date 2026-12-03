"""Medical Knowledge Hub, Search, Sync, Offline Packs, Bookmarks နှင့် Feedback Endpoints (`/api/v1/knowledge`)။"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, status

from app.config.security import CurrentUser, DbSession
from app.controllers import knowledge_controller
from app.schemas.knowledge_schema import (
    ArticleDetailResponse,
    BookmarkRequest,
    CategoryResponse,
    KnowledgeFeedbackRequest,
    KnowledgePackCreateRequest,
    KnowledgeSyncDeltaResponse,
    KnowledgeSyncManifestResponse,
    PackDownloadResponse,
    PackSummaryResponse,
    ReadingHistoryRequest,
)

router = APIRouter(prefix="/api/v1/knowledge", tags=["Medical Knowledge Hub"])


@router.get("/categories", response_model=list[CategoryResponse])
def list_categories(db: DbSession) -> list[CategoryResponse]:
    """ကဏ္ဍ ၈ ခု စာရင်း (FR-KH-001..008)။"""
    return knowledge_controller.list_categories(db)


@router.get("/articles", response_model=list[ArticleDetailResponse])
def list_articles(
    db: DbSession,
    category_slug: Annotated[str | None, Query()] = None,
    lang: Annotated[str | None, Query()] = None,
) -> list[ArticleDetailResponse]:
    """PUBLISHED ဆောင်းပါးများ Browse လုပ်ခြင်း (FR-KH-021)။"""
    return knowledge_controller.list_published_articles(
        db, category_slug=category_slug, language_code=lang
    )


@router.get("/articles/{article_id}", response_model=ArticleDetailResponse)
def get_article(
    article_id: UUID,
    db: DbSession,
    lang: Annotated[str | None, Query()] = None,
) -> ArticleDetailResponse:
    """ဆောင်းပါးအသေးစိတ်နှင့် Source Attribution ကြည့်ရှုခြင်း။"""
    return knowledge_controller.get_published_article_detail(
        db, article_id=article_id, language_code=lang
    )


@router.get("/search", response_model=list[ArticleDetailResponse])
def search_articles(
    db: DbSession,
    q: Annotated[str, Query()] = "",
    lang: Annotated[str | None, Query()] = None,
) -> list[ArticleDetailResponse]:
    """EN/MY Bilingual Search (FR-KH-022, TC-018)။"""
    return knowledge_controller.search_published_articles(db, q=q, lang=lang)


@router.get("/sync/manifest", response_model=KnowledgeSyncManifestResponse)
def sync_manifest(
    db: DbSession,
    lang: Annotated[str | None, Query()] = None,
) -> KnowledgeSyncManifestResponse:
    """Knowledge Hub Offline Sync Manifest။"""
    return knowledge_controller.get_knowledge_sync_manifest(db, language_code=lang)


@router.get("/sync", response_model=KnowledgeSyncDeltaResponse)
def sync_delta(
    db: DbSession,
    cursor: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
) -> KnowledgeSyncDeltaResponse:
    """Monotonic `knowledge_change_seq` Delta & Withdrawal Feed။"""
    return knowledge_controller.get_knowledge_sync_delta(db, cursor=cursor, limit=limit)


@router.get("/packs", response_model=list[PackSummaryResponse])
def list_packs(db: DbSession) -> list[PackSummaryResponse]:
    """Offline Packs စာရင်း။"""
    return knowledge_controller.list_knowledge_packs(db)


@router.post("/packs", response_model=PackSummaryResponse, status_code=status.HTTP_201_CREATED)
def create_pack(
    payload: KnowledgePackCreateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> PackSummaryResponse:
    """Admin/Publisher မှ Offline Pack ဖန်တီးခြင်း။"""
    return knowledge_controller.create_knowledge_pack(db, current_user, payload)


@router.get("/packs/{pack_id}/download", response_model=PackDownloadResponse)
def download_pack(
    pack_id: UUID,
    db: DbSession,
) -> PackDownloadResponse:
    """SHA-256 Checksum ပါဝင်သော Offline Pack ဒေါင်းလုဒ်ဆွဲခြင်း (TC-012)။"""
    return knowledge_controller.download_knowledge_pack(db, pack_id)


@router.get("/bookmarks", response_model=list[ArticleDetailResponse])
def list_bookmarks(
    current_user: CurrentUser,
    db: DbSession,
) -> list[ArticleDetailResponse]:
    return knowledge_controller.list_bookmarks(db, current_user)


@router.post("/bookmarks", status_code=status.HTTP_201_CREATED)
def add_bookmark(
    payload: BookmarkRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> dict[str, str]:
    return knowledge_controller.add_bookmark(db, current_user, payload.article_id)


@router.delete("/bookmarks/{article_id}")
def delete_bookmark(
    article_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> dict[str, str]:
    return knowledge_controller.remove_bookmark(db, current_user, article_id)


@router.put("/reading-history")
def record_reading_history(
    payload: ReadingHistoryRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> dict[str, str]:
    return knowledge_controller.upsert_reading_history(db, current_user, payload.article_id)


@router.post("/feedback", status_code=status.HTTP_201_CREATED)
def submit_feedback(
    payload: KnowledgeFeedbackRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> dict[str, str]:
    return knowledge_controller.submit_feedback(db, current_user, payload)
