"""Prescriptions, Allergy Cross-Check, Medicine Catalog, Batches နှင့် ACID Dispensing Controller။"""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config.security import (
    ROLE_ADMIN,
    ROLE_DOCTOR,
    ROLE_NURSE,
    ROLE_PATIENT,
    ROLE_RECEPTIONIST,
    AppError,
    AuthenticatedUser,
)
from app.controllers.admin_controller import record_audit_log, record_sync_change
from app.models.encounter_model import ClinicalEncounter
from app.models.patient_model import Patient
from app.models.pharmacy_model import (
    DispensingRecord,
    InventoryTransaction,
    Medicine,
    MedicineBatch,
    Prescription,
    PrescriptionItem,
    StockBalance,
)
from app.schemas.pharmacy_schema import (
    BatchResponse,
    DispenseRequest,
    InventoryTransactionResponse,
    MedicineCreateRequest,
    MedicineResponse,
    MedicineUpdateRequest,
    PrescriptionCreateRequest,
    PrescriptionItemResponse,
    PrescriptionResponse,
    PrescriptionVoidRequest,
    RestockRequest,
    StockAdjustRequest,
)

# FR-EMR-009: Allergy-to-Medicine Cross-Check အတွက် ဆေးဝါးအုပ်စု ဆက်နွယ်မှု မြေပုံ
ALLERGY_CLASS_SYNONYMS: dict[str, set[str]] = {
    "penicillin": {"penicillin", "amoxicillin", "ampicillin", "piperacillin", "augmentin", "cloxacillin"},
    "cephalosporin": {"cephalosporin", "cefixime", "ceftriaxone", "cephalexin", "cefuroxime"},
    "nsaid": {"nsaid", "ibuprofen", "aspirin", "diclofenac", "naproxen", "mefenamic", "ketorolac"},
    "sulfa": {"sulfa", "sulfamethoxazole", "cotrimoxazole", "trimethoprim", "sulfadiazine"},
    "macrolide": {"macrolide", "azithromycin", "erythromycin", "clarithromycin"},
}


def _to_medicine_response(med: Medicine) -> MedicineResponse:
    today = date.today()
    return MedicineResponse(
        id=med.id,
        name=med.name,
        generic_name=med.generic_name,
        strength=med.strength,
        formulation=med.formulation,
        unit=med.unit,
        unit_price=med.unit_price,
        stock_qty=med.stock_qty,
        reorder_level=med.reorder_level,
        low_stock_alert=med.stock_qty <= med.reorder_level,
        batches=[
            BatchResponse(
                id=b.id,
                medicine_id=b.medicine_id,
                batch_number=b.batch_number,
                expiry_date=b.expiry_date,
                batch_qty=b.batch_qty,
                is_expired=b.expiry_date < today,
            )
            for b in sorted(med.batches, key=lambda x: x.expiry_date)
            if b.batch_qty > 0
        ],
    )


def _to_prescription_response(db: Session, rx: Prescription) -> PrescriptionResponse:
    items_resp: list[PrescriptionItemResponse] = []
    for item in rx.items:
        med = db.get(Medicine, item.medicine_id)
        items_resp.append(
            PrescriptionItemResponse(
                id=item.id,
                medicine_id=item.medicine_id,
                medicine_name=f"{med.name} ({med.strength})" if med is not None else None,
                dosage_instructions=item.dosage_instructions,
                route=item.route,
                frequency=item.frequency,
                duration_days=item.duration_days,
                quantity=item.quantity,
            )
        )
    return PrescriptionResponse(
        id=rx.id,
        patient_id=rx.patient_id,
        encounter_id=rx.encounter_id,
        prescriber_id=rx.prescriber_id,
        status=rx.status,
        allergy_warnings=list(rx.allergy_warnings),
        notes=rx.notes,
        authorized_at=rx.authorized_at,
        dispensed_at=rx.dispensed_at,
        version=rx.version,
        items=items_resp,
    )


