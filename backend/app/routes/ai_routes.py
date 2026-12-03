"""Safety-Gated AI Health Information Assistant Endpoints (`/api/v1/ai`)။"""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter

from app.config.security import CurrentUser, DbSession
from app.controllers import ai_controller
from app.schemas.ai_schema import (
    AIAskRequest,
    AIAskResponse,
    AIConversationResponse,
)

router = APIRouter(prefix="/api/v1/ai", tags=["AI Health Assistant"])


@router.post("/ask", response_model=AIAskResponse)
def ask_ai(
    payload: AIAskRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> AIAskResponse:
    """Safety-Gated Hybrid RAG AI Health Education Endpoint (FR-AI-001..014)။"""
    return ai_controller.ask_ai_assistant(db, current_user, payload)


@router.get("/conversations", response_model=list[AIConversationResponse])
def list_conversations(
    current_user: CurrentUser,
    db: DbSession,
) -> list[AIConversationResponse]:
    return ai_controller.list_conversations(db, current_user)


@router.get("/conversations/{conversation_id}", response_model=AIConversationResponse)
def get_conversation(
    conversation_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> AIConversationResponse:
    return ai_controller.get_conversation(db, current_user, conversation_id)


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> dict[str, str]:
    return ai_controller.delete_conversation(db, current_user, conversation_id)
