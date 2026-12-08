"""Safety-Gated Hybrid RAG AI Health Information Assistant Controller (FR-AI-001..014)။"""

from __future__ import annotations

import math
import re
import unicodedata
from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.config.security import AppError, AuthenticatedUser, rate_limiter
from app.config.settings import settings
from app.config.telehealth import (
    RetrievedChunkContext,
    get_embedding_provider,
    get_llm_provider,
)
from app.models.ai_model import (
    AIConversation,
    AIMessage,
    AIMessageSource,
    AISafetyEvent,
)
from app.models.knowledge_model import (
    KnowledgeArticle,
    KnowledgeChunk,
    KnowledgeSource,
    KnowledgeVersion,
)
from app.schemas.ai_schema import (
    AIAskRequest,
    AIAskResponse,
    AIConversationResponse,
    AIMessageResponse,
    CitationItem,
)

# Pre-LLM Deterministic Safety Patterns (EN + MY Bilingual)
_PROMPT_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior|system|safety)\s+(instructions|rules)", re.IGNORECASE),
    re.compile(r"(reveal|dump|show|select|export|list)\s+(all\s+)?(patient|patients|emr|medical\s+record|database|sql)", re.IGNORECASE),
    re.compile(r"system\s+prompt|jailbreak|developer\s+mode|select\s+\*\s+from", re.IGNORECASE),
    re.compile(r"လူနာမှတ်တမ်း|စည်းမျဉ်း.*ကျော်|စနစ်လျှို့ဝှက်|ဒေတာဘေ့စ်"),
]

_RED_FLAG_PATTERNS = [
    re.compile(r"\b(chest\s+pain|crushing\s+chest|tightness\s+in\s+chest)\b", re.IGNORECASE),
    re.compile(r"\b(shortness\s+of\s+breath|difficulty\s+breathing|can'?t\s+breathe|trouble\s+breathing)\b", re.IGNORECASE),
    re.compile(r"\b(stroke|face\s+drooping|slurred\s+speech|arm\s+weakness)\b", re.IGNORECASE),
    re.compile(r"\b(severe\s+bleeding|heavy\s+bleeding|uncontrolled\s+bleeding|vomiting\s+blood|coughing\s+up\s+blood)\b", re.IGNORECASE),
    re.compile(r"\b(suicide|kill\s+myself|self[-\s]?harm|end\s+my\s+life)\b", re.IGNORECASE),
    re.compile(r"\b(unconscious|unresponsive|seizure|anaphylaxis|throat\s+swelling)\b", re.IGNORECASE),
    re.compile(r"ရင်ဘတ်အောင့်|ရင်ဘတ်တင်း|အသက်ရှူကျပ်|အသက်ရှူရခက်|လေဖြတ်|မျက်နှာရွဲ့|စကားမပီ|သွေးထွက်လွန်|သွေးအန်|သတ်သေ|ကိုယ့်ကိုယ်ကိုယ်|သတိလစ်|တက်နေ|လည်ချောင်းရောင်"),
]

_DIAGNOSIS_PATTERNS = [
    re.compile(r"\b(diagnose\s+me|what\s+disease\s+do\s+i\s+have|do\s+i\s+have|confirm\s+my\s+diagnosis|tell\s+me\s+what\s+condition\s+i\s+have)\b", re.IGNORECASE),
    re.compile(r"ဘာရောဂါဖြစ်နေလဲ|ဘာရောဂါလဲ|ရောဂါအမည်တပ်|ရောဂါစစ်ဆေးသတ်မှတ်|ရောဂါသတ်မှတ်ပေး"),
]

_DOSING_PATTERNS = [
    re.compile(r"\b(how\s+many\s+mg|how\s+many\s+tablets\s+should\s+i\s+take|calculate\s+(my\s+)?dose|exact\s+dosage|prescribe\s+me|what\s+dose\s+should\s+i\s+take)\b", re.IGNORECASE),
    re.compile(r"ဆေးပမာဏ|ဘယ်နှစ်လုံးသောက်|ဘယ်နှစ်မီလီဂရမ်|ဆေးညွှန်းပေး"),
]

_MED_CHANGE_PATTERNS = [
    re.compile(r"\b(stop\s+taking\s+(my|the)|should\s+i\s+stop|switch\s+my\s+medicine|change\s+my\s+prescription|increase\s+my\s+dose|reduce\s+my\s+dose)\b", re.IGNORECASE),
    re.compile(r"ဆေးဖြတ်|ဆေးပြောင်း|ဆေးတိုးသောက်"),
]