def _check_allergy_conflicts(
    patient: Patient,
    medicines: list[Medicine],
) -> list[dict[str, Any]]:
    """လူနာ၏ Allergy နှင့် ရွေးချယ်ထားသော ဆေးဝါးများ တိုက်ဆိုင်စစ်ဆေးခြင်း (FR-EMR-009, TC-007)။"""
    warnings: list[dict[str, Any]] = []
    active_allergies = [a for a in patient.allergies if not a.is_deleted]
    for allergy in active_allergies:
        allergen_norm = allergy.normalized_allergen
        related_terms = {allergen_norm}
        for group_key, members in ALLERGY_CLASS_SYNONYMS.items():
            if allergen_norm == group_key or allergen_norm in members:
                related_terms.update(members)
                related_terms.add(group_key)

        for med in medicines:
            med_text = f"{med.name} {med.generic_name}".lower()
            if any(term in med_text for term in related_terms if len(term) >= 3):
                warnings.append(
                    {
                        "medicine_id": str(med.id),
                        "medicine_name": med.name,
                        "generic_name": med.generic_name,
                        "allergen_name": allergy.allergen_name,
                        "severity": allergy.severity,
                        "message": (
                            f"Clinical Warning: လူနာတွင် '{allergy.allergen_name}' ({allergy.severity}) "
                            f"Allergy ရှိပြီး '{med.name}' နှင့် ဆက်စပ်နိုင်ချေရှိပါသည်။ "
                            "ဤသတိပေးချက်သည် ဆရာဝန်၏ စိစစ်ဆုံးဖြတ်မှုနေရာတွင် အစားထိုးအာမခံချက် မဟုတ်ပါ။"
                        ),
                    }
                )
    return warnings


def list_medicines(
    db: Session,
    actor: AuthenticatedUser,
    low_stock_only: bool = False,
) -> list[MedicineResponse]:
    """Medicine Catalog နှင့် Stock/Batch ကြည့်ရှုခြင်း (FR-PHARM-001, 005)။"""
    if not actor.has_role(ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST):
        raise AppError(status_code=403, code="FORBIDDEN", message="ဆေးဝါး Catalog ကြည့်ရှုခွင့်မရှိပါ။")

    stmt = select(Medicine).where(Medicine.is_deleted.is_(False)).order_by(Medicine.name)
    rows = db.scalars(stmt).all()
    if low_stock_only:
        rows = [m for m in rows if m.stock_qty <= m.reorder_level]
    return [_to_medicine_response(m) for m in rows]


def create_medicine(
    db: Session,
    actor: AuthenticatedUser,
    payload: MedicineCreateRequest,
) -> MedicineResponse:
    """Admin မှ ဆေးဝါးအသစ် ထည့်သွင်းခြင်း (FR-PHARM-001, 002)။"""
    if not actor.has_role(ROLE_ADMIN):
        raise AppError(status_code=403, code="FORBIDDEN", message="Admin သာ ဆေးဝါး Catalog ပြင်ဆင်နိုင်ပါသည်။")

    med = Medicine(
        name=payload.name,
        generic_name=payload.generic_name,
        strength=payload.strength,
        formulation=payload.formulation,
        unit=payload.unit,
        unit_price=payload.unit_price.quantize(Decimal("0.01")),
        stock_qty=payload.initial_stock_qty,
        reorder_level=payload.reorder_level,
    )
    db.add(med)
    db.flush()

    db.add(StockBalance(medicine_id=med.id, available_qty=payload.initial_stock_qty))
    if payload.initial_stock_qty > 0:
        batch = MedicineBatch(
            medicine_id=med.id,
            batch_number=payload.batch_number or "INIT-001",
            expiry_date=payload.expiry_date or date(2028, 12, 31),
            batch_qty=payload.initial_stock_qty,
        )
        db.add(batch)
        db.flush()
        db.add(
            InventoryTransaction(
                medicine_id=med.id,
                batch_id=batch.id,
                actor_id=actor.id,
                txn_type="RESTOCK",
                qty_delta=payload.initial_stock_qty,
                balance_after=med.stock_qty,
                reason="Initial catalog stock",
            )
        )

    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="MEDICINE_CREATED",
        entity_type="MEDICINE",
        entity_id=med.id,
        before_after={"name": med.name, "unit_price": str(med.unit_price), "stock_qty": med.stock_qty},
    )
    db.commit()
    db.refresh(med)
    return _to_medicine_response(med)


