"""Batch-as-Source-of-Truth Stock Ledger Helpers (SC-EMR-SRS-004-MY Step 0, FR-INV-005)။

Stock ပြောင်းလဲမှု အားလုံး (Dispense, Receive, Adjust, Write-off, OTC, Stock Take, Void Return)
သည် ဤ Module မှတစ်ဆင့်သာ ဖြတ်သန်းရမည်ဖြစ်ပြီး အောက်ပါ Invariants များကို ထိန်းသိမ်းသည် -

* Batch-tracked ဆေးဝါးအတွက် `Medicine.stock_qty == SUM(MedicineBatch.batch_qty)` (On-hand)
* `StockBalance.available_qty == SUM(batch_qty)` (non-expired, non-quarantined batches သာ)
* Stock ပြောင်းလဲမှုတိုင်း `InventoryTransaction` Ledger row တစ်ကြောင်း ရှိရမည်
"""

from __future__ import annotations

from datetime import date
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config.security import AppError
from app.models.inventory_model import ControlledDrugRegisterEntry
from app.models.pharmacy_model import (
    InventoryTransaction,
    Medicine,
    MedicineBatch,
    StockBalance,
)

# Ledger Transaction Types
TXN_RESTOCK = "RESTOCK"
TXN_RECEIVE = "RECEIVE"
TXN_DISPENSE = "DISPENSE"
TXN_VOID_RETURN = "VOID_RETURN"
TXN_ADJUST = "ADJUST"
TXN_WRITE_OFF = "WRITE_OFF"
TXN_RETURN_SUPPLIER = "RETURN_SUPPLIER"
TXN_OTC_SALE = "OTC_SALE"
TXN_SALE_RETURN = "SALE_RETURN"


def is_dispensable(batch: MedicineBatch, today: date | None = None) -> bool:
    """Batch သည် ထုတ်ပေးနိုင်သော (Qty>0, သက်တမ်းမကုန်, Quarantine မဟုတ်) အခြေအနေ ဟုတ်/မဟုတ်။"""
    ref = today or date.today()
    return batch.batch_qty > 0 and batch.expiry_date >= ref and not batch.is_quarantined


def medicine_batches(db: Session, medicine_id: UUID) -> list[MedicineBatch]:
    """Session identity-map နှင့် ကိုက်ညီသော ဆေးဝါး၏ Batch အားလုံး (Pending changes flush ပြီး)။"""
    db.flush()
    return list(
        db.scalars(
            select(MedicineBatch)
            .where(MedicineBatch.medicine_id == medicine_id)
            .order_by(MedicineBatch.expiry_date.asc(), MedicineBatch.created_at.asc())
        ).all()
    )


def is_batch_tracked(db: Session, medicine_id: UUID) -> bool:
    """ဆေးဝါးတွင် Batch record တစ်ခုခု ရှိ/မရှိ (Legacy non-batch stock ကို ခွဲခြားရန်)။"""
    db.flush()
    count = db.scalar(
        select(func.count()).select_from(MedicineBatch).where(
            MedicineBatch.medicine_id == medicine_id
        )
    )
    return bool(count)


def compute_available_qty(db: Session, med: Medicine, today: date | None = None) -> int:
    """Dispensable (non-expired, non-quarantined) Stock ပမာဏ တွက်ချက်ခြင်း။"""
    batches = medicine_batches(db, med.id)
    if not batches:
        return med.stock_qty
    return sum(b.batch_qty for b in batches if is_dispensable(b, today))


def sync_stock_cache(db: Session, med: Medicine, today: date | None = None) -> int:
    """Batch များမှ `Medicine.stock_qty` နှင့် `StockBalance` Cache ကို ပြန်လည်တွက်ချက်ခြင်း။

    Returns: On-hand quantity (`Medicine.stock_qty`)။
    """
    batches = medicine_batches(db, med.id)
    if batches:
        med.stock_qty = sum(b.batch_qty for b in batches)
        available = sum(b.batch_qty for b in batches if is_dispensable(b, today))
    else:
        available = med.stock_qty

    sb = db.get(StockBalance, med.id)
    if sb is None:
        db.add(StockBalance(medicine_id=med.id, available_qty=available))
    else:
        sb.available_qty = available
    return med.stock_qty


def lock_medicine(db: Session, medicine_id: UUID) -> Medicine:
    """`SELECT ... FOR UPDATE` ဖြင့် ဆေးဝါး Row Lock ချခြင်း (Deleted ဆိုပါက 404)။"""
    med = db.scalar(select(Medicine).where(Medicine.id == medicine_id).with_for_update())
    if med is None or med.is_deleted:
        raise AppError(
            status_code=404,
            code="MEDICINE_NOT_FOUND",
            message=f"ဆေးဝါး {medicine_id} မတွေ့ရှိပါ။",
        )
    return med


def lock_batch(db: Session, batch_id: UUID, medicine_id: UUID | None = None) -> MedicineBatch:
    """`SELECT ... FOR UPDATE` ဖြင့် Batch Row Lock ချခြင်း။"""
    stmt = select(MedicineBatch).where(MedicineBatch.id == batch_id)
    if medicine_id is not None:
        stmt = stmt.where(MedicineBatch.medicine_id == medicine_id)
    batch = db.scalar(stmt.with_for_update())
    if batch is None:
        raise AppError(status_code=404, code="BATCH_NOT_FOUND", message="Batch မတွေ့ရှိပါ။")
    return batch