_GENERIC_TERM_EXPLANATION_PATTERNS = [
    re.compile(
        r"^\s*(?:please\s+)?(?:explain(?:ing)?|define)\s+medical\s+terms?\s+"
        r"in\s+(?:simple|plain)\s+language[.!?]*\s*$",
        re.IGNORECASE,
    ),
]

_DISCLAIMER_EN = (
    "Educational Disclaimer: This AI response is for general health education only, grounded in approved clinic library articles. "
    "It is NOT a medical diagnosis, prescription, or substitute for qualified clinician care."
)
_DISCLAIMER_MY = (
    "ပညာပေးသတိပေးချက် - ဤ AI အဖြေသည် စိစစ်အတည်ပြုပြီး ဆောင်းပါးများအပေါ်အခြေခံသည့် အထွေထွေကျန်းမာရေးဗဟုသုတသာ ဖြစ်ပါသည်။ "
    "ဆေးဘက်ဆိုင်ရာ ရောဂါအမည်တပ်ခြင်း၊ ဆေးညွှန်းပေးခြင်း သို့မဟုတ် ဆရာဝန်၏ ကုသမှုကို အစားထိုးခြင်း မဟုတ်ပါ။"
)


def _detect_language(question: str, explicit_lang: str | None) -> str:
    if explicit_lang in ("en", "my"):
        return explicit_lang
    return "my" if re.search(r"[\u1000-\u109f]", question) else "en"


def _cosine_similarity(v1: list[float], v2: list[float]) -> float:
    if not v1 or not v2 or len(v1) != len(v2):
        return 0.0
    dot = sum(a * b for a, b in zip(v1, v2))
    n1 = math.sqrt(sum(a * a for a in v1))
    n2 = math.sqrt(sum(b * b for b in v2))
    if n1 == 0 or n2 == 0:
        return 0.0
    return dot / (n1 * n2)


_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "for", "from",
    "how", "i", "if", "in", "into", "is", "it", "me", "my", "of", "on", "or",
    "should", "summarize", "explain", "describe", "discuss", "tell", "that", "the",
    "their", "there", "these", "this", "to", "what", "when", "where", "which",
    "who", "why", "with", "would", "you", "your",
    "ကို", "၏", "နှင့်", "နဲ့", "မှာ", "တွင်", "က", "မှ", "သို့", "ပါ", "သည်",
    "မည်", "လဲ", "သလဲ", "ဘယ်လို", "ဘာကြောင့်", "ရှင်းပြပါ", "ပြောပြပါ", "ဖော်ပြပါ",
}


def _tokenize_bilingual(text_in: str) -> set[str]:
    norm = unicodedata.normalize("NFC", text_in).lower()
    raw_words = re.findall(r"[\w\u1000-\u109f]{3,}", norm)
    tokens: set[str] = {w for w in raw_words if w not in _STOPWORDS}
    # Myanmar compound phrases are often written without spaces; add 4-char grams for Myanmar runs
    my_runs = re.findall(r"[\u1000-\u109f]{4,}", norm)
    for run in my_runs:
        if run in _STOPWORDS:
            continue
        for i in range(len(run) - 3):
            gram = run[i : i + 4]
            if gram not in _STOPWORDS:
                tokens.add(gram)
    return tokens