def update_medicine(
    db: Session,
    actor: AuthenticatedUser,
    medicine_id: UUID,
    payload: MedicineUpdateRequest,
) -> MedicineResponse:
    """Admin မှ ဆေးဝါး Catalog အချက်အလက် ပြင်ဆင်ခြင်း။"""
    if not actor.has_role(ROLE_ADMIN):
        raise AppError(status_code=403, code="FORBIDDEN", message="Admin သာ ပြင်ဆင်နိုင်ပါသည်။")
    med = db.get(Medicine, medicine_id)
    if med is None or med.is_deleted:
        raise AppError(status_code=404, code="MEDICINE_NOT_FOUND", message="ဆေးဝါးမတွေ့ရှိပါ။")

    if payload.name is not None:
        med.name = payload.name
    if payload.generic_name is not None:
        med.generic_name = payload.generic_name
    if payload.strength is not None:
        med.strength = payload.strength
    if payload.formulation is not None:
        med.formulation = payload.formulation
    if payload.unit is not None:
        med.unit = payload.unit
    if payload.unit_price is not None:
        med.unit_price = payload.unit_price.quantize(Decimal("0.01"))
    if payload.reorder_level is not None:
        med.reorder_level = payload.reorder_level

    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="MEDICINE_UPDATED",
        entity_type="MEDICINE",
        entity_id=med.id,
    )
    db.commit()
    db.refresh(med)
    return _to_medicine_response(med)


def soft_delete_medicine(
    db: Session,
    actor: AuthenticatedUser,
    medicine_id: UUID,
) -> dict[str, str]:
    """Admin မှ ဆေးဝါး Catalog Soft Delete ပြုလုပ်ခြင်း။"""
    if not actor.has_role(ROLE_ADMIN):
        raise AppError(status_code=403, code="FORBIDDEN", message="Admin သာ ဖျက်နိုင်ပါသည်။")
    med = db.get(Medicine, medicine_id)
    if med is None or med.is_deleted:
        raise AppError(status_code=404, code="MEDICINE_NOT_FOUND", message="ဆေးဝါးမတွေ့ရှိပါ။")
    med.is_deleted = True
    med.deleted_at = datetime.now(UTC)
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="MEDICINE_DELETED",
        entity_type="MEDICINE",
        entity_id=med.id,
    )
    db.commit()
    return {"status": "deleted", "medicine_id": str(med.id)}


def restock_medicine(
    db: Session,
    actor: AuthenticatedUser,
    payload: RestockRequest,
) -> MedicineResponse:
    """Batch & Expiry ပါဝင်သော Stock ဖြည့်တင်းမှု Ledger (FR-PHARM-003, 006)။"""
    if not actor.has_role(ROLE_ADMIN):
        raise AppError(status_code=403, code="FORBIDDEN", message="Admin သာ Restock လုပ်နိုင်ပါသည်။")
    med = db.get(Medicine, payload.medicine_id)
    if med is None or med.is_deleted:
        raise AppError(status_code=404, code="MEDICINE_NOT_FOUND", message="ဆေးဝါးမတွေ့ရှိပါ။")

    batch = db.scalar(
        select(MedicineBatch).where(
            MedicineBatch.medicine_id == med.id,
            MedicineBatch.batch_number == payload.batch_number,
        )
    )
    if batch is None:
        batch = MedicineBatch(
            medicine_id=med.id,
            batch_number=payload.batch_number,
            expiry_date=payload.expiry_date,
            batch_qty=payload.quantity,
        )
        db.add(batch)
        db.flush()
    else:
        if batch.batch_qty > 0 and batch.expiry_date != payload.expiry_date:
            raise AppError(
                status_code=409,
                code="BATCH_EXPIRY_MISMATCH",
                message="တူညီသော Batch number အတွက် Expiry date မတူညီပါ；Batch number အသစ်အသုံးပြုပါ။",
            )
        batch.batch_qty += payload.quantity
        batch.expiry_date = payload.expiry_date

    before_qty = med.stock_qty
    med.stock_qty += payload.quantity
    sb = db.get(StockBalance, med.id)
    if sb is None:
        db.add(StockBalance(medicine_id=med.id, available_qty=med.stock_qty))
    else:
        sb.available_qty = med.stock_qty

    db.add(
        InventoryTransaction(
            medicine_id=med.id,
            batch_id=batch.id,
            actor_id=actor.id,
            txn_type="RESTOCK",
            qty_delta=payload.quantity,
            balance_after=med.stock_qty,
            reason=payload.reason,
        )
    )
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="STOCK_RESTOCKED",
        entity_type="MEDICINE",
        entity_id=med.id,
        before_after={"before": before_qty, "after": med.stock_qty, "batch": payload.batch_number},
    )
    db.commit()
    db.refresh(med)
    return _to_medicine_response(med)


