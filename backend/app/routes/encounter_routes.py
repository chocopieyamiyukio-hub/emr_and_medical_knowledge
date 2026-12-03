"""Clinical Encounters, Vital Signs, Notes, Diagnoses နှင့် Amendments Endpoints (`/api/v1/encounters` & `/medical-records` alias)။"""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from app.config.security import CurrentUser, DbSession
from app.controllers import encounter_controller
from app.schemas.encounter_schema import (
    AmendmentCreateRequest,
    ClinicalNoteInput,
    DiagnosisInput,
    EncounterCreateRequest,
    EncounterResponse,
    VitalSignInput,
)

router = APIRouter(prefix="/api/v1", tags=["EMR & Encounters"])


@router.post("/encounters", response_model=EncounterResponse, status_code=status.HTTP_201_CREATED)
@router.post("/medical-records", response_model=EncounterResponse, status_code=status.HTTP_201_CREATED)
def create_encounter(
    payload: EncounterCreateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> EncounterResponse:
    """Clinical Encounter ဖန်တီးခြင်း (Doctor သို့မဟုတ် Pre-consult Nurse)။"""
    return encounter_controller.create_encounter(db, current_user, payload)


@router.get("/patients/{patient_id}/encounters", response_model=list[EncounterResponse])
@router.get("/patients/{patient_id}/medical-records", response_model=list[EncounterResponse])
def list_patient_encounters(
    patient_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> list[EncounterResponse]:
    """လူနာ၏ Encounters နှင့် Medical History ကြည့်ရှုခြင်း။"""
    return encounter_controller.list_patient_encounters(db, current_user, patient_id)


@router.get("/encounters/{encounter_id}", response_model=EncounterResponse)
@router.get("/medical-records/{encounter_id}", response_model=EncounterResponse)
def get_encounter(
    encounter_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> EncounterResponse:
    """Encounter အသေးစိတ် ကြည့်ရှုခြင်း။"""
    return encounter_controller.get_encounter(db, current_user, encounter_id)


@router.post(
    "/encounters/{encounter_id}/vitals",
    response_model=EncounterResponse,
    status_code=status.HTTP_201_CREATED,
)
def record_vitals(
    encounter_id: UUID,
    payload: VitalSignInput,
    current_user: CurrentUser,
    db: DbSession,
) -> EncounterResponse:
    """Vital Signs နှင့် Derived BMI မှတ်တမ်းတင်ခြင်း (Section 4.4.1 Validation)။"""
    return encounter_controller.record_vital_signs(db, current_user, encounter_id, payload)


@router.post(
    "/encounters/{encounter_id}/notes",
    response_model=EncounterResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_note(
    encounter_id: UUID,
    payload: ClinicalNoteInput,
    current_user: CurrentUser,
    db: DbSession,
) -> EncounterResponse:
    """Clinical SOAP Note သို့မဟုတ် Nursing Triage Note ထည့်သွင်းခြင်း။"""
    return encounter_controller.add_clinical_note(db, current_user, encounter_id, payload)


@router.post(
    "/encounters/{encounter_id}/diagnoses",
    response_model=EncounterResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_diagnosis(
    encounter_id: UUID,
    payload: DiagnosisInput,
    current_user: CurrentUser,
    db: DbSession,
) -> EncounterResponse:
    """Doctor-Only Diagnosis, Treatment Plan နှင့် Follow-up ရေးသားခြင်း။"""
    return encounter_controller.add_diagnosis_and_plan(db, current_user, encounter_id, payload)


@router.post(
    "/encounters/{encounter_id}/amendments",
    response_model=EncounterResponse,
    status_code=status.HTTP_201_CREATED,
)
def amend_encounter(
    encounter_id: UUID,
    payload: AmendmentCreateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> EncounterResponse:
    """Finalized Encounter ကို Audited Amendment ဖြင့် ပြင်ဆင်ခြင်း (FR-EMR-012)။"""
    return encounter_controller.amend_finalized_encounter(db, current_user, encounter_id, payload)