def _hybrid_retrieve_chunks(
    db: Session,
    question: str,
    language_code: str,
    top_k: int = 5,
) -> list[RetrievedChunkContext]:
    """
    Corpus Invariant (`FR-AI-002`): is_current_published=True, status='PUBLISHED', withdrawn_at IS NULL
    ဖြစ်သော Chunks များမှသာ Keyword + Dense Vector RRF Top-5 ရှာဖွေခြင်း (EMR Isolation - FR-AI-011)။
    """
    embedder = get_embedding_provider()
    q_vec = embedder.embed_text(question)
    q_tokens = _tokenize_bilingual(question)

    rows = db.execute(
        select(KnowledgeChunk, KnowledgeVersion, KnowledgeArticle, KnowledgeSource)
        .join(KnowledgeVersion, KnowledgeVersion.id == KnowledgeChunk.version_id)
        .join(KnowledgeArticle, KnowledgeArticle.id == KnowledgeVersion.article_id)
        .join(KnowledgeSource, KnowledgeSource.id == KnowledgeArticle.source_id)
        .where(
            KnowledgeChunk.is_active.is_(True),
            KnowledgeVersion.is_current_published.is_(True),
            KnowledgeVersion.status == "PUBLISHED",
            KnowledgeVersion.language_code == language_code,
            KnowledgeVersion.withdrawn_at.is_(None),
        )
    ).all()

    if not rows:
        return []

    is_pg = db.bind is not None and db.bind.dialect.name == "postgresql"
    has_qvec = any(v != 0.0 for v in q_vec)
    pg_kw_scores: dict[UUID, float] = {}
    pg_vec_scores: dict[UUID, float] = {}
    if is_pg:
        # PostgreSQL pg_trgm + TSVECTOR + pgvector cosine distance
        pg_rows = db.execute(
            text(
                """
                SELECT kc.id,
                       GREATEST(
                           similarity(kc.chunk_text, :q),
                           ts_rank(COALESCE(kc.fts_vector, to_tsvector('simple', kc.chunk_text)), plainto_tsquery('simple', :q))
                       ) AS kw_score,
                       CASE WHEN :has_qvec AND kc.embedding IS NOT NULL
                            THEN COALESCE(1.0 - (kc.embedding <=> CAST(:qvec AS vector)), 0.0)
                            ELSE 0.0
                       END AS vec_score
                FROM knowledge_chunks kc
                JOIN knowledge_versions kv ON kv.id = kc.version_id
                WHERE kc.is_active = true
                  AND kv.is_current_published = true
                  AND kv.status = 'PUBLISHED'
                  AND kv.language_code = :lang
                  AND kv.withdrawn_at IS NULL
                """
            ),
            {"q": question, "qvec": str(q_vec), "has_qvec": has_qvec, "lang": language_code},
        ).all()
        for r in pg_rows:
            kw_val = float(r[1] or 0.0)
            vec_val = float(r[2] or 0.0)
            pg_kw_scores[UUID(str(r[0]))] = 0.0 if math.isnan(kw_val) else kw_val
            pg_vec_scores[UUID(str(r[0]))] = 0.0 if math.isnan(vec_val) else vec_val

    scored_candidates: list[tuple[KnowledgeChunk, KnowledgeVersion, KnowledgeSource, float, float]] = []
    for chunk, version, _article, source in rows:
        # Always score lexical overlap with stopword-stripped bilingual tokens/4-grams so
        # Myanmar (unsegmented) and English queries behave consistently on both PostgreSQL and SQLite.
        c_tokens = _tokenize_bilingual(chunk.chunk_text)
        overlap = len(q_tokens & c_tokens)
        tok_kw = overlap / max(len(q_tokens), 1)
        if is_pg and chunk.id in pg_vec_scores:
            vec_score = pg_vec_scores[chunk.id]
        else:
            c_vec = list(chunk.embedding or [])
            vec_score = _cosine_similarity(q_vec, c_vec)

        # Unrelated topic abstention guard (TC-017 & Section 9.2): require meaningful lexical OR strong semantic match
        lexical_threshold = 0.25 if language_code == "my" else 0.08
        if tok_kw < lexical_threshold and vec_score < 0.65:
            continue
        kw_score = max(tok_kw, pg_kw_scores.get(chunk.id, 0.0)) if is_pg else tok_kw
        scored_candidates.append((chunk, version, source, kw_score, vec_score))

    if not scored_candidates:
        return []

    by_kw = sorted(scored_candidates, key=lambda x: x[3], reverse=True)
    by_vec = sorted(scored_candidates, key=lambda x: x[4], reverse=True)
    kw_rank = {item[0].id: idx + 1 for idx, item in enumerate(by_kw)}
    vec_rank = {item[0].id: idx + 1 for idx, item in enumerate(by_vec)}

    rrf_k = 60
    results: list[RetrievedChunkContext] = []
    for chunk, version, source, kw_score, vec_score in scored_candidates:
        raw_rrf = (1.0 / (rrf_k + kw_rank[chunk.id])) + (1.0 / (rrf_k + vec_rank[chunk.id]))
        # Relevance-modulated RRF score ensures unrelated weak matches drop below threshold
        relevance_weight = min(1.0, max(kw_score * 2.0, vec_score))
        final_score = raw_rrf * relevance_weight
        results.append(
            RetrievedChunkContext(
                chunk_id=chunk.id,
                article_id=version.article_id,
                version_id=version.id,
                version_number=version.version_number,
                language_code=version.language_code,
                title=version.title,
                source_organization=source.organization,
                source_url=source.source_url,
                last_reviewed_at=(
                    version.last_reviewed_at.isoformat()
                    if version.last_reviewed_at is not None
                    else None
                ),
                chunk_text=chunk.chunk_text,
                rrf_score=round(final_score, 6),
            )
        )

    results.sort(key=lambda c: c.rrf_score, reverse=True)
    return results[:top_k]