def adjust_medicine_stock(
    db: Session,
    actor: AuthenticatedUser,
    payload: StockAdjustRequest,
) -> MedicineResponse:
    """Audited Stock Adjustment (Before/After + Reason ပါ) (FR-PHARM-003, 010)။"""
    if not actor.has_role(ROLE_ADMIN):
        raise AppError(status_code=403, code="FORBIDDEN", message="Admin သာ Stock Adjust လုပ်နိုင်ပါသည်။")

    med = db.get(Medicine, payload.medicine_id)
    if med is None or med.is_deleted:
        raise AppError(status_code=404, code="MEDICINE_NOT_FOUND", message="ဆေးဝါးမတွေ့ရှိပါ။")

    new_qty = med.stock_qty + payload.qty_delta
    if new_qty < 0:
        raise AppError(
            status_code=409,
            code="NEGATIVE_STOCK_FORBIDDEN",
            message="Stock balance သည် သုညအောက် မကျနိုင်ပါ။",
        )

    if payload.batch_id is not None:
        batch = db.get(MedicineBatch, payload.batch_id)
        if batch is None or batch.medicine_id != med.id:
            raise AppError(status_code=404, code="BATCH_NOT_FOUND", message="Batch မတွေ့ရှိပါ။")
        if batch.batch_qty + payload.qty_delta < 0:
            raise AppError(
                status_code=409,
                code="NEGATIVE_BATCH_FORBIDDEN",
                message="Batch quantity သည် သုညအောက် မကျနိုင်ပါ။",
            )
        batch.batch_qty += payload.qty_delta

    before_qty = med.stock_qty
    med.stock_qty = new_qty
    sb = db.get(StockBalance, med.id)
    if sb is None:
        db.add(StockBalance(medicine_id=med.id, available_qty=new_qty))
    else:
        sb.available_qty = new_qty

    db.add(
        InventoryTransaction(
            medicine_id=med.id,
            batch_id=payload.batch_id,
            actor_id=actor.id,
            txn_type="ADJUST",
            qty_delta=payload.qty_delta,
            balance_after=new_qty,
            reason=payload.reason,
        )
    )
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="STOCK_ADJUSTED",
        entity_type="MEDICINE",
        entity_id=med.id,
        before_after={"before": before_qty, "after": new_qty, "reason": payload.reason},
    )
    db.commit()
    db.refresh(med)
    return _to_medicine_response(med)


def list_inventory_transactions(
    db: Session,
    actor: AuthenticatedUser,
    medicine_id: UUID | None = None,
) -> list[InventoryTransactionResponse]:
    """Inventory Ledger Transactions ကြည့်ရှုခြင်း။"""
    if not actor.has_role(ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE):
        raise AppError(status_code=403, code="FORBIDDEN", message="ကြည့်ရှုခွင့်မရှိပါ။")
    stmt = select(InventoryTransaction).order_by(InventoryTransaction.created_at.desc()).limit(200)
    if medicine_id is not None:
        stmt = stmt.where(InventoryTransaction.medicine_id == medicine_id)
    rows = db.scalars(stmt).all()
    return [InventoryTransactionResponse.model_validate(r) for r in rows]


