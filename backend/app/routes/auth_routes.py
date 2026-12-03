"""Authentication နှင့် Profile Endpoints (`/api/v1/auth`)။"""

from __future__ import annotations

from fastapi import APIRouter, Request, status

from app.config.security import CurrentUser, DbSession
from app.controllers import auth_controller
from app.schemas.auth_schema import (
    DoctorSummaryResponse,
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UpdateMeRequest,
    UserResponse,
)

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: DbSession) -> TokenResponse:
    """Patient Self-Registration Endpoint (FR-AUTH-001)။"""
    return auth_controller.register_patient(db, payload)


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    request: Request,
    db: DbSession,
) -> TokenResponse:
    """Rate-limited Argon2id Login Endpoint (FR-AUTH-002, 008)။"""
    client_ip = request.client.host if request.client else "unknown"
    return auth_controller.login_user(db, payload, client_ip=client_ip)


@router.post("/refresh", response_model=TokenResponse)
def refresh(payload: RefreshRequest, db: DbSession) -> TokenResponse:
    """Rotating Refresh Token နှင့် Replay Attack Protection Endpoint (FR-AUTH-006)။"""
    return auth_controller.rotate_refresh_token(db, payload)


@router.post("/logout")
def logout(
    payload: LogoutRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> dict[str, str]:
    """Token Family Revocation Logout Endpoint (FR-AUTH-006)။"""
    return auth_controller.logout_user(db, current_user, payload)


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: CurrentUser,
    db: DbSession,
) -> UserResponse:
    """မိမိ User Profile ရယူခြင်း။"""
    return auth_controller.get_me(db, current_user)


@router.patch("/me", response_model=UserResponse)
def update_me(
    payload: UpdateMeRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> UserResponse:
    """မိမိ Profile Fields ပြင်ဆင်ခြင်း (FR-AUTH-005)။"""
    return auth_controller.update_me(db, current_user, payload)


@router.get("/doctors", response_model=list[DoctorSummaryResponse])
def list_doctors(
    _current_user: CurrentUser,
    db: DbSession,
) -> list[DoctorSummaryResponse]:
    """Active ဖြစ်သော ဆရာဝန်စာရင်း ကြည့်ရှုခြင်း။"""
    return auth_controller.list_doctors(db)