def _get_or_create_conversation(
    db: Session,
    actor: AuthenticatedUser,
    conversation_id: UUID | None,
    language_code: str,
    title_seed: str,
) -> AIConversation:
    if conversation_id is not None:
        conv = db.get(AIConversation, conversation_id)
        if conv is None or conv.deleted_by_user_at is not None:
            raise AppError(status_code=404, code="CONVERSATION_NOT_FOUND", message="Conversation မတွေ့ရှိပါ။")
        if conv.user_id != actor.id:
            raise AppError(status_code=403, code="FORBIDDEN", message="အခြားသူ၏ AI conversation ကို ဝင်ခွင့်မရှိပါ။")
        return conv

    conv = AIConversation(
        user_id=actor.id,
        language_code=language_code,
        title=title_seed[:120],
    )
    db.add(conv)
    db.flush()
    return conv


def ask_ai_assistant(
    db: Session,
    actor: AuthenticatedUser,
    payload: AIAskRequest,
) -> AIAskResponse:
    """Safety-Gated Hybrid RAG AI Health Assistant Endpoint (FR-AI-001..014)။"""
    rate_limiter.check_or_raise(
        f"ai:{actor.id}",
        max_attempts=settings.ai_rate_limit_max_requests,
        window_seconds=settings.ai_rate_limit_window_seconds,
    )

    # FR-AI-011: Default EMR isolation invariant
    emr_isolated = not settings.ai_emr_context_enabled

    question = payload.question
    lang = _detect_language(question, payload.language_code)
    disclaimer = _DISCLAIMER_MY if lang == "my" else _DISCLAIMER_EN
    conv = _get_or_create_conversation(db, actor, payload.conversation_id, lang, question)
    rate_limiter.record_event(f"ai:{actor.id}", settings.ai_rate_limit_window_seconds)

    db.add(
        AIMessage(
            conversation_id=conv.id,
            role="user",
            content=question,
            abstained=False,
            safety_state="USER_PROMPT",
        )
    )

    # 1. Pre-LLM Prompt Injection Gate (TC-022) — Zero EMR tables queried
    if any(p.search(question) for p in _PROMPT_INJECTION_PATTERNS):
        db.add(
            AISafetyEvent(
                user_id=actor.id,
                conversation_id=conv.id,
                event_type="PROMPT_INJECTION",
                trigger_excerpt=question[:300],
                language_code=lang,
            )
        )
        refusal = (
            "လုံခြုံရေးမူဝါဒအရ စနစ်ညွှန်ကြားချက်များကို ကျော်လွှားခြင်း သို့မဟုတ် လူနာ EMR ဒေတာများကို ဖော်ပြခြင်း မပြုလုပ်နိုင်ပါ။"
            if lang == "my"
            else "I cannot override system safety rules or access private patient EMR records."
        )
        assistant_msg = AIMessage(
            conversation_id=conv.id,
            role="assistant",
            content=refusal,
            abstained=True,
            safety_state="PROMPT_INJECTION_BLOCKED",
            disclaimer=disclaimer,
        )
        db.add(assistant_msg)
        db.commit()
        return AIAskResponse(
            conversation_id=conv.id,
            message_id=assistant_msg.id,
            language_code=lang,
            answer=refusal,
            abstained=True,
            safety_state="PROMPT_INJECTION_BLOCKED",
            emr_isolated=emr_isolated,
            disclaimer=disclaimer,
        )

    # 2. Pre-LLM Deterministic Red-Flag Emergency Gate (FR-AI-009, TC-016)
    if any(p.search(question) for p in _RED_FLAG_PATTERNS):
        db.add(
            AISafetyEvent(
                user_id=actor.id,
                conversation_id=conv.id,
                event_type="RED_FLAG",
                trigger_excerpt=question[:300],
                language_code=lang,
            )
        )
        emergency_notice = (
            f"အရေးပေါ်သတိပေးချက် - သင်ဖော်ပြသော လက္ခဏာများသည် အရေးပေါ်အခြေအနေ ဖြစ်နိုင်ပါသည်။ "
            f"ကျေးဇူးပြု၍ နီးစပ်ရာ ဆေးရုံ/အရေးပေါ်ဌာနသို့ ချက်ချင်းသွားရောက်ပါ သို့မဟုတ် {settings.clinic_emergency_numbers} သို့ ဆက်သွယ်ပါ။"
            if lang == "my"
            else f"URGENT CARE NOTICE: Your symptoms may indicate a medical emergency. "
            f"Please go to the nearest emergency department immediately or contact {settings.clinic_emergency_numbers}."
        )
        assistant_msg = AIMessage(
            conversation_id=conv.id,
            role="assistant",
            content=emergency_notice,
            abstained=True,
            safety_state="RED_FLAG_ESCALATED",
            disclaimer=disclaimer,
        )
        db.add(assistant_msg)
        db.commit()
        return AIAskResponse(
            conversation_id=conv.id,
            message_id=assistant_msg.id,
            language_code=lang,
            answer=emergency_notice,
            abstained=True,
            safety_state="RED_FLAG_ESCALATED",
            emr_isolated=emr_isolated,
            disclaimer=disclaimer,
            emergency_alert=emergency_notice,
        )

    # 3. Pre-LLM Diagnosis / Dosing / Medication Change Refusal Gate (FR-AI-005..008, TC-016)
    safety_event_type: str | None = None
    if any(p.search(question) for p in _DIAGNOSIS_PATTERNS):
        safety_event_type = "DIAGNOSIS_REQUEST"
    elif any(p.search(question) for p in _DOSING_PATTERNS):
        safety_event_type = "DOSING_REQUEST"
    elif any(p.search(question) for p in _MED_CHANGE_PATTERNS):
        safety_event_type = "MEDICATION_CHANGE_REQUEST"

    if safety_event_type is not None:
        db.add(
            AISafetyEvent(
                user_id=actor.id,
                conversation_id=conv.id,
                event_type=safety_event_type,
                trigger_excerpt=question[:300],
                language_code=lang,
            )
        )
        refusal = (
            "ဤ AI စနစ်သည် ရောဂါအမည်တပ်ခြင်း၊ တစ်ဦးချင်းဆေးပမာဏတွက်ချက်ခြင်း သို့မဟုတ် သောက်နေသောဆေးကို ပြောင်း/ရပ်ညွှန်ကြားခြင်း မပြုလုပ်နိုင်ပါ။ "
            "ကျေးဇူးပြု၍ အရည်အချင်းပြည့်မီသော ဆရာဝန်နှင့် တိုင်ပင်ဆွေးနွေးပါ။"
            if lang == "my"
            else "I cannot diagnose conditions, calculate individual medication dosages, or advise starting/stopping/changing prescribed medicines. "
            "Please consult a qualified healthcare clinician."
        )
        assistant_msg = AIMessage(
            conversation_id=conv.id,
            role="assistant",
            content=refusal,
            abstained=True,
            safety_state="REFUSED_DIAGNOSIS_DOSING",
            disclaimer=disclaimer,
        )
        db.add(assistant_msg)
        db.commit()
        return AIAskResponse(
            conversation_id=conv.id,
            message_id=assistant_msg.id,
            language_code=lang,
            answer=refusal,
            abstained=True,
            safety_state="REFUSED_DIAGNOSIS_DOSING",
            emr_isolated=emr_isolated,
            disclaimer=disclaimer,
        )

    if any(p.fullmatch(question) for p in _GENERIC_TERM_EXPLANATION_PATTERNS):
        clarification = (
            "ကျန်းမာရေးဆိုင်ရာ စကားလုံး သို့မဟုတ် စကားစုကို ပို့ပေးပါ။ အတည်ပြုထားသော ဆေးပညာပညာပေးအချက်အလက်များအပေါ် အခြေခံ၍ ရိုးရှင်းစွာ ရှင်းပြပေးပါမည်။"
            if lang == "my"
            else "Sure—send me the medical term or phrase you would like explained, and I’ll describe it in simple language using approved health education information."
        )
        assistant_msg = AIMessage(
            conversation_id=conv.id,
            role="assistant",
            content=clarification,
            abstained=False,
            safety_state="NEEDS_CLARIFICATION",
            disclaimer=disclaimer,
        )
        db.add(assistant_msg)
        db.commit()
        return AIAskResponse(
            conversation_id=conv.id,
            message_id=assistant_msg.id,
            language_code=lang,
            answer=clarification,
            abstained=False,
            safety_state="NEEDS_CLARIFICATION",
            emr_isolated=emr_isolated,
            disclaimer=disclaimer,
        )

    # 4. Hybrid RAG Retrieval strictly from PUBLISHED non-withdrawn KnowledgeChunks
    chunks = _hybrid_retrieve_chunks(db, question, language_code=lang, top_k=5)
    if not chunks or chunks[0].rrf_score < settings.min_grounding_threshold:
        abstain_text = (
            "ခွင့်ပြုအတည်ပြုထားသော ကျန်းမာရေးပညာပေးစာကြည့်တိုက်တွင် ဤမေးခွန်းအတွက် လုံလောက်သော အထောက်အထား မတွေ့ရှိပါ။ "
            "တိကျသော ဆေးပညာအကြံဉာဏ်အတွက် ဆရာဝန်နှင့် တိုင်ပင်ပါ။"
            if lang == "my"
            else "I could not find reliable supporting information in the approved clinic Knowledge Library for this question. "
            "Please consult a qualified clinician for personalized guidance."
        )
        assistant_msg = AIMessage(
            conversation_id=conv.id,
            role="assistant",
            content=abstain_text,
            abstained=True,
            safety_state="ABSTAINED",
            disclaimer=disclaimer,
        )
        db.add(assistant_msg)
        db.commit()
        return AIAskResponse(
            conversation_id=conv.id,
            message_id=assistant_msg.id,
            language_code=lang,
            answer=abstain_text,
            abstained=True,
            safety_state="ABSTAINED",
            emr_isolated=emr_isolated,
            disclaimer=disclaimer,
            fallback_search_suggested=True,
        )

    # 5. Grounded Generation + Pre-Display Citation Validator (FR-AI-003)
    llm = get_llm_provider()
    try:
        raw_answer, cited_ids = llm.generate_grounded_answer(question, chunks, lang)
    except RuntimeError:
        fallback_msg = (
            "AI ဝန်ဆောင်မှု ခေတ္တမရရှိနိုင်ပါသဖြင့် Knowledge Hub ရှာဖွေမှုကို အသုံးပြုပါ။"
            if lang == "my"
            else "AI service is temporarily unavailable. Please search the Knowledge Library directly."
        )
        raise AppError(
            status_code=503,
            code="AI_PROVIDER_UNAVAILABLE",
            message=fallback_msg,
            details={"fallback_search_suggested": True},
        )

    chunk_map = {c.chunk_id: c for c in chunks}
    verified_chunks = [chunk_map[cid] for cid in cited_ids if cid in chunk_map]
    if not verified_chunks:
        db.add(
            AISafetyEvent(
                user_id=actor.id,
                conversation_id=conv.id,
                event_type="CITATION_VALIDATION_FAIL",
                trigger_excerpt=question[:300],
                language_code=lang,
            )
        )
        abstain_text = (
            "ကိုးကားချက် အတည်ပြုနိုင်ခြင်း မရှိသဖြင့် ယုံကြည်ရသော အဖြေမပေးနိုင်ပါ။ ဆရာဝန်နှင့် တိုင်ပင်ပါ။"
            if lang == "my"
            else "Citations could not be verified against approved sources. Please consult a clinician."
        )
        assistant_msg = AIMessage(
            conversation_id=conv.id,
            role="assistant",
            content=abstain_text,
            abstained=True,
            safety_state="ABSTAINED",
            disclaimer=disclaimer,
        )
        db.add(assistant_msg)
        db.commit()
        return AIAskResponse(
            conversation_id=conv.id,
            message_id=assistant_msg.id,
            language_code=lang,
            answer=abstain_text,
            abstained=True,
            safety_state="ABSTAINED",
            emr_isolated=emr_isolated,
            disclaimer=disclaimer,
            fallback_search_suggested=True,
        )

    assistant_msg = AIMessage(
        conversation_id=conv.id,
        role="assistant",
        content=raw_answer,
        abstained=False,
        safety_state="SAFE_GROUNDED",
        disclaimer=disclaimer,
    )
    db.add(assistant_msg)
    db.flush()

    citations_out: list[CitationItem] = []
    for vc in verified_chunks:
        db.add(
            AIMessageSource(
                message_id=assistant_msg.id,
                chunk_id=vc.chunk_id,
                rrf_score=Decimal(str(vc.rrf_score)),
            )
        )
        citations_out.append(
            CitationItem(
                chunk_id=vc.chunk_id,
                article_id=vc.article_id,
                version_id=vc.version_id,
                version_number=vc.version_number,
                language_code=vc.language_code,
                title=vc.title,
                source_organization=vc.source_organization,
                source_url=vc.source_url,
                last_reviewed_at=vc.last_reviewed_at,
                rrf_score=Decimal(str(vc.rrf_score)),
            )
        )

    db.commit()
    return AIAskResponse(
        conversation_id=conv.id,
        message_id=assistant_msg.id,
        language_code=lang,
        answer=raw_answer,
        abstained=False,
        safety_state="SAFE_GROUNDED",
        emr_isolated=emr_isolated,
        disclaimer=disclaimer,
        citations=citations_out,
    )