def create_prescription(
    db: Session,
    actor: AuthenticatedUser,
    payload: PrescriptionCreateRequest,
) -> PrescriptionResponse:
    """Doctor တစ်ဦးတည်းသာ ဆေးညွှန်း ဖန်တီးနိုင်ခြင်း + Allergy Cross-Check (FR-RX-001..003, TC-007, TC-026)။"""
    if not actor.has_role(ROLE_DOCTOR):
        record_audit_log(
            db=db,
            actor_id=actor.id,
            action="PRESCRIPTION_CREATE_FORBIDDEN",
            entity_type="PRESCRIPTION",
            before_after={"roles": sorted(actor.roles)},
        )
        db.commit()
        raise AppError(
            status_code=403,
            code="FORBIDDEN_DOCTOR_ONLY",
            message="Doctor များသာ ဆေးညွှန်း ဖန်တီးခွင့်ရှိပါသည်။",
        )

    patient = db.get(Patient, payload.patient_id)
    if patient is None or patient.is_deleted:
        raise AppError(status_code=404, code="PATIENT_NOT_FOUND", message="လူနာမတွေ့ရှိပါ။")
    enc = db.get(ClinicalEncounter, payload.encounter_id)
    if enc is None or enc.is_deleted or enc.patient_id != patient.id:
        raise AppError(
            status_code=404,
            code="ENCOUNTER_NOT_FOUND",
            message="သက်ဆိုင်ရာ Clinical Encounter မတွေ့ရှိပါ။",
        )

    medicines: list[Medicine] = []
    for item in payload.items:
        med = db.get(Medicine, item.medicine_id)
        if med is None or med.is_deleted:
            raise AppError(
                status_code=404,
                code="MEDICINE_NOT_FOUND",
                message=f"ဆေးဝါး {item.medicine_id} မတွေ့ရှိပါ။",
            )
        medicines.append(med)

    allergy_warnings = _check_allergy_conflicts(patient, medicines)
    rx_id = payload.id or uuid4()
    if payload.id is not None and db.get(Prescription, rx_id) is not None:
        raise AppError(
            status_code=409,
            code="PRESCRIPTION_ID_EXISTS",
            message="ဤ Prescription UUID ရှိပြီးသား ဖြစ်ပါသည်။",
        )
    status = "AUTHORIZED" if payload.authorize_immediately else "DRAFT"
    auth_at = datetime.now(UTC) if payload.authorize_immediately else None

    rx = Prescription(
        id=rx_id,
        patient_id=patient.id,
        encounter_id=enc.id,
        prescriber_id=actor.id,
        status=status,
        allergy_warnings=allergy_warnings,
        notes=payload.notes,
        authorized_at=auth_at,
        version=1,
    )
    db.add(rx)
    db.flush()

    for item in payload.items:
        db.add(
            PrescriptionItem(
                prescription_id=rx.id,
                medicine_id=item.medicine_id,
                dosage_instructions=item.dosage_instructions,
                route=item.route,
                frequency=item.frequency,
                duration_days=item.duration_days,
                quantity=item.quantity,
            )
        )

    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="PRESCRIPTION_CREATED",
        entity_type="PRESCRIPTION",
        entity_id=rx.id,
        before_after={
            "status": rx.status,
            "allergy_warning_count": len(allergy_warnings),
        },
    )
    record_sync_change(
        db=db,
        entity_type="PRESCRIPTION",
        entity_id=rx.id,
        operation="UPSERT",
        version=rx.version,
        payload_snapshot={
            "id": str(rx.id),
            "patient_id": str(rx.patient_id),
            "encounter_id": str(rx.encounter_id),
            "status": rx.status,
            "version": rx.version,
        },
    )
    db.commit()
    db.refresh(rx)
    return _to_prescription_response(db, rx)


def list_patient_prescriptions(
    db: Session,
    actor: AuthenticatedUser,
    patient_id: UUID,
) -> list[PrescriptionResponse]:
    """Doctor, Nurse (Read-only) နှင့် ကိုယ်ပိုင် Patient တို့ Prescription History ကြည့်ရှုခြင်း (FR-RX-005)။"""
    if actor.has_role(ROLE_RECEPTIONIST) and not actor.has_role(ROLE_DOCTOR, ROLE_NURSE):
        raise AppError(
            status_code=403,
            code="FORBIDDEN",
            message="Receptionist များ ဆေးညွှန်းမှတ်တမ်း ကြည့်ရှုခွင့်မရှိပါ။",
        )
    patient = db.get(Patient, patient_id)
    if patient is None or patient.is_deleted:
        raise AppError(status_code=404, code="PATIENT_NOT_FOUND", message="လူနာမတွေ့ရှိပါ။")

    if actor.has_role(ROLE_PATIENT) and not actor.has_role(ROLE_DOCTOR, ROLE_NURSE):
        if patient.user_id != actor.id:
            raise AppError(status_code=403, code="FORBIDDEN_PATIENT_SCOPE", message="ကြည့်ရှုခွင့်မရှိပါ။")
    elif not actor.has_role(ROLE_DOCTOR, ROLE_NURSE, ROLE_PATIENT):
        raise AppError(status_code=403, code="FORBIDDEN", message="ကြည့်ရှုခွင့်မရှိပါ။")

    rows = db.scalars(
        select(Prescription)
        .where(Prescription.patient_id == patient_id, Prescription.is_deleted.is_(False))
        .order_by(Prescription.created_at.desc())
    ).all()
    return [_to_prescription_response(db, r) for r in rows]


