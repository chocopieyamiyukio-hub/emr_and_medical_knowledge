"""Face Authentication Endpoints (`/api/v1/face`)။"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Query, Request, UploadFile, status

from app.config.face_engine import FaceEngineClient, get_face_engine_client
from app.config.security import ROLE_ADMIN, AuthenticatedUser, CurrentUser, DbSession, require_roles
from app.controllers import face_controller
from app.schemas.auth_schema import TokenResponse
from app.schemas.face_schema import (
    BiometricConsentRequest,
    BiometricConsentResponse,
    FaceAuthAttemptResponse,
    FaceChallengeRequest,
    FaceChallengeResponse,
    FaceEnrollmentResponse,
    FaceEnrollmentStatusResponse,
)

router = APIRouter(prefix="/api/v1/face", tags=["Face Authentication"])
EngineClientDep = Annotated[FaceEngineClient, Depends(get_face_engine_client)]


@router.post("/challenge", response_model=FaceChallengeResponse)
def request_challenge(
    payload: FaceChallengeRequest,
    request: Request,
    db: DbSession,
) -> FaceChallengeResponse:
    """Single-use Active Liveness Challenge (60s TTL) တောင်းဆိုခြင်း။"""
    client_ip = request.client.host if request.client else "unknown"
    return face_controller.create_challenge(db, payload, client_ip=client_ip)


@router.post(
    "/consent",
    response_model=BiometricConsentResponse,
    status_code=status.HTTP_201_CREATED,
)
def grant_consent(
    payload: BiometricConsentRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> BiometricConsentResponse:
    """Biometric မျက်နှာမှတ်ပုံတင်ခွင့်ပြုချက် (Consent) ပေးအပ်ခြင်း။"""
    return face_controller.grant_consent(db, current_user, payload)


@router.get("/enrollment", response_model=FaceEnrollmentStatusResponse)
def get_enrollment(
    current_user: CurrentUser,
    db: DbSession,
) -> FaceEnrollmentStatusResponse:
    """မိမိ၏ Face Enrollment နှင့် Consent အခြေအနေ ကြည့်ရှုခြင်း။"""
    return face_controller.get_enrollment_status(db, current_user)


@router.post(
    "/enroll",
    response_model=FaceEnrollmentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def enroll_face(
    request: Request,
    current_user: CurrentUser,
    db: DbSession,
    engine_client: EngineClientDep,
    challenge_id: Annotated[UUID, Form(...)],
    current_password: Annotated[str, Form(...)],
    frames: Annotated[list[UploadFile], File(...)],
) -> FaceEnrollmentResponse:
    """Step-up Password + Consent + Liveness ဖြင့် မျက်နှာ Template 3..5 ခု မှတ်ပုံတင်ခြင်း။"""
    frame_payloads = [
        (f.filename or f"frame_{idx}.jpg", await f.read(), f.content_type or "image/jpeg")
        for idx, f in enumerate(frames)
    ]
    client_ip = request.client.host if request.client else "unknown"
    req_id = getattr(request.state, "request_id", None)
    return face_controller.enroll_face(
        db,
        current_user,
        challenge_id=challenge_id,
        current_password=current_password,
        frames=frame_payloads,
        engine_client=engine_client,
        client_ip=client_ip,
        request_id=req_id,
    )


@router.delete("/enrollment", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_enrollment(
    current_user: CurrentUser,
    db: DbSession,
    revoke_consent: bool = Query(default=False),
) -> None:
    """မိမိ၏ Face Enrollment နှင့် Encrypted Templates များကို Hard-delete ပြုလုပ်ခြင်း။"""
    face_controller.delete_enrollment(
        db,
        actor_id=current_user.id,
        target_user_id=current_user.id,
        revoke_consent=revoke_consent,
    )


@router.post("/verify", response_model=TokenResponse)
async def verify_face(
    request: Request,
    db: DbSession,
    engine_client: EngineClientDep,
    user_hint: Annotated[str, Form(...)],
    challenge_id: Annotated[UUID, Form(...)],
    frames: Annotated[list[UploadFile], File(...)],
    password: Annotated[str | None, Form()] = None,
    device_name: Annotated[str | None, Form()] = None,
) -> TokenResponse:
    """1:1 Face Verification Login Endpoint (ADMIN အတွက် Face + Password လိုအပ်သည်)။"""
    frame_payloads = [
        (f.filename or f"frame_{idx}.jpg", await f.read(), f.content_type or "image/jpeg")
        for idx, f in enumerate(frames)
    ]
    client_ip = request.client.host if request.client else "unknown"
    req_id = getattr(request.state, "request_id", None)
    return face_controller.verify_face_login(
        db,
        user_hint=user_hint,
        challenge_id=challenge_id,
        frames=frame_payloads,
        engine_client=engine_client,
        password=password,
        device_name=device_name,
        client_ip=client_ip,
        request_id=req_id,
    )


@router.delete(
    "/admin/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def admin_delete_user_face(
    user_id: UUID,
    admin_user: Annotated[AuthenticatedUser, Depends(require_roles(ROLE_ADMIN))],
    db: DbSession,
) -> None:
    """Admin မှ User တစ်ဦး၏ Face Templates များကို ဖျက်သိမ်းခြင်း။"""
    face_controller.delete_enrollment(
        db,
        actor_id=admin_user.id,
        target_user_id=user_id,
        revoke_consent=True,
    )


@router.get("/admin/attempts", response_model=list[FaceAuthAttemptResponse])
def admin_list_attempts(
    _admin_user: Annotated[AuthenticatedUser, Depends(require_roles(ROLE_ADMIN))],
    db: DbSession,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    result: str | None = Query(default=None),
) -> list[FaceAuthAttemptResponse]:
    """Admin FAR/FRR Monitoring အတွက် Face Auth Attempts စာရင်း။"""
    return face_controller.list_face_attempts(
        db,
        limit=limit,
        offset=offset,
        result_filter=result,
    )