def allocate_fefo(
    db: Session,
    med: Medicine,
    quantity: int,
    today: date | None = None,
) -> list[tuple[MedicineBatch, int]]:
    """FEFO (First-Expiry-First-Out) ဖြင့် Dispensable Batches များမှ ခွဲဝေရွေးချယ်ခြင်း (FR-INV-005)။

    Legacy (Batch မရှိသော) ဆေးဝါးအတွက် ဗလာစာရင်း ပြန်ပေးသည်။
    """
    ref = today or date.today()
    if not is_batch_tracked(db, med.id):
        if med.stock_qty < quantity:
            raise AppError(
                status_code=409,
                code="INSUFFICIENT_STOCK",
                message=(
                    f"'{med.name}' လက်ကျန်မလုံလောက်ပါ "
                    f"(လိုအပ်: {quantity}, ရှိ: {med.stock_qty})။"
                ),
            )
        return []

    valid_batches = db.scalars(
        select(MedicineBatch)
        .where(
            MedicineBatch.medicine_id == med.id,
            MedicineBatch.batch_qty > 0,
            MedicineBatch.expiry_date >= ref,
            MedicineBatch.is_quarantined.is_(False),
        )
        .order_by(MedicineBatch.expiry_date.asc(), MedicineBatch.created_at.asc())
        .with_for_update()
    ).all()

    valid_total = sum(b.batch_qty for b in valid_batches)
    if valid_total < quantity:
        if med.stock_qty < quantity:
            raise AppError(
                status_code=409,
                code="INSUFFICIENT_STOCK",
                message=(
                    f"'{med.name}' လက်ကျန်မလုံလောက်ပါ "
                    f"(လိုအပ်: {quantity}, ရှိ: {med.stock_qty})။"
                ),
            )
        raise AppError(
            status_code=409,
            code="EXPIRED_OR_INSUFFICIENT_BATCH",
            message=f"'{med.name}' အတွက် သက်တမ်းမကုန်သေးသော Batch လက်ကျန် မလုံလောက်ပါ။",
        )

    remaining = quantity
    allocations: list[tuple[MedicineBatch, int]] = []
    for b in valid_batches:
        if remaining <= 0:
            break
        take = min(b.batch_qty, remaining)
        allocations.append((b, take))
        remaining -= take
    return allocations


def post_movement(
    db: Session,
    *,
    med: Medicine,
    batch: MedicineBatch | None,
    qty_delta: int,
    txn_type: str,
    actor_id: UUID,
    reason: str,
    prescription_id: UUID | None = None,
    reference_type: str | None = None,
    reference_id: UUID | None = None,
) -> InventoryTransaction:
    """Stock ပြောင်းလဲမှု တစ်ခုကို Batch → Cache → Ledger အစဉ်လိုက် အက်တမ်မစ် Apply လုပ်ခြင်း။"""
    if qty_delta == 0:
        raise AppError(status_code=422, code="ZERO_MOVEMENT", message="qty_delta သည် သုညမဖြစ်ရပါ။")

    if batch is not None:
        if batch.medicine_id != med.id:
            raise AppError(status_code=404, code="BATCH_NOT_FOUND", message="Batch မတွေ့ရှိပါ။")
        if batch.batch_qty + qty_delta < 0:
            raise AppError(
                status_code=409,
                code="NEGATIVE_BATCH_FORBIDDEN",
                message=f"Batch '{batch.batch_number}' quantity သည် သုညအောက် မကျနိုင်ပါ။",
            )
        batch.batch_qty += qty_delta
    else:
        if is_batch_tracked(db, med.id):
            raise AppError(
                status_code=422,
                code="BATCH_REQUIRED",
                message="Batch-tracked ဆေးဝါးအတွက် Batch သတ်မှတ်ရန် လိုအပ်ပါသည်။",
            )
        if med.stock_qty + qty_delta < 0:
            raise AppError(
                status_code=409,
                code="NEGATIVE_STOCK_FORBIDDEN",
                message="Stock balance သည် သုညအောက် မကျနိုင်ပါ။",
            )
        med.stock_qty += qty_delta

    balance_after = sync_stock_cache(db, med)
    txn = InventoryTransaction(
        medicine_id=med.id,
        batch_id=batch.id if batch is not None else None,
        prescription_id=prescription_id,
        actor_id=actor_id,
        txn_type=txn_type,
        qty_delta=qty_delta,
        balance_after=balance_after,
        reason=reason,
        reference_type=reference_type,
        reference_id=reference_id,
    )
    db.add(txn)
    db.flush()
    return txn


def record_controlled_entry(
    db: Session,
    *,
    med: Medicine,
    txn: InventoryTransaction,
    actor_id: UUID,
    note: str,
    patient_id: UUID | None = None,
    prescription_id: UUID | None = None,
) -> None:
    """Controlled Drug ဖြစ်ပါက Register Entry (Running Balance) ရေးသွင်းခြင်း (FR-INV-013)။"""
    if not med.is_controlled:
        return
    db.add(
        ControlledDrugRegisterEntry(
            medicine_id=med.id,
            batch_id=txn.batch_id,
            inventory_transaction_id=txn.id,
            patient_id=patient_id,
            prescription_id=prescription_id,
            qty_delta=txn.qty_delta,
            balance_after=txn.balance_after,
            actor_id=actor_id,
            note=note,
        )
    )