def authorize_prescription(
    db: Session,
    actor: AuthenticatedUser,
    prescription_id: UUID,
) -> PrescriptionResponse:
    """Doctor မှ DRAFT/PENDING_SYNC ဆေးညွှန်းကို AUTHORIZED ပြုလုပ်ခြင်း (FR-RX-001, TC-026)။"""
    if not actor.has_role(ROLE_DOCTOR):
        raise AppError(
            status_code=403,
            code="FORBIDDEN_DOCTOR_ONLY",
            message="Doctor များသာ ဆေးညွှန်း Authorize လုပ်ခွင့်ရှိပါသည်။",
        )
    rx = db.get(Prescription, prescription_id)
    if rx is None or rx.is_deleted:
        raise AppError(status_code=404, code="PRESCRIPTION_NOT_FOUND", message="ဆေးညွှန်းမတွေ့ရှိပါ။")
    if rx.status not in ("DRAFT", "PENDING_SYNC", "REJECTED_INSUFFICIENT_STOCK"):
        raise AppError(
            status_code=409,
            code="INVALID_PRESCRIPTION_STATUS",
            message=f"{rx.status} အခြေအနေရှိ ဆေးညွှန်းကို Authorize လုပ်၍မရပါ။",
        )
    rx.status = "AUTHORIZED"
    rx.authorized_at = datetime.now(UTC)
    rx.version += 1
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="PRESCRIPTION_AUTHORIZED",
        entity_type="PRESCRIPTION",
        entity_id=rx.id,
    )
    record_sync_change(
        db=db,
        entity_type="PRESCRIPTION",
        entity_id=rx.id,
        operation="UPSERT",
        version=rx.version,
        payload_snapshot={
            "id": str(rx.id),
            "patient_id": str(rx.patient_id),
            "encounter_id": str(rx.encounter_id),
            "status": rx.status,
            "version": rx.version,
        },
    )
    db.commit()
    db.refresh(rx)
    return _to_prescription_response(db, rx)