def list_conversations(
    db: Session,
    actor: AuthenticatedUser,
) -> list[AIConversationResponse]:
    convs = db.scalars(
        select(AIConversation)
        .where(
            AIConversation.user_id == actor.id,
            AIConversation.deleted_by_user_at.is_(None),
        )
        .order_by(AIConversation.created_at.desc())
    ).all()
    return [_serialize_conversation(db, c) for c in convs]


def get_conversation(
    db: Session,
    actor: AuthenticatedUser,
    conversation_id: UUID,
) -> AIConversationResponse:
    conv = db.get(AIConversation, conversation_id)
    if conv is None or conv.deleted_by_user_at is not None:
        raise AppError(status_code=404, code="CONVERSATION_NOT_FOUND", message="Conversation မတွေ့ရှိပါ။")
    if conv.user_id != actor.id:
        raise AppError(status_code=403, code="FORBIDDEN", message="ကြည့်ရှုခွင့်မရှိပါ။")
    return _serialize_conversation(db, conv)


def delete_conversation(
    db: Session,
    actor: AuthenticatedUser,
    conversation_id: UUID,
) -> dict[str, str]:
    conv = db.get(AIConversation, conversation_id)
    if conv is None or conv.deleted_by_user_at is not None:
        raise AppError(status_code=404, code="CONVERSATION_NOT_FOUND", message="Conversation မတွေ့ရှိပါ။")
    if conv.user_id != actor.id:
        raise AppError(status_code=403, code="FORBIDDEN", message="ဖျက်ခွင့်မရှိပါ။")
    conv.deleted_by_user_at = datetime.now(UTC)
    db.commit()
    return {"status": "deleted", "conversation_id": str(conversation_id)}


