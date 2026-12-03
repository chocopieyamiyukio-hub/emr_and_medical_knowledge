"""Patient Registration, Search, Duplicates, Merge နှင့် Portal Link Endpoints (`/api/v1/patients`)။"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.config.security import (
    ROLE_ADMIN,
    ROLE_DOCTOR,
    ROLE_NURSE,
    ROLE_RECEPTIONIST,
    AuthenticatedUser,
    CurrentUser,
    DbSession,
    require_roles,
)
from app.controllers import patient_controller
from app.schemas.patient_schema import (
    LinkUserRequest,
    PatientAllergyInput,
    PatientCreateRequest,
    PatientDetailResponse,
    PatientMergeRequest,
    PatientResponse,
    PatientUpdateRequest,
)

router = APIRouter(prefix="/api/v1/patients", tags=["Patients"])
StaffUser = Annotated[
    AuthenticatedUser,
    Depends(require_roles(ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST)),
]


@router.post("", response_model=PatientDetailResponse, status_code=status.HTTP_201_CREATED)
def create_patient(
    payload: PatientCreateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> PatientDetailResponse:
    """လူနာအသစ် မှတ်ပုံတင်ခြင်း (UUIDv4 + Duplicate Guard)။"""
    return patient_controller.create_patient(db, current_user, payload)


@router.get("", response_model=list[PatientResponse])
def list_patients(
    current_user: CurrentUser,
    db: DbSession,
    q: Annotated[str | None, Query()] = None,
) -> list[PatientResponse]:
    """လူနာရှာဖွေခြင်း (Name, Phone, Clinic Patient Number)။"""
    return patient_controller.list_patients(db, current_user, q=q)


@router.get("/me", response_model=PatientDetailResponse)
def get_my_patient(
    current_user: CurrentUser,
    db: DbSession,
) -> PatientDetailResponse:
    """Patient Portal User ၏ ကိုယ်ပိုင်မှတ်တမ်း ကြည့်ရှုခြင်း (FR-PAT-009)။"""
    return patient_controller.get_my_patient_profile(db, current_user)


@router.get("/duplicates")
def get_duplicate_candidates(
    _current_user: StaffUser,
    db: DbSession,
) -> list[dict[str, object]]:
    """Duplicate ဖြစ်နိုင်သော လူနာအတွဲများ စာရင်း (FR-PAT-008)။"""
    return patient_controller.list_all_duplicates(db)


@router.post("/merge", response_model=PatientDetailResponse)
def merge_patients(
    payload: PatientMergeRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> PatientDetailResponse:
    """Audited Manual Patient Merge (FR-PAT-008)။"""
    return patient_controller.merge_patients(db, current_user, payload)


@router.get("/{patient_id}", response_model=PatientDetailResponse)
def get_patient(
    patient_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> PatientDetailResponse:
    """လူနာမှတ်တမ်း အပြည့်အစုံ ကြည့်ရှုခြင်း။"""
    return patient_controller.get_patient_detail(db, current_user, patient_id)


@router.patch("/{patient_id}", response_model=PatientDetailResponse)
def update_patient(
    patient_id: UUID,
    payload: PatientUpdateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> PatientDetailResponse:
    """Optimistic Locking ဖြင့် လူနာအချက်အလက် ပြင်ဆင်ခြင်း။"""
    return patient_controller.update_patient(db, current_user, patient_id, payload)


@router.delete("/{patient_id}")
def delete_patient(
    patient_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> dict[str, str]:
    """Tombstone Soft Delete။"""
    return patient_controller.soft_delete_patient(db, current_user, patient_id)


@router.post("/{patient_id}/allergies", response_model=PatientDetailResponse)
def add_allergy(
    patient_id: UUID,
    payload: PatientAllergyInput,
    current_user: CurrentUser,
    db: DbSession,
) -> PatientDetailResponse:
    """လူနာ Allergy အသစ် ထည့်သွင်းခြင်း။"""
    return patient_controller.add_patient_allergy(db, current_user, patient_id, payload)


@router.patch("/{patient_id}/link-user", response_model=PatientDetailResponse)
def link_user(
    patient_id: UUID,
    payload: LinkUserRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> PatientDetailResponse:
    """လူနာမှတ်တမ်းကို Portal Account နှင့် ချိတ်ဆက်ခြင်း (FR-PAT-009)။"""
    return patient_controller.link_patient_user(db, current_user, patient_id, payload)