def dispense_prescription(
    db: Session,
    actor: AuthenticatedUser,
    payload: DispenseRequest,
) -> PrescriptionResponse:
    """Deadlock-free (`medicine_id` UUID ascending `FOR UPDATE`) ACID Stock Deduction (FR-PHARM-007, 008, TC-008)။"""
    if not actor.has_role(ROLE_DOCTOR, ROLE_NURSE):
        raise AppError(
            status_code=403,
            code="FORBIDDEN_DISPENSING",
            message="Doctor သို့မဟုတ် Nurse များသာ ဆေးထုတ်ပေးနိုင်ပါသည်။",
        )

    rx = db.get(Prescription, payload.prescription_id)
    if rx is None or rx.is_deleted:
        raise AppError(status_code=404, code="PRESCRIPTION_NOT_FOUND", message="ဆေးညွှန်းမတွေ့ရှိပါ။")
    if rx.status != "AUTHORIZED":
        raise AppError(
            status_code=409,
            code="PRESCRIPTION_NOT_AUTHORIZED",
            message="AUTHORIZED ဖြစ်ပြီးသား ဆေးညွှန်းကိုသာ ထုတ်ပေးနိုင်ပါသည်။",
        )
    if not rx.items:
        raise AppError(
            status_code=422,
            code="EMPTY_PRESCRIPTION",
            message="ဆေးဝါး Item မပါဝင်သော ဆေးညွှန်းကို ထုတ်ပေး၍မရပါ။",
        )

    today = date.today()
    sorted_medicine_ids = sorted({item.medicine_id for item in rx.items}, key=lambda x: str(x))

    try:
        # Deadlock ကာကွယ်ရန် medicine_id UUID ascending order ဖြင့် SELECT ... FOR UPDATE Lock ချခြင်း
        locked_meds: dict[UUID, Medicine] = {}
        for med_id in sorted_medicine_ids:
            med = db.scalar(
                select(Medicine).where(Medicine.id == med_id).with_for_update()
            )
            if med is None or med.is_deleted:
                raise AppError(
                    status_code=404,
                    code="MEDICINE_NOT_FOUND",
                    message=f"ဆေးဝါး {med_id} မတွေ့ရှိပါ။",
                )
            locked_meds[med_id] = med

        # Item တစ်ခုချင်းစီအတွက် Stock နှင့် Non-Expired Batch စစ်ဆေးနှုတ်ယူခြင်း
        for item in rx.items:
            med = locked_meds[item.medicine_id]
            if med.stock_qty < item.quantity:
                raise AppError(
                    status_code=409,
                    code="INSUFFICIENT_STOCK",
                    message=f"'{med.name}' လက်ကျန်မလုံလောက်ပါ (လိုအပ်: {item.quantity}, ရှိ: {med.stock_qty})။",
                )

            override_batch_id = payload.batch_overrides.get(med.id)
            if override_batch_id is not None:
                batch = db.scalar(
                    select(MedicineBatch)
                    .where(
                        MedicineBatch.id == override_batch_id,
                        MedicineBatch.medicine_id == med.id,
                    )
                    .with_for_update()
                )
                if batch is None:
                    raise AppError(status_code=404, code="BATCH_NOT_FOUND", message="Batch မတွေ့ရှိပါ။")
                if batch.expiry_date < today:
                    raise AppError(
                        status_code=409,
                        code="EXPIRED_BATCH",
                        message=f"Batch '{batch.batch_number}' သည် သက်တမ်းကုန်ဆုံးနေပါပြီ။",
                    )
                if batch.batch_qty < item.quantity:
                    raise AppError(
                        status_code=409,
                        code="INSUFFICIENT_BATCH_STOCK",
                        message=f"Batch '{batch.batch_number}' လက်ကျန်မလုံလောက်ပါ။",
                    )
                selected_allocations = [(batch, item.quantity)]
            else:
                # FEFO (First-Expired-First-Out) ဖြင့် သက်တမ်းမကုန်သေးသော Batches များမှ နှုတ်ယူခြင်း
                valid_batches = db.scalars(
                    select(MedicineBatch)
                    .where(
                        MedicineBatch.medicine_id == med.id,
                        MedicineBatch.batch_qty > 0,
                        MedicineBatch.expiry_date >= today,
                    )
                    .order_by(MedicineBatch.expiry_date.asc())
                    .with_for_update()
                ).all()

                # Batch record များ ရှိနေပါက သက်တမ်းမကုန်သေးသော Batch stock လုံလောက်မှု မဖြစ်မနေ စစ်ဆေးသည်
                all_batches_count = len(med.batches)
                if all_batches_count > 0:
                    valid_total = sum(b.batch_qty for b in valid_batches)
                    if valid_total < item.quantity:
                        raise AppError(
                            status_code=409,
                            code="EXPIRED_OR_INSUFFICIENT_BATCH",
                            message=f"'{med.name}' အတွက် သက်တမ်းမကုန်သေးသော Batch လက်ကျန် မလုံလောက်ပါ။",
                        )
                    remaining = item.quantity
                    selected_allocations = []
                    for b in valid_batches:
                        if remaining <= 0:
                            break
                        take = min(b.batch_qty, remaining)
                        selected_allocations.append((b, take))
                        remaining -= take
                else:
                    selected_allocations = []

            med.stock_qty -= item.quantity
            sb = db.get(StockBalance, med.id)
            if sb is not None:
                sb.available_qty = med.stock_qty

            if selected_allocations:
                for batch, take in selected_allocations:
                    batch.batch_qty -= take
                    db.add(
                        InventoryTransaction(
                            medicine_id=med.id,
                            batch_id=batch.id,
                            prescription_id=rx.id,
                            actor_id=actor.id,
                            txn_type="DISPENSE",
                            qty_delta=-take,
                            balance_after=med.stock_qty,
                            reason=f"Dispensed Rx {rx.id} (Batch {batch.batch_number})",
                        )
                    )
            else:
                db.add(
                    InventoryTransaction(
                        medicine_id=med.id,
                        batch_id=None,
                        prescription_id=rx.id,
                        actor_id=actor.id,
                        txn_type="DISPENSE",
                        qty_delta=-item.quantity,
                        balance_after=med.stock_qty,
                        reason=f"Dispensed Rx {rx.id}",
                    )
                )

        rx.status = "DISPENSED"
        rx.dispensed_at = datetime.now(UTC)
        rx.version += 1
        db.add(
            DispensingRecord(
                prescription_id=rx.id,
                dispensed_by=actor.id,
                status="DISPENSED",
                notes=payload.notes,
            )
        )
        record_audit_log(
            db=db,
            actor_id=actor.id,
            action="PRESCRIPTION_DISPENSED",
            entity_type="PRESCRIPTION",
            entity_id=rx.id,
        )
        record_sync_change(
            db=db,
            entity_type="PRESCRIPTION",
            entity_id=rx.id,
            operation="UPSERT",
            version=rx.version,
            payload_snapshot={
                "id": str(rx.id),
                "patient_id": str(rx.patient_id),
                "encounter_id": str(rx.encounter_id),
                "status": rx.status,
                "version": rx.version,
            },
        )
        db.commit()
    except AppError:
        # FR-PHARM-008 / TC-008: မည်သည့်အဆင့်မဆို ကျရှုံးပါက Transaction တစ်ခုလုံး Rollback (Partial update 0)
        db.rollback()
        raise

    db.refresh(rx)
    return _to_prescription_response(db, rx)


