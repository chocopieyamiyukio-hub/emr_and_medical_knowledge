"""Tele-Health Session Endpoints (`/api/v1/telehealth`)။"""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from app.config.security import CurrentUser, DbSession
from app.controllers import telehealth_controller
from app.schemas.appointment_schema import (
    TelehealthSessionCreateRequest,
    TelehealthSessionResponse,
)

router = APIRouter(prefix="/api/v1/telehealth", tags=["Tele-Health"])


@router.post(
    "/sessions",
    response_model=TelehealthSessionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_session(
    payload: TelehealthSessionCreateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> TelehealthSessionResponse:
    """Tele-Health Meeting Session ဖန်တီးခြင်း (Participant Verification ပါ)။"""
    return telehealth_controller.create_or_get_telehealth_session(db, current_user, payload)


@router.get("/sessions/{session_id}", response_model=TelehealthSessionResponse)
def get_session(
    session_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> TelehealthSessionResponse:
    """Authorized Participants ထံသို့သာ Meeting Link ဖွင့်ပေးခြင်း (TC-006)။"""
    return telehealth_controller.get_telehealth_session(db, current_user, session_id)
