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
    ROLE_PHARMACIST,
    ROLE_RECEPTIONIST,
    AppError,
    AuthenticatedUser,
)
from app.controllers import stock_ledger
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
    if med.batches:
        available = sum(b.batch_qty for b in med.batches if stock_ledger.is_dispensable(b, today))
    else:
        available = med.stock_qty
    return MedicineResponse(
        id=med.id,
        name=med.name,
        generic_name=med.generic_name,
        strength=med.strength,
        formulation=med.formulation,
        unit=med.unit,
        unit_price=med.unit_price,
        stock_qty=med.stock_qty,
        available_qty=available,
        reorder_level=med.reorder_level,
        low_stock_alert=available <= med.reorder_level,
        barcode=med.barcode,
        is_otc=med.is_otc,
        is_controlled=med.is_controlled,
        category=med.category,
        batches=[
            BatchResponse(
                id=b.id,
                medicine_id=b.medicine_id,
                batch_number=b.batch_number,
                expiry_date=b.expiry_date,
                batch_qty=b.batch_qty,
                is_expired=b.expiry_date < today,
                is_quarantined=b.is_quarantined,
                cost_price=b.cost_price,
                selling_price=b.selling_price,
                supplier_id=b.supplier_id,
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


INVENTORY_MANAGER_ROLES = (ROLE_ADMIN, ROLE_PHARMACIST)
CATALOG_VIEW_ROLES = (ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_RECEPTIONIST, ROLE_PHARMACIST)


def _ensure_barcode_unique(db: Session, barcode: str | None, exclude_id: UUID | None = None) -> None:
    if barcode is None:
        return
    stmt = select(Medicine).where(Medicine.barcode == barcode)
    if exclude_id is not None:
        stmt = stmt.where(Medicine.id != exclude_id)
    if db.scalar(stmt) is not None:
        raise AppError(
            status_code=409,
            code="BARCODE_EXISTS",
            message=f"Barcode '{barcode}' ကို အခြားဆေးဝါးတွင် အသုံးပြုပြီးဖြစ်ပါသည်။",
        )


def list_medicines(
    db: Session,
    actor: AuthenticatedUser,
    low_stock_only: bool = False,
) -> list[MedicineResponse]:
    """Medicine Catalog နှင့် Stock/Batch ကြည့်ရှုခြင်း (FR-PHARM-001, 005)။"""
    if not actor.has_role(*CATALOG_VIEW_ROLES):
        raise AppError(status_code=403, code="FORBIDDEN", message="ဆေးဝါး Catalog ကြည့်ရှုခွင့်မရှိပါ။")

    stmt = select(Medicine).where(Medicine.is_deleted.is_(False)).order_by(Medicine.name)
    responses = [_to_medicine_response(m) for m in db.scalars(stmt).all()]
    if low_stock_only:
        responses = [r for r in responses if r.low_stock_alert]
    return responses


def get_medicine_by_barcode(
    db: Session,
    actor: AuthenticatedUser,
    barcode: str,
) -> MedicineResponse:
    """Barcode Scan ဖြင့် ဆေးဝါးရှာဖွေခြင်း (FR-INV-011)။"""
    if not actor.has_role(*CATALOG_VIEW_ROLES):
        raise AppError(status_code=403, code="FORBIDDEN", message="ဆေးဝါး Catalog ကြည့်ရှုခွင့်မရှိပါ။")
    med = db.scalar(
        select(Medicine).where(Medicine.barcode == barcode.strip(), Medicine.is_deleted.is_(False))
    )
    if med is None:
        raise AppError(status_code=404, code="MEDICINE_NOT_FOUND", message="Barcode နှင့် ကိုက်ညီသော ဆေးဝါးမတွေ့ရှိပါ။")
    return _to_medicine_response(med)


def create_medicine(
    db: Session,
    actor: AuthenticatedUser,
    payload: MedicineCreateRequest,
) -> MedicineResponse:
    """Admin / Pharmacist မှ ဆေးဝါးအသစ် ထည့်သွင်းခြင်း (FR-PHARM-001, 002, FR-INV-011, 013)။"""
    if not actor.has_role(*INVENTORY_MANAGER_ROLES):
        raise AppError(
            status_code=403,
            code="FORBIDDEN",
            message="Admin သို့မဟုတ် Pharmacist သာ ဆေးဝါး Catalog ပြင်ဆင်နိုင်ပါသည်။",
        )
    _ensure_barcode_unique(db, payload.barcode)

    med = Medicine(
        name=payload.name,
        generic_name=payload.generic_name,
        strength=payload.strength,
        formulation=payload.formulation,
        unit=payload.unit,
        unit_price=payload.unit_price.quantize(Decimal("0.01")),
        stock_qty=0,
        reorder_level=payload.reorder_level,
        barcode=payload.barcode,
        is_otc=payload.is_otc,
        is_controlled=payload.is_controlled,
        category=payload.category,
    )
    db.add(med)
    db.flush()
    stock_ledger.sync_stock_cache(db, med)

    if payload.initial_stock_qty > 0:
        batch = MedicineBatch(
            medicine_id=med.id,
            batch_number=payload.batch_number or "INIT-001",
            expiry_date=payload.expiry_date or date(2028, 12, 31),
            batch_qty=0,
            received_at=datetime.now(UTC),
        )
        db.add(batch)
        db.flush()
        txn = stock_ledger.post_movement(
            db,
            med=med,
            batch=batch,
            qty_delta=payload.initial_stock_qty,
            txn_type=stock_ledger.TXN_RESTOCK,
            actor_id=actor.id,
            reason="Initial catalog stock",
        )
        stock_ledger.record_controlled_entry(
            db, med=med, txn=txn, actor_id=actor.id, note="Initial catalog stock"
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
    """Admin / Pharmacist မှ ဆေးဝါး Catalog အချက်အလက် ပြင်ဆင်ခြင်း။"""
    if not actor.has_role(*INVENTORY_MANAGER_ROLES):
        raise AppError(status_code=403, code="FORBIDDEN", message="Admin သို့မဟုတ် Pharmacist သာ ပြင်ဆင်နိုင်ပါသည်။")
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
    if payload.barcode is not None:
        _ensure_barcode_unique(db, payload.barcode, exclude_id=med.id)
        med.barcode = payload.barcode
    if payload.is_otc is not None:
        med.is_otc = payload.is_otc
    if payload.is_controlled is not None:
        med.is_controlled = payload.is_controlled
    if payload.category is not None:
        med.category = payload.category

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
    """Batch & Expiry ပါဝင်သော Stock ဖြည့်တင်းမှု Ledger (FR-PHARM-003, 006, FR-INV-004)။"""
    if not actor.has_role(*INVENTORY_MANAGER_ROLES):
        raise AppError(status_code=403, code="FORBIDDEN", message="Admin သို့မဟုတ် Pharmacist သာ Restock လုပ်နိုင်ပါသည်။")
    if payload.expiry_date < date.today():
        raise AppError(
            status_code=422,
            code="EXPIRED_BATCH_RECEIPT",
            message="သက်တမ်းကုန်ဆုံးပြီးသော Batch ကို လက်ခံ၍မရပါ။",
        )
    try:
        med = stock_ledger.lock_medicine(db, payload.medicine_id)
        batch = db.scalar(
            select(MedicineBatch)
            .where(
                MedicineBatch.medicine_id == med.id,
                MedicineBatch.batch_number == payload.batch_number,
            )
            .with_for_update()
        )
        if batch is None:
            batch = MedicineBatch(
                medicine_id=med.id,
                batch_number=payload.batch_number,
                expiry_date=payload.expiry_date,
                batch_qty=0,
                cost_price=payload.cost_price,
                received_at=datetime.now(UTC),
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
            batch.expiry_date = payload.expiry_date
            batch.is_quarantined = False
            if payload.cost_price is not None:
                batch.cost_price = payload.cost_price

        before_qty = med.stock_qty
        txn = stock_ledger.post_movement(
            db,
            med=med,
            batch=batch,
            qty_delta=payload.quantity,
            txn_type=stock_ledger.TXN_RESTOCK,
            actor_id=actor.id,
            reason=payload.reason,
        )
        stock_ledger.record_controlled_entry(
            db, med=med, txn=txn, actor_id=actor.id, note=payload.reason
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
    except AppError:
        db.rollback()
        raise
    db.refresh(med)
    return _to_medicine_response(med)


def adjust_medicine_stock(
    db: Session,
    actor: AuthenticatedUser,
    payload: StockAdjustRequest,
) -> MedicineResponse:
    """Audited Stock Adjustment (Before/After + Reason ပါ) (FR-PHARM-003, 010)။

    `batch_id` မပါသော Negative Adjustment ကို သက်တမ်းအစောဆုံး Batch မှစ၍ ခွဲနှုတ်သည်။
    Batch-tracked ဆေးဝါးအတွက် Positive Adjustment တွင် `batch_id` မဖြစ်မနေ လိုအပ်သည်။
    """
    if not actor.has_role(*INVENTORY_MANAGER_ROLES):
        raise AppError(status_code=403, code="FORBIDDEN", message="Admin သို့မဟုတ် Pharmacist သာ Stock Adjust လုပ်နိုင်ပါသည်။")

    try:
        med = stock_ledger.lock_medicine(db, payload.medicine_id)
        before_qty = med.stock_qty
        if med.stock_qty + payload.qty_delta < 0:
            raise AppError(
                status_code=409,
                code="NEGATIVE_STOCK_FORBIDDEN",
                message="Stock balance သည် သုညအောက် မကျနိုင်ပါ။",
            )

        txns: list[InventoryTransaction] = []
        if payload.batch_id is not None:
            batch = stock_ledger.lock_batch(db, payload.batch_id, med.id)
            txns.append(
                stock_ledger.post_movement(
                    db,
                    med=med,
                    batch=batch,
                    qty_delta=payload.qty_delta,
                    txn_type=stock_ledger.TXN_ADJUST,
                    actor_id=actor.id,
                    reason=payload.reason,
                )
            )
        elif stock_ledger.is_batch_tracked(db, med.id) and payload.qty_delta < 0:
            remaining = -payload.qty_delta
            for batch in stock_ledger.medicine_batches(db, med.id):
                if remaining <= 0:
                    break
                if batch.batch_qty <= 0:
                    continue
                take = min(batch.batch_qty, remaining)
                txns.append(
                    stock_ledger.post_movement(
                        db,
                        med=med,
                        batch=batch,
                        qty_delta=-take,
                        txn_type=stock_ledger.TXN_ADJUST,
                        actor_id=actor.id,
                        reason=payload.reason,
                    )
                )
                remaining -= take
        else:
            # Legacy non-batch stock (သို့) Batch-tracked + positive (BATCH_REQUIRED 422)
            txns.append(
                stock_ledger.post_movement(
                    db,
                    med=med,
                    batch=None,
                    qty_delta=payload.qty_delta,
                    txn_type=stock_ledger.TXN_ADJUST,
                    actor_id=actor.id,
                    reason=payload.reason,
                )
            )
        for txn in txns:
            stock_ledger.record_controlled_entry(
                db, med=med, txn=txn, actor_id=actor.id, note=payload.reason
            )

        record_audit_log(
            db=db,
            actor_id=actor.id,
            action="STOCK_ADJUSTED",
            entity_type="MEDICINE",
            entity_id=med.id,
            before_after={"before": before_qty, "after": med.stock_qty, "reason": payload.reason},
        )
        db.commit()
    except AppError:
        db.rollback()
        raise
    db.refresh(med)
    return _to_medicine_response(med)


def list_inventory_transactions(
    db: Session,
    actor: AuthenticatedUser,
    medicine_id: UUID | None = None,
) -> list[InventoryTransactionResponse]:
    """Inventory Ledger Transactions ကြည့်ရှုခြင်း။"""
    if not actor.has_role(ROLE_ADMIN, ROLE_DOCTOR, ROLE_NURSE, ROLE_PHARMACIST):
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
    """Deadlock-free (`medicine_id` UUID ascending `FOR UPDATE`) ACID FEFO Stock Deduction
    (FR-PHARM-007, 008, FR-INV-005, FR-INV-013, TC-008)။"""
    if not actor.has_role(ROLE_DOCTOR, ROLE_NURSE, ROLE_PHARMACIST):
        raise AppError(
            status_code=403,
            code="FORBIDDEN_DISPENSING",
            message="Doctor, Nurse သို့မဟုတ် Pharmacist များသာ ဆေးထုတ်ပေးနိုင်ပါသည်။",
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
        locked_meds: dict[UUID, Medicine] = {
            med_id: stock_ledger.lock_medicine(db, med_id) for med_id in sorted_medicine_ids
        }

        if any(m.is_controlled for m in locked_meds.values()) and not (payload.notes or "").strip():
            raise AppError(
                status_code=422,
                code="CONTROLLED_NOTE_REQUIRED",
                message="Controlled Drug ထုတ်ပေးရာတွင် Pharmacist မှတ်ချက် (notes) မဖြစ်မနေ လိုအပ်ပါသည်။",
            )

        for item in rx.items:
            med = locked_meds[item.medicine_id]
            override_batch_id = payload.batch_overrides.get(med.id)
            allocations: list[tuple[MedicineBatch, int]]
            if override_batch_id is not None:
                batch = stock_ledger.lock_batch(db, override_batch_id, med.id)
                if batch.expiry_date < today or batch.is_quarantined:
                    raise AppError(
                        status_code=409,
                        code="EXPIRED_BATCH",
                        message=f"Batch '{batch.batch_number}' သည် သက်တမ်းကုန်ဆုံး/Quarantine ဖြစ်နေပါသည်။",
                    )
                if batch.batch_qty < item.quantity:
                    raise AppError(
                        status_code=409,
                        code="INSUFFICIENT_BATCH_STOCK",
                        message=f"Batch '{batch.batch_number}' လက်ကျန်မလုံလောက်ပါ။",
                    )
                allocations = [(batch, item.quantity)]
            else:
                # FEFO (First-Expired-First-Out) - Legacy non-batch ဆေးဝါးအတွက် ဗလာ
                allocations = stock_ledger.allocate_fefo(db, med, item.quantity, today)

            draws: list[tuple[MedicineBatch | None, int]] = (
                [(b, q) for b, q in allocations] if allocations else [(None, item.quantity)]
            )
            for batch_or_none, take in draws:
                label = f" (Batch {batch_or_none.batch_number})" if batch_or_none else ""
                txn = stock_ledger.post_movement(
                    db,
                    med=med,
                    batch=batch_or_none,
                    qty_delta=-take,
                    txn_type=stock_ledger.TXN_DISPENSE,
                    actor_id=actor.id,
                    reason=f"Dispensed Rx {rx.id}{label}",
                    prescription_id=rx.id,
                    reference_type="PRESCRIPTION",
                    reference_id=rx.id,
                )
                stock_ledger.record_controlled_entry(
                    db,
                    med=med,
                    txn=txn,
                    actor_id=actor.id,
                    note=payload.notes or "",
                    patient_id=rx.patient_id,
                    prescription_id=rx.id,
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
    try:
        if was_dispensed:
            dispense_txns = db.scalars(
                select(InventoryTransaction).where(
                    InventoryTransaction.prescription_id == rx.id,
                    InventoryTransaction.txn_type == stock_ledger.TXN_DISPENSE,
                )
            ).all()
            for txn in sorted(dispense_txns, key=lambda t: str(t.medicine_id)):
                med = db.scalar(
                    select(Medicine).where(Medicine.id == txn.medicine_id).with_for_update()
                )
                if med is None:
                    continue
                batch = (
                    stock_ledger.lock_batch(db, txn.batch_id, med.id)
                    if txn.batch_id is not None
                    else None
                )
                return_txn = stock_ledger.post_movement(
                    db,
                    med=med,
                    batch=batch,
                    qty_delta=abs(txn.qty_delta),
                    txn_type=stock_ledger.TXN_VOID_RETURN,
                    actor_id=actor.id,
                    reason=f"Void Rx {rx.id}: {payload.reason}",
                    prescription_id=rx.id,
                    reference_type="PRESCRIPTION",
                    reference_id=rx.id,
                )
                stock_ledger.record_controlled_entry(
                    db,
                    med=med,
                    txn=return_txn,
                    actor_id=actor.id,
                    note=f"Void return: {payload.reason}",
                    patient_id=rx.patient_id,
                    prescription_id=rx.id,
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
    except AppError:
        db.rollback()
        raise
    db.refresh(rx)
    return _to_prescription_response(db, rx)