def void_prescription(
    db: Session,
    actor: AuthenticatedUser,
    prescription_id: UUID,
    payload: PrescriptionVoidRequest,
) -> PrescriptionResponse:
    """Doctor မှ ဆေးညွှန်းပယ်ဖျက်ခြင်း + DISPENSED ဖြစ်ပြီးပါက Compensating VOID_RETURN Ledger (FR-RX-009)။"""
    if not actor.has_role(ROLE_DOCTOR):
        raise AppError(
            status_code=403,
            code="FORBIDDEN_DOCTOR_ONLY",
            message="Doctor များသာ ဆေးညွှန်း Void / Cancel လုပ်နိုင်ပါသည်။",
        )
    rx = db.get(Prescription, prescription_id)
    if rx is None or rx.is_deleted:
        raise AppError(status_code=404, code="PRESCRIPTION_NOT_FOUND", message="ဆေးညွှန်းမတွေ့ရှိပါ။")
    if rx.status == "CANCELLED":
        raise AppError(status_code=409, code="ALREADY_CANCELLED", message="ပယ်ဖျက်ပြီးသား ဖြစ်ပါသည်။")

    was_dispensed = rx.status == "DISPENSED"
    if was_dispensed:
        dispense_txns = db.scalars(
            select(InventoryTransaction).where(
                InventoryTransaction.prescription_id == rx.id,
                InventoryTransaction.txn_type == "DISPENSE",
            )
        ).all()
        for txn in dispense_txns:
            med = db.scalar(
                select(Medicine).where(Medicine.id == txn.medicine_id).with_for_update()
            )
            if med is None:
                continue
            restore_qty = abs(txn.qty_delta)
            med.stock_qty += restore_qty
            sb = db.get(StockBalance, med.id)
            if sb is not None:
                sb.available_qty = med.stock_qty
            if txn.batch_id is not None:
                batch = db.get(MedicineBatch, txn.batch_id)
                if batch is not None:
                    batch.batch_qty += restore_qty
            db.add(
                InventoryTransaction(
                    medicine_id=med.id,
                    batch_id=txn.batch_id,
                    prescription_id=rx.id,
                    actor_id=actor.id,
                    txn_type="VOID_RETURN",
                    qty_delta=restore_qty,
                    balance_after=med.stock_qty,
                    reason=f"Void Rx {rx.id}: {payload.reason}",
                )
            )
        for rec in db.scalars(
            select(DispensingRecord).where(DispensingRecord.prescription_id == rx.id)
        ).all():
            rec.status = "VOIDED"

    rx.status = "CANCELLED"
    rx.version += 1
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="PRESCRIPTION_VOIDED",
        entity_type="PRESCRIPTION",
        entity_id=rx.id,
        before_after={"was_dispensed": was_dispensed, "reason": payload.reason},
    )
    record_sync_change(
        db=db,
        entity_type="PRESCRIPTION",
        entity_id=rx.id,
        operation="UPSERT",
        version=rx.version,
        payload_snapshot={
            "id": str(rx.id),
            "patient_id": str(rx.patient_id),
            "encounter_id": str(rx.encounter_id),
            "status": rx.status,
            "version": rx.version,
        },
    )
    db.commit()
    db.refresh(rx)
    return _to_prescription_response(db, rx)