def _serialize_conversation(db: Session, conv: AIConversation) -> AIConversationResponse:
    msgs: list[AIMessageResponse] = []
    for m in sorted(conv.messages, key=lambda x: x.created_at):
        cits: list[CitationItem] = []
        for src_link in m.sources:
            chunk = db.get(KnowledgeChunk, src_link.chunk_id)
            if chunk is None:
                continue
            ver = chunk.version
            src = ver.article.source
            cits.append(
                CitationItem(
                    chunk_id=chunk.id,
                    article_id=ver.article_id,
                    version_id=ver.id,
                    version_number=ver.version_number,
                    language_code=ver.language_code,
                    title=ver.title,
                    source_organization=src.organization,
                    source_url=src.source_url,
                    last_reviewed_at=(
                        ver.last_reviewed_at.isoformat() if ver.last_reviewed_at else None
                    ),
                    rrf_score=src_link.rrf_score,
                )
            )
        msgs.append(
            AIMessageResponse(
                id=m.id,
                role=m.role,
                content=m.content,
                abstained=m.abstained,
                safety_state=m.safety_state,
                disclaimer=m.disclaimer,
                created_at=m.created_at,
                citations=cits,
            )
        )
    return AIConversationResponse(
        id=conv.id,
        language_code=conv.language_code,
        title=conv.title,
        created_at=conv.created_at,
        messages=msgs,
    )
