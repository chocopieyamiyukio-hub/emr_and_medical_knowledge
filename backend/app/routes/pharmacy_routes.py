"""Prescriptions, Medicine Catalog, Batches နှင့် ACID Dispensing Endpoints။"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, status

from app.config.security import CurrentUser, DbSession
from app.controllers import pharmacy_controller
from app.schemas.pharmacy_schema import (
    DispenseRequest,
    InventoryTransactionResponse,
    MedicineCreateRequest,
    MedicineResponse,
    MedicineUpdateRequest,
    PrescriptionCreateRequest,
    PrescriptionResponse,
    PrescriptionVoidRequest,
    RestockRequest,
    StockAdjustRequest,
)

router = APIRouter(prefix="/api/v1", tags=["Prescriptions & Pharmacy"])


@router.post("/prescriptions", response_model=PrescriptionResponse, status_code=status.HTTP_201_CREATED)
def create_prescription(
    payload: PrescriptionCreateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> PrescriptionResponse:
    """Doctor-Only Prescription ဖန်တီးခြင်း + Allergy Cross-Check။"""
    return pharmacy_controller.create_prescription(db, current_user, payload)


@router.get("/patients/{patient_id}/prescriptions", response_model=list[PrescriptionResponse])
def list_patient_prescriptions(
    patient_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> list[PrescriptionResponse]:
    """လူနာ၏ Prescription History ကြည့်ရှုခြင်း။"""
    return pharmacy_controller.list_patient_prescriptions(db, current_user, patient_id)


@router.post("/prescriptions/{prescription_id}/authorize", response_model=PrescriptionResponse)
def authorize_prescription(
    prescription_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> PrescriptionResponse:
    """Doctor မှ Prescription ကို AUTHORIZED ပြုလုပ်ခြင်း။"""
    return pharmacy_controller.authorize_prescription(db, current_user, prescription_id)


@router.post("/prescriptions/{prescription_id}/void", response_model=PrescriptionResponse)
def void_prescription(
    prescription_id: UUID,
    payload: PrescriptionVoidRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> PrescriptionResponse:
    """Prescription Void / Cancel + Compensating VOID_RETURN Stock Return။"""
    return pharmacy_controller.void_prescription(db, current_user, prescription_id, payload)


@router.post("/dispensing", response_model=PrescriptionResponse)
def dispense(
    payload: DispenseRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> PrescriptionResponse:
    """ACID Transaction-Safe Stock Deduction & Expiry Batch Validation။"""
    return pharmacy_controller.dispense_prescription(db, current_user, payload)


@router.get("/medicines", response_model=list[MedicineResponse])
def list_medicines(
    current_user: CurrentUser,
    db: DbSession,
    low_stock_only: Annotated[bool, Query()] = False,
) -> list[MedicineResponse]:
    """Medicine Catalog နှင့် Batches ကြည့်ရှုခြင်း။"""
    return pharmacy_controller.list_medicines(db, current_user, low_stock_only=low_stock_only)


@router.post("/medicines", response_model=MedicineResponse, status_code=status.HTTP_201_CREATED)
def create_medicine(
    payload: MedicineCreateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> MedicineResponse:
    """Admin မှ ဆေးဝါးအသစ် ထည့်သွင်းခြင်း။"""
    return pharmacy_controller.create_medicine(db, current_user, payload)


@router.patch("/medicines/{medicine_id}", response_model=MedicineResponse)
def update_medicine(
    medicine_id: UUID,
    payload: MedicineUpdateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> MedicineResponse:
    """Admin မှ ဆေးဝါးအချက်အလက် ပြင်ဆင်ခြင်း။"""
    return pharmacy_controller.update_medicine(db, current_user, medicine_id, payload)


@router.delete("/medicines/{medicine_id}")
def delete_medicine(
    medicine_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> dict[str, str]:
    """Admin မှ ဆေးဝါး Soft Delete ပြုလုပ်ခြင်း။"""
    return pharmacy_controller.soft_delete_medicine(db, current_user, medicine_id)


@router.get("/inventory", response_model=list[InventoryTransactionResponse])
def list_inventory(
    current_user: CurrentUser,
    db: DbSession,
    medicine_id: Annotated[UUID | None, Query()] = None,
) -> list[InventoryTransactionResponse]:
    """Inventory Ledger Transactions ကြည့်ရှုခြင်း။"""
    return pharmacy_controller.list_inventory_transactions(db, current_user, medicine_id=medicine_id)


@router.post("/inventory", response_model=MedicineResponse)
@router.post("/inventory/restock", response_model=MedicineResponse)
def restock(
    payload: RestockRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> MedicineResponse:
    """Batch/Expiry ပါဝင်သော Stock Restock ဖြည့်တင်းခြင်း။"""
    return pharmacy_controller.restock_medicine(db, current_user, payload)


@router.post("/inventory/adjust", response_model=MedicineResponse)
def adjust_stock(
    payload: StockAdjustRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> MedicineResponse:
    """Audited Stock Adjustment။"""
    return pharmacy_controller.adjust_medicine_stock(db, current_user, payload)
