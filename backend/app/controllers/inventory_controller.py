"""Pharmacy & Inventory Management Controller (SC-EMR-SRS-004-MY, FR-INV-001..013)။

Suppliers, Purchase Orders, Goods Receipt (GRN), Expiry/Low-stock, Quarantine, Write-off,
Supplier Return, Stock Take, OTC Sale, Controlled Drug Register နှင့် Inventory Reports။
Stock ပြောင်းလဲမှုအားလုံးကို `stock_ledger` မှတစ်ဆင့်သာ ပြုလုပ်သည်။
"""

from __future__ import annotations

import csv
import io
from collections import defaultdict
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config.security import (
    PERM_STOCK_ADJUST_APPROVE,
    ROLE_ADMIN,
    ROLE_CASHIER,
    ROLE_PHARMACIST,
    AppError,
    AuthenticatedUser,
)
from app.controllers import stock_ledger
from app.controllers.admin_controller import record_audit_log
from app.models.inventory_model import (
    ControlledDrugRegisterEntry,
    GoodsReceipt,
    GoodsReceiptItem,
    OtcSale,
    OtcSaleItem,
    PurchaseOrder,
    PurchaseOrderItem,
    StockTake,
    StockTakeLine,
    Supplier,
)
from app.models.patient_model import Patient
from app.models.pharmacy_model import InventoryTransaction, Medicine, MedicineBatch
from app.models.user_model import ClinicSetting
from app.schemas.inventory_schema import (
    ControlledRegisterEntryResponse,
    ExpiryBatchResponse,
    ExpiryBucket,
    ExpiryLossReportResponse,
    ExpiryLossRow,
    GeneratePoFromLowStockRequest,
    GoodsReceiptCreateRequest,
    GoodsReceiptItemResponse,
    GoodsReceiptResponse,
    LowStockResponse,
    MovementReportResponse,
    MovementRow,
    OtcSaleCreateRequest,
    OtcSaleItemResponse,
    OtcSaleResponse,
    PurchaseOrderCreateRequest,
    PurchaseOrderItemResponse,
    PurchaseOrderResponse,
    QuarantineResultResponse,
    StockTakeCountRequest,
    StockTakeCreateRequest,
    StockTakeLineResponse,
    StockTakeResponse,
    SupplierCreateRequest,
    SupplierResponse,
    SupplierReturnRequest,
    SupplierUpdateRequest,
    ValuationReportResponse,
    ValuationRow,
    WriteOffRequest,
)

INVENTORY_ROLES = (ROLE_ADMIN, ROLE_PHARMACIST)
SETTING_MIN_SHELF_LIFE_DAYS = "inventory.min_shelf_life_days"
DEFAULT_MIN_SHELF_LIFE_DAYS = 90
MONEY = Decimal("0.01")


# ============================================================== Helpers


def _require_inventory_role(actor: AuthenticatedUser, *extra_roles: str) -> None:
    if not actor.has_role(*INVENTORY_ROLES, *extra_roles):
        raise AppError(
            status_code=403,
            code="FORBIDDEN_INVENTORY",
            message="Admin သို့မဟုတ် Pharmacist များသာ Inventory လုပ်ဆောင်ချက်များ ပြုလုပ်နိုင်ပါသည်။",
        )


def _next_number(db: Session, column: Any, prefix: str) -> str:
    """`PREFIX-YYYY-000001` ပုံစံ Sequential Document Number ထုတ်ပေးခြင်း။"""
    year_prefix = f"{prefix}-{datetime.now(UTC).year}-"
    latest = db.scalar(select(func.max(column)).where(column.like(f"{year_prefix}%")))
    seq = int(str(latest).rsplit("-", 1)[-1]) + 1 if latest else 1
    return f"{year_prefix}{seq:06d}"


def _get_supplier(db: Session, supplier_id: UUID, *, active_only: bool = True) -> Supplier:
    supplier = db.get(Supplier, supplier_id)
    if supplier is None or (active_only and not supplier.is_active):
        raise AppError(status_code=404, code="SUPPLIER_NOT_FOUND", message="ပေးသွင်းသူ မတွေ့ရှိပါ။")
    return supplier


def _get_medicine(db: Session, medicine_id: UUID) -> Medicine:
    med = db.get(Medicine, medicine_id)
    if med is None or med.is_deleted:
        raise AppError(
            status_code=404, code="MEDICINE_NOT_FOUND", message=f"ဆေးဝါး {medicine_id} မတွေ့ရှိပါ။"
        )
    return med


def _min_shelf_life_days(db: Session) -> int:
    row = db.scalar(
        select(ClinicSetting).where(ClinicSetting.setting_key == SETTING_MIN_SHELF_LIFE_DAYS)
    )
    if row is None:
        return DEFAULT_MIN_SHELF_LIFE_DAYS
    try:
        return max(0, int(row.setting_value))
    except ValueError:
        return DEFAULT_MIN_SHELF_LIFE_DAYS


def _med_label(med: Medicine | None) -> str | None:
    return f"{med.name} ({med.strength})" if med is not None else None


def _expiry_bucket(days: int) -> ExpiryBucket:
    if days < 0:
        return "EXPIRED"
    if days <= 30:
        return "WITHIN_30"
    if days <= 60:
        return "WITHIN_60"
    if days <= 90:
        return "WITHIN_90"
    return "OK"


def rows_to_csv(rows: list[dict[str, Any]]) -> str:
    """Report rows များကို CSV (UTF-8 BOM - Excel မြန်မာစာ ဖတ်ရှုနိုင်ရန်) သို့ ပြောင်းခြင်း။"""
    buffer = io.StringIO()
    buffer.write("\ufeff")
    if rows:
        writer = csv.DictWriter(buffer, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        for row in rows:
            writer.writerow({k: ("" if v is None else str(v)) for k, v in row.items()})
    return buffer.getvalue()


# ============================================================== Suppliers (FR-INV-001)


def list_suppliers(
    db: Session, actor: AuthenticatedUser, include_inactive: bool = False
) -> list[SupplierResponse]:
    _require_inventory_role(actor)
    stmt = select(Supplier).order_by(Supplier.name)
    if not include_inactive:
        stmt = stmt.where(Supplier.is_active.is_(True))
    return [SupplierResponse.model_validate(s) for s in db.scalars(stmt).all()]


def create_supplier(
    db: Session, actor: AuthenticatedUser, payload: SupplierCreateRequest
) -> SupplierResponse:
    _require_inventory_role(actor)
    supplier = Supplier(**payload.model_dump())
    db.add(supplier)
    db.flush()
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="SUPPLIER_CREATED",
        entity_type="SUPPLIER",
        entity_id=supplier.id,
        before_after={"name": supplier.name},
    )
    db.commit()
    db.refresh(supplier)
    return SupplierResponse.model_validate(supplier)


def update_supplier(
    db: Session, actor: AuthenticatedUser, supplier_id: UUID, payload: SupplierUpdateRequest
) -> SupplierResponse:
    _require_inventory_role(actor)
    supplier = _get_supplier(db, supplier_id, active_only=False)
    for key, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(supplier, key, value)
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="SUPPLIER_UPDATED",
        entity_type="SUPPLIER",
        entity_id=supplier.id,
        before_after=payload.model_dump(exclude_unset=True),
    )
    db.commit()
    db.refresh(supplier)
    return SupplierResponse.model_validate(supplier)


# ============================================================== Purchase Orders (FR-INV-002, 007)


def _po_response(db: Session, po: PurchaseOrder) -> PurchaseOrderResponse:
    supplier = db.get(Supplier, po.supplier_id)
    items = [
        PurchaseOrderItemResponse(
            id=i.id,
            medicine_id=i.medicine_id,
            medicine_name=_med_label(db.get(Medicine, i.medicine_id)),
            qty_ordered=i.qty_ordered,
            qty_received=i.qty_received,
            unit_cost=i.unit_cost,
        )
        for i in po.items
    ]
    total = sum((i.unit_cost * i.qty_ordered for i in po.items), Decimal("0.00"))
    return PurchaseOrderResponse(
        id=po.id,
        po_number=po.po_number,
        supplier_id=po.supplier_id,
        supplier_name=supplier.name if supplier else None,
        status=po.status,
        notes=po.notes,
        created_by=po.created_by,
        submitted_at=po.submitted_at,
        created_at=po.created_at,
        total_cost=total.quantize(MONEY),
        items=items,
    )


def _get_po(db: Session, po_id: UUID, *, lock: bool = False) -> PurchaseOrder:
    stmt = select(PurchaseOrder).where(PurchaseOrder.id == po_id)
    if lock:
        stmt = stmt.with_for_update()
    po = db.scalar(stmt)
    if po is None:
        raise AppError(status_code=404, code="PO_NOT_FOUND", message="Purchase Order မတွေ့ရှိပါ။")
    return po


def list_purchase_orders(
    db: Session, actor: AuthenticatedUser, status: str | None = None
) -> list[PurchaseOrderResponse]:
    _require_inventory_role(actor)
    stmt = select(PurchaseOrder).order_by(PurchaseOrder.created_at.desc())
    if status:
        stmt = stmt.where(PurchaseOrder.status == status.upper())
    return [_po_response(db, po) for po in db.scalars(stmt).all()]


def get_purchase_order(db: Session, actor: AuthenticatedUser, po_id: UUID) -> PurchaseOrderResponse:
    _require_inventory_role(actor)
    return _po_response(db, _get_po(db, po_id))


def create_purchase_order(
    db: Session, actor: AuthenticatedUser, payload: PurchaseOrderCreateRequest
) -> PurchaseOrderResponse:
    _require_inventory_role(actor)
    _get_supplier(db, payload.supplier_id)
    po = PurchaseOrder(
        po_number=_next_number(db, PurchaseOrder.po_number, "PO"),
        supplier_id=payload.supplier_id,
        status="DRAFT",
        notes=payload.notes,
        created_by=actor.id,
    )
    for item in payload.items:
        _get_medicine(db, item.medicine_id)
        po.items.append(
            PurchaseOrderItem(
                medicine_id=item.medicine_id,
                qty_ordered=item.qty_ordered,
                unit_cost=item.unit_cost.quantize(MONEY),
            )
        )
    db.add(po)
    db.flush()
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="PO_CREATED",
        entity_type="PURCHASE_ORDER",
        entity_id=po.id,
        before_after={"po_number": po.po_number, "items": len(po.items)},
    )
    db.commit()
    db.refresh(po)
    return _po_response(db, po)


def generate_po_from_low_stock(
    db: Session, actor: AuthenticatedUser, payload: GeneratePoFromLowStockRequest
) -> PurchaseOrderResponse:
    """Low-stock ဆေးဝါးများမှ DRAFT Purchase Order တစ်ခု အလိုအလျောက်ဖန်တီးခြင်း (FR-INV-007)။"""
    _require_inventory_role(actor)
    low = list_low_stock(db, actor)
    if not low:
        raise AppError(
            status_code=409, code="NO_LOW_STOCK", message="Reorder level အောက်ရောက်နေသော ဆေးဝါးမရှိပါ။"
        )
    _get_supplier(db, payload.supplier_id)
    po = PurchaseOrder(
        po_number=_next_number(db, PurchaseOrder.po_number, "PO"),
        supplier_id=payload.supplier_id,
        status="DRAFT",
        notes=payload.notes or "Auto-generated from low-stock alert",
        created_by=actor.id,
    )
    for row in low:
        last_cost = db.scalar(
            select(MedicineBatch.cost_price)
            .where(
                MedicineBatch.medicine_id == row.medicine_id,
                MedicineBatch.cost_price.is_not(None),
            )
            .order_by(MedicineBatch.created_at.desc())
            .limit(1)
        )
        po.items.append(
            PurchaseOrderItem(
                medicine_id=row.medicine_id,
                qty_ordered=row.suggested_order_qty,
                unit_cost=(last_cost or Decimal("0.00")).quantize(MONEY),
            )
        )
    db.add(po)
    db.flush()
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="PO_GENERATED_FROM_LOW_STOCK",
        entity_type="PURCHASE_ORDER",
        entity_id=po.id,
        before_after={"po_number": po.po_number, "items": len(po.items)},
    )
    db.commit()
    db.refresh(po)
    return _po_response(db, po)


def submit_purchase_order(
    db: Session, actor: AuthenticatedUser, po_id: UUID
) -> PurchaseOrderResponse:
    _require_inventory_role(actor)
    po = _get_po(db, po_id, lock=True)
    if po.status != "DRAFT":
        raise AppError(
            status_code=409, code="INVALID_PO_STATUS", message=f"{po.status} PO ကို Submit လုပ်၍မရပါ။"
        )
    po.status = "SUBMITTED"
    po.submitted_at = datetime.now(UTC)
    record_audit_log(
        db=db, actor_id=actor.id, action="PO_SUBMITTED", entity_type="PURCHASE_ORDER", entity_id=po.id
    )
    db.commit()
    db.refresh(po)
    return _po_response(db, po)


def cancel_purchase_order(
    db: Session, actor: AuthenticatedUser, po_id: UUID
) -> PurchaseOrderResponse:
    _require_inventory_role(actor)
    po = _get_po(db, po_id, lock=True)
    if po.status not in ("DRAFT", "SUBMITTED"):
        raise AppError(
            status_code=409,
            code="INVALID_PO_STATUS",
            message=f"{po.status} PO ကို Cancel လုပ်၍မရပါ (လက်ခံပြီးသော ပစ္စည်းရှိသည်)။",
        )
    po.status = "CANCELLED"
    record_audit_log(
        db=db, actor_id=actor.id, action="PO_CANCELLED", entity_type="PURCHASE_ORDER", entity_id=po.id
    )
    db.commit()
    db.refresh(po)
    return _po_response(db, po)


# ============================================================== Goods Receipt (FR-INV-003, 004)


def _grn_response(grn: GoodsReceipt, warnings: list[str] | None = None) -> GoodsReceiptResponse:
    total = sum((i.unit_cost * i.quantity for i in grn.items), Decimal("0.00"))
    return GoodsReceiptResponse(
        id=grn.id,
        grn_number=grn.grn_number,
        purchase_order_id=grn.purchase_order_id,
        supplier_id=grn.supplier_id,
        supplier_invoice_no=grn.supplier_invoice_no,
        received_by=grn.received_by,
        notes=grn.notes,
        received_at=grn.received_at,
        total_cost=total.quantize(MONEY),
        warnings=warnings or [],
        items=[GoodsReceiptItemResponse.model_validate(i) for i in grn.items],
    )


def list_goods_receipts(
    db: Session, actor: AuthenticatedUser, purchase_order_id: UUID | None = None
) -> list[GoodsReceiptResponse]:
    _require_inventory_role(actor)
    stmt = select(GoodsReceipt).order_by(GoodsReceipt.received_at.desc()).limit(200)
    if purchase_order_id is not None:
        stmt = stmt.where(GoodsReceipt.purchase_order_id == purchase_order_id)
    return [_grn_response(g) for g in db.scalars(stmt).all()]


def create_goods_receipt(
    db: Session, actor: AuthenticatedUser, payload: GoodsReceiptCreateRequest
) -> GoodsReceiptResponse:
    """PO (သို့) Ad-hoc ပစ္စည်းလက်ခံခြင်း → Batch ဖန်တီး/ဖြည့် + RECEIVE Ledger (FR-INV-003, 004)။"""
    _require_inventory_role(actor)
    today = date.today()
    min_shelf_days = _min_shelf_life_days(db)
    warnings: list[str] = []

    try:
        po: PurchaseOrder | None = None
        supplier_id = payload.supplier_id
        if payload.purchase_order_id is not None:
            po = _get_po(db, payload.purchase_order_id, lock=True)
            if po.status not in ("SUBMITTED", "PARTIALLY_RECEIVED"):
                raise AppError(
                    status_code=409,
                    code="INVALID_PO_STATUS",
                    message=f"{po.status} PO အတွက် ပစ္စည်းလက်ခံ၍မရပါ (SUBMITTED ဖြစ်ရမည်)။",
                )
            supplier_id = po.supplier_id
        elif supplier_id is not None:
            _get_supplier(db, supplier_id)

        po_items = {i.id: i for i in po.items} if po is not None else {}
        po_items_by_med = {i.medicine_id: i for i in po.items} if po is not None else {}

        grn = GoodsReceipt(
            grn_number=_next_number(db, GoodsReceipt.grn_number, "GRN"),
            purchase_order_id=po.id if po is not None else None,
            supplier_id=supplier_id,
            supplier_invoice_no=payload.supplier_invoice_no,
            received_by=actor.id,
            notes=payload.notes,
        )
        db.add(grn)
        db.flush()

        # Deadlock ကာကွယ်ရန် medicine_id ascending Lock
        locked: dict[UUID, Medicine] = {
            mid: stock_ledger.lock_medicine(db, mid)
            for mid in sorted({i.medicine_id for i in payload.items}, key=str)
        }

        for item in payload.items:
            med = locked[item.medicine_id]
            if item.expiry_date < today:
                raise AppError(
                    status_code=422,
                    code="EXPIRED_BATCH_RECEIPT",
                    message=f"'{med.name}' Batch '{item.batch_number}' သည် သက်တမ်းကုန်ဆုံးပြီးဖြစ်၍ လက်ခံ၍မရပါ။",
                )
            days_left = (item.expiry_date - today).days
            if days_left < min_shelf_days:
                warnings.append(
                    f"SHORT_SHELF_LIFE: '{med.name}' Batch '{item.batch_number}' "
                    f"သက်တမ်း {days_left} ရက်သာ ကျန်ပါသည် (အနည်းဆုံး {min_shelf_days} ရက်)။"
                )

            po_item: PurchaseOrderItem | None = None
            if po is not None:
                if item.purchase_order_item_id is not None:
                    po_item = po_items.get(item.purchase_order_item_id)
                else:
                    po_item = po_items_by_med.get(item.medicine_id)
                if po_item is None or po_item.medicine_id != item.medicine_id:
                    raise AppError(
                        status_code=422,
                        code="PO_ITEM_MISMATCH",
                        message=f"'{med.name}' သည် ဤ Purchase Order တွင် မပါဝင်ပါ။",
                    )
                if po_item.qty_received + item.quantity > po_item.qty_ordered:
                    raise AppError(
                        status_code=409,
                        code="OVER_RECEIPT",
                        message=(
                            f"'{med.name}' မှာယူထားသည်ထက် ပိုလက်ခံ၍မရပါ "
                            f"(မှာ: {po_item.qty_ordered}, ရပြီး: {po_item.qty_received}, "
                            f"ယခု: {item.quantity})။"
                        ),
                    )
                po_item.qty_received += item.quantity

            batch = db.scalar(
                select(MedicineBatch)
                .where(
                    MedicineBatch.medicine_id == med.id,
                    MedicineBatch.batch_number == item.batch_number,
                )
                .with_for_update()
            )
            if batch is None:
                batch = MedicineBatch(
                    medicine_id=med.id,
                    batch_number=item.batch_number,
                    expiry_date=item.expiry_date,
                    batch_qty=0,
                )
                db.add(batch)
                db.flush()
            elif batch.batch_qty > 0 and batch.expiry_date != item.expiry_date:
                raise AppError(
                    status_code=409,
                    code="BATCH_EXPIRY_MISMATCH",
                    message=f"Batch '{item.batch_number}' ၏ Expiry date မတူညီပါ；Batch number အသစ်အသုံးပြုပါ။",
                )
            batch.expiry_date = item.expiry_date
            batch.cost_price = item.unit_cost.quantize(MONEY)
            if item.selling_price is not None:
                batch.selling_price = item.selling_price.quantize(MONEY)
            batch.supplier_id = supplier_id
            batch.is_quarantined = False
            batch.received_at = datetime.now(UTC)

            txn = stock_ledger.post_movement(
                db,
                med=med,
                batch=batch,
                qty_delta=item.quantity,
                txn_type=stock_ledger.TXN_RECEIVE,
                actor_id=actor.id,
                reason=f"Goods receipt {grn.grn_number}",
                reference_type="GOODS_RECEIPT",
                reference_id=grn.id,
            )
            stock_ledger.record_controlled_entry(
                db, med=med, txn=txn, actor_id=actor.id, note=f"Received via {grn.grn_number}"
            )
            grn.items.append(
                GoodsReceiptItem(
                    purchase_order_item_id=po_item.id if po_item is not None else None,
                    medicine_id=med.id,
                    batch_id=batch.id,
                    batch_number=item.batch_number,
                    expiry_date=item.expiry_date,
                    quantity=item.quantity,
                    unit_cost=item.unit_cost.quantize(MONEY),
                )
            )

        if po is not None:
            fully = all(i.qty_received >= i.qty_ordered for i in po.items)
            po.status = "RECEIVED" if fully else "PARTIALLY_RECEIVED"

        record_audit_log(
            db=db,
            actor_id=actor.id,
            action="GOODS_RECEIVED",
            entity_type="GOODS_RECEIPT",
            entity_id=grn.id,
            before_after={
                "grn_number": grn.grn_number,
                "po_id": str(po.id) if po else None,
                "lines": len(payload.items),
                "warnings": len(warnings),
            },
        )
        db.commit()
    except AppError:
        db.rollback()
        raise
    db.refresh(grn)
    return _grn_response(grn, warnings)


# ============================================================== Expiry / Low-stock (FR-INV-006, 007)


def list_expiry(
    db: Session, actor: AuthenticatedUser, within_days: int = 90, include_ok: bool = False
) -> list[ExpiryBatchResponse]:
    _require_inventory_role(actor)
    today = date.today()
    stmt = (
        select(MedicineBatch, Medicine)
        .join(Medicine, Medicine.id == MedicineBatch.medicine_id)
        .where(MedicineBatch.batch_qty > 0, Medicine.is_deleted.is_(False))
        .order_by(MedicineBatch.expiry_date.asc())
    )
    if not include_ok:
        stmt = stmt.where(MedicineBatch.expiry_date <= today + timedelta(days=within_days))
    out: list[ExpiryBatchResponse] = []
    for batch, med in db.execute(stmt).all():
        days = (batch.expiry_date - today).days
        out.append(
            ExpiryBatchResponse(
                batch_id=batch.id,
                medicine_id=med.id,
                medicine_name=f"{med.name} ({med.strength})",
                batch_number=batch.batch_number,
                expiry_date=batch.expiry_date,
                days_to_expiry=days,
                batch_qty=batch.batch_qty,
                is_quarantined=batch.is_quarantined,
                bucket=_expiry_bucket(days),
                value_at_cost=((batch.cost_price or Decimal("0")) * batch.batch_qty).quantize(MONEY),
            )
        )
    return out


def quarantine_expired_batches(db: Session, actor_id: UUID | None = None) -> QuarantineResultResponse:
    """သက်တမ်းကုန် Batch များကို Quarantine သတ်မှတ်ခြင်း (Worker Daily Job + Manual) (FR-INV-006)။"""
    today = date.today()
    batches = db.scalars(
        select(MedicineBatch).where(
            MedicineBatch.expiry_date < today,
            MedicineBatch.is_quarantined.is_(False),
            MedicineBatch.batch_qty > 0,
        )
    ).all()
    affected_meds: set[UUID] = set()
    for b in batches:
        b.is_quarantined = True
        affected_meds.add(b.medicine_id)
    for med_id in affected_meds:
        med = db.get(Medicine, med_id)
        if med is not None:
            stock_ledger.sync_stock_cache(db, med, today)
    if batches and actor_id is not None:
        record_audit_log(
            db=db,
            actor_id=actor_id,
            action="EXPIRED_BATCHES_QUARANTINED",
            entity_type="MEDICINE_BATCH",
            before_after={"count": len(batches)},
        )
    db.commit()
    return QuarantineResultResponse(
        quarantined_batches=len(batches), batch_ids=[b.id for b in batches]
    )


def quarantine_expired_by_user(db: Session, actor: AuthenticatedUser) -> QuarantineResultResponse:
    _require_inventory_role(actor)
    return quarantine_expired_batches(db, actor.id)


def list_low_stock(db: Session, actor: AuthenticatedUser) -> list[LowStockResponse]:
    _require_inventory_role(actor)
    meds = db.scalars(
        select(Medicine).where(Medicine.is_deleted.is_(False)).order_by(Medicine.name)
    ).all()
    out: list[LowStockResponse] = []
    for med in meds:
        available = stock_ledger.compute_available_qty(db, med)
        if available > med.reorder_level:
            continue
        target = max(med.reorder_level * 2, 1)
        suggested = max(target - available, med.reorder_level, 1)
        out.append(
            LowStockResponse(
                medicine_id=med.id,
                medicine_name=f"{med.name} ({med.strength})",
                strength=med.strength,
                available_qty=available,
                on_hand_qty=med.stock_qty,
                reorder_level=med.reorder_level,
                suggested_order_qty=suggested,
            )
        )
    return out


# ============================================================== Write-off / Supplier return (FR-INV-009)


def write_off_stock(db: Session, actor: AuthenticatedUser, payload: WriteOffRequest) -> dict[str, Any]:
    _require_inventory_role(actor)
    try:
        batch_probe = db.get(MedicineBatch, payload.batch_id)
        if batch_probe is None:
            raise AppError(status_code=404, code="BATCH_NOT_FOUND", message="Batch မတွေ့ရှိပါ။")
        med = stock_ledger.lock_medicine(db, batch_probe.medicine_id)
        batch = stock_ledger.lock_batch(db, payload.batch_id, med.id)
        reason = f"{payload.reason_code}: {payload.notes or 'Write-off'}"
        txn = stock_ledger.post_movement(
            db,
            med=med,
            batch=batch,
            qty_delta=-payload.quantity,
            txn_type=stock_ledger.TXN_WRITE_OFF,
            actor_id=actor.id,
            reason=reason,
            reference_type=f"WRITE_OFF_{payload.reason_code}",
        )
        stock_ledger.record_controlled_entry(db, med=med, txn=txn, actor_id=actor.id, note=reason)
        record_audit_log(
            db=db,
            actor_id=actor.id,
            action="STOCK_WRITTEN_OFF",
            entity_type="MEDICINE_BATCH",
            entity_id=batch.id,
            before_after={"qty": payload.quantity, "reason_code": payload.reason_code},
        )
        db.commit()
    except AppError:
        db.rollback()
        raise
    return {
        "status": "written_off",
        "transaction_id": str(txn.id),
        "batch_id": str(batch.id),
        "remaining_batch_qty": batch.batch_qty,
        "on_hand_qty": med.stock_qty,
    }


def return_to_supplier(
    db: Session, actor: AuthenticatedUser, payload: SupplierReturnRequest
) -> dict[str, Any]:
    _require_inventory_role(actor)
    try:
        batch_probe = db.get(MedicineBatch, payload.batch_id)
        if batch_probe is None:
            raise AppError(status_code=404, code="BATCH_NOT_FOUND", message="Batch မတွေ့ရှိပါ။")
        supplier_id = payload.supplier_id or batch_probe.supplier_id
        if supplier_id is not None:
            _get_supplier(db, supplier_id, active_only=False)
        med = stock_ledger.lock_medicine(db, batch_probe.medicine_id)
        batch = stock_ledger.lock_batch(db, payload.batch_id, med.id)
        txn = stock_ledger.post_movement(
            db,
            med=med,
            batch=batch,
            qty_delta=-payload.quantity,
            txn_type=stock_ledger.TXN_RETURN_SUPPLIER,
            actor_id=actor.id,
            reason=f"Return to supplier: {payload.reason}",
            reference_type="SUPPLIER",
            reference_id=supplier_id,
        )
        stock_ledger.record_controlled_entry(
            db, med=med, txn=txn, actor_id=actor.id, note=f"Returned to supplier: {payload.reason}"
        )
        record_audit_log(
            db=db,
            actor_id=actor.id,
            action="STOCK_RETURNED_TO_SUPPLIER",
            entity_type="MEDICINE_BATCH",
            entity_id=batch.id,
            before_after={"qty": payload.quantity, "supplier_id": str(supplier_id) if supplier_id else None},
        )
        db.commit()
    except AppError:
        db.rollback()
        raise
    return {
        "status": "returned",
        "transaction_id": str(txn.id),
        "batch_id": str(batch.id),
        "remaining_batch_qty": batch.batch_qty,
        "on_hand_qty": med.stock_qty,
    }


# ============================================================== Stock Take (FR-INV-008)


def _stock_take_response(db: Session, st: StockTake) -> StockTakeResponse:
    lines: list[StockTakeLineResponse] = []
    total_var = 0
    for ln in st.lines:
        variance = None if ln.counted_qty is None else ln.counted_qty - ln.system_qty
        total_var += variance or 0
        batch = db.get(MedicineBatch, ln.batch_id)
        lines.append(
            StockTakeLineResponse(
                id=ln.id,
                medicine_id=ln.medicine_id,
                medicine_name=_med_label(db.get(Medicine, ln.medicine_id)),
                batch_id=ln.batch_id,
                batch_number=batch.batch_number if batch else None,
                system_qty=ln.system_qty,
                counted_qty=ln.counted_qty,
                variance=variance,
                note=ln.note,
            )
        )
    return StockTakeResponse(
        id=st.id,
        status=st.status,
        notes=st.notes,
        created_by=st.created_by,
        approved_by=st.approved_by,
        submitted_at=st.submitted_at,
        approved_at=st.approved_at,
        created_at=st.created_at,
        total_variance_qty=total_var,
        lines=lines,
    )


def _get_stock_take(db: Session, st_id: UUID, *, lock: bool = False) -> StockTake:
    stmt = select(StockTake).where(StockTake.id == st_id)
    if lock:
        stmt = stmt.with_for_update()
    st = db.scalar(stmt)
    if st is None:
        raise AppError(status_code=404, code="STOCK_TAKE_NOT_FOUND", message="Stock Take မတွေ့ရှိပါ။")
    return st


def list_stock_takes(db: Session, actor: AuthenticatedUser) -> list[StockTakeResponse]:
    _require_inventory_role(actor)
    rows = db.scalars(select(StockTake).order_by(StockTake.created_at.desc()).limit(100)).all()
    return [_stock_take_response(db, st) for st in rows]


def get_stock_take(db: Session, actor: AuthenticatedUser, st_id: UUID) -> StockTakeResponse:
    _require_inventory_role(actor)
    return _stock_take_response(db, _get_stock_take(db, st_id))


def create_stock_take(
    db: Session, actor: AuthenticatedUser, payload: StockTakeCreateRequest
) -> StockTakeResponse:
    _require_inventory_role(actor)
    open_session = db.scalar(
        select(StockTake).where(StockTake.status.in_(("IN_PROGRESS", "SUBMITTED")))
    )
    if open_session is not None:
        raise AppError(
            status_code=409,
            code="STOCK_TAKE_IN_PROGRESS",
            message="ပြီးဆုံးခြင်းမရှိသေးသော Stock Take တစ်ခု ရှိနေပါသည်။",
            details={"stock_take_id": str(open_session.id)},
        )
    stmt = (
        select(MedicineBatch)
        .join(Medicine, Medicine.id == MedicineBatch.medicine_id)
        .where(Medicine.is_deleted.is_(False), MedicineBatch.batch_qty > 0)
        .order_by(Medicine.name, MedicineBatch.expiry_date)
    )
    if payload.medicine_ids:
        stmt = stmt.where(MedicineBatch.medicine_id.in_(payload.medicine_ids))
    batches = db.scalars(stmt).all()
    if not batches:
        raise AppError(
            status_code=409, code="NOTHING_TO_COUNT", message="ရေတွက်ရန် Stock ရှိသော Batch မရှိပါ။"
        )
    st = StockTake(status="IN_PROGRESS", notes=payload.notes, created_by=actor.id)
    for b in batches:
        st.lines.append(
            StockTakeLine(medicine_id=b.medicine_id, batch_id=b.id, system_qty=b.batch_qty)
        )
    db.add(st)
    db.flush()
    record_audit_log(
        db=db,
        actor_id=actor.id,
        action="STOCK_TAKE_STARTED",
        entity_type="STOCK_TAKE",
        entity_id=st.id,
        before_after={"lines": len(st.lines)},
    )
    db.commit()
    db.refresh(st)
    return _stock_take_response(db, st)


def record_stock_take_counts(
    db: Session, actor: AuthenticatedUser, st_id: UUID, payload: StockTakeCountRequest
) -> StockTakeResponse:
    _require_inventory_role(actor)
    st = _get_stock_take(db, st_id, lock=True)
    if st.status != "IN_PROGRESS":
        raise AppError(
            status_code=409, code="INVALID_STOCK_TAKE_STATUS", message=f"{st.status} Stock Take ကို ပြင်၍မရပါ။"
        )
    lines = {ln.id: ln for ln in st.lines}
    for entry in payload.lines:
        line = lines.get(entry.line_id)
        if line is None:
            raise AppError(
                status_code=404, code="STOCK_TAKE_LINE_NOT_FOUND", message=f"Line {entry.line_id} မတွေ့ရှိပါ။"
            )
        line.counted_qty = entry.counted_qty
        line.note = entry.note
    db.commit()
    db.refresh(st)
    return _stock_take_response(db, st)


def submit_stock_take(db: Session, actor: AuthenticatedUser, st_id: UUID) -> StockTakeResponse:
    _require_inventory_role(actor)
    st = _get_stock_take(db, st_id, lock=True)
    if st.status != "IN_PROGRESS":
        raise AppError(
            status_code=409, code="INVALID_STOCK_TAKE_STATUS", message=f"{st.status} Stock Take ကို Submit လုပ်၍မရပါ။"
        )
    uncounted = [ln for ln in st.lines if ln.counted_qty is None]
    if uncounted:
        raise AppError(
            status_code=422,
            code="STOCK_TAKE_INCOMPLETE",
            message=f"ရေတွက်ရန် ကျန်ရှိသော Line {len(uncounted)} ကြောင်း ရှိပါသည်။",
        )
    st.status = "SUBMITTED"
    st.submitted_at = datetime.now(UTC)
    record_audit_log(
        db=db, actor_id=actor.id, action="STOCK_TAKE_SUBMITTED", entity_type="STOCK_TAKE", entity_id=st.id
    )
    db.commit()
    db.refresh(st)
    return _stock_take_response(db, st)


def approve_stock_take(db: Session, actor: AuthenticatedUser, st_id: UUID) -> StockTakeResponse:
    """Four-eyes Approval: `STOCK_ADJUST_APPROVE` ရှိပြီး ရေတွက်သူနှင့် မတူသူသာ Variance Apply (FR-INV-008)။"""
    if not actor.has_permission(PERM_STOCK_ADJUST_APPROVE):
        raise AppError(
            status_code=403,
            code="FORBIDDEN_PERMISSION",
            message="Stock Take အတည်ပြုရန် STOCK_ADJUST_APPROVE Permission လိုအပ်ပါသည်။",
        )
    try:
        st = _get_stock_take(db, st_id, lock=True)
        if st.status != "SUBMITTED":
            raise AppError(
                status_code=409,
                code="INVALID_STOCK_TAKE_STATUS",
                message=f"{st.status} Stock Take ကို Approve လုပ်၍မရပါ။",
            )
        if st.created_by == actor.id:
            raise AppError(
                status_code=403,
                code="SELF_APPROVAL_FORBIDDEN",
                message="Stock Take ဖန်တီးသူကိုယ်တိုင် Approve လုပ်ခွင့်မရှိပါ (Four-eyes principle)။",
            )
        variance_lines = [
            ln for ln in st.lines if ln.counted_qty is not None and ln.counted_qty != ln.system_qty
        ]
        for med_id in sorted({ln.medicine_id for ln in variance_lines}, key=str):
            med = stock_ledger.lock_medicine(db, med_id)
            for ln in [x for x in variance_lines if x.medicine_id == med_id]:
                assert ln.counted_qty is not None
                delta = ln.counted_qty - ln.system_qty
                batch = stock_ledger.lock_batch(db, ln.batch_id, med.id)
                if batch.batch_qty + delta < 0:
                    raise AppError(
                        status_code=409,
                        code="STOCK_MOVED_SINCE_COUNT",
                        message=(
                            f"Batch '{batch.batch_number}' သည် ရေတွက်ပြီးနောက် Stock ပြောင်းလဲသွားသဖြင့် "
                            "Variance Apply လုပ်၍မရပါ；ပြန်လည်ရေတွက်ပါ။"
                        ),
                    )
                txn = stock_ledger.post_movement(
                    db,
                    med=med,
                    batch=batch,
                    qty_delta=delta,
                    txn_type=stock_ledger.TXN_ADJUST,
                    actor_id=actor.id,
                    reason=f"Stock take variance ({ln.note or 'count'})",
                    reference_type="STOCK_TAKE",
                    reference_id=st.id,
                )
                stock_ledger.record_controlled_entry(
                    db, med=med, txn=txn, actor_id=actor.id, note="Stock take variance"
                )
        st.status = "APPROVED"
        st.approved_by = actor.id
        st.approved_at = datetime.now(UTC)
        record_audit_log(
            db=db,
            actor_id=actor.id,
            action="STOCK_TAKE_APPROVED",
            entity_type="STOCK_TAKE",
            entity_id=st.id,
            before_after={"variance_lines": len(variance_lines)},
        )
        db.commit()
    except AppError:
        db.rollback()
        raise
    db.refresh(st)
    return _stock_take_response(db, st)


def cancel_stock_take(db: Session, actor: AuthenticatedUser, st_id: UUID) -> StockTakeResponse:
    _require_inventory_role(actor)
    st = _get_stock_take(db, st_id, lock=True)
    if st.status not in ("IN_PROGRESS", "SUBMITTED"):
        raise AppError(
            status_code=409, code="INVALID_STOCK_TAKE_STATUS", message=f"{st.status} Stock Take ကို Cancel လုပ်၍မရပါ။"
        )
    st.status = "CANCELLED"
    record_audit_log(
        db=db, actor_id=actor.id, action="STOCK_TAKE_CANCELLED", entity_type="STOCK_TAKE", entity_id=st.id
    )
    db.commit()
    db.refresh(st)
    return _stock_take_response(db, st)


# ============================================================== OTC Sale (FR-INV-010)


def _otc_response(db: Session, sale: OtcSale) -> OtcSaleResponse:
    return OtcSaleResponse(
        id=sale.id,
        sale_number=sale.sale_number,
        patient_id=sale.patient_id,
        customer_name=sale.customer_name,
        total_amount=sale.total_amount,
        billing_status=sale.billing_status,
        status=sale.status,
        sold_by=sale.sold_by,
        notes=sale.notes,
        created_at=sale.created_at,
        items=[
            OtcSaleItemResponse(
                id=i.id,
                medicine_id=i.medicine_id,
                medicine_name=_med_label(db.get(Medicine, i.medicine_id)),
                batch_id=i.batch_id,
                quantity=i.quantity,
                unit_price=i.unit_price,
                line_total=i.line_total,
            )
            for i in sale.items
        ],
    )


def list_otc_sales(db: Session, actor: AuthenticatedUser) -> list[OtcSaleResponse]:
    _require_inventory_role(actor, ROLE_CASHIER)
    rows = db.scalars(select(OtcSale).order_by(OtcSale.created_at.desc()).limit(200)).all()
    return [_otc_response(db, s) for s in rows]


def create_otc_sale(
    db: Session, actor: AuthenticatedUser, payload: OtcSaleCreateRequest
) -> OtcSaleResponse:
    """ဆေးညွှန်းမလိုသော OTC ဆေးဝါး Walk-in ရောင်းချခြင်း (FEFO, Batch Selling Price) (FR-INV-010)။"""
    _require_inventory_role(actor)
    if payload.patient_id is not None:
        patient = db.get(Patient, payload.patient_id)
        if patient is None or patient.is_deleted:
            raise AppError(status_code=404, code="PATIENT_NOT_FOUND", message="လူနာမတွေ့ရှိပါ။")

    qty_by_med: dict[UUID, int] = defaultdict(int)
    for item in payload.items:
        qty_by_med[item.medicine_id] += item.quantity

    try:
        sale = OtcSale(
            sale_number=_next_number(db, OtcSale.sale_number, "OTC"),
            patient_id=payload.patient_id,
            customer_name=payload.customer_name,
            sold_by=actor.id,
            notes=payload.notes,
        )
        db.add(sale)
        db.flush()

        total = Decimal("0.00")
        today = date.today()
        for med_id in sorted(qty_by_med, key=str):
            med = stock_ledger.lock_medicine(db, med_id)
            if med.is_controlled:
                raise AppError(
                    status_code=422,
                    code="CONTROLLED_NOT_OTC",
                    message=f"'{med.name}' သည် Controlled Drug ဖြစ်၍ OTC ရောင်းချ၍မရပါ။",
                )
            if not med.is_otc:
                raise AppError(
                    status_code=422,
                    code="PRESCRIPTION_REQUIRED",
                    message=f"'{med.name}' သည် ဆေးညွှန်းလိုအပ်သော ဆေးဝါးဖြစ်ပါသည်။",
                )
            allocations = stock_ledger.allocate_fefo(db, med, qty_by_med[med_id], today)
            draws: list[tuple[MedicineBatch | None, int]] = (
                [(b, q) for b, q in allocations] if allocations else [(None, qty_by_med[med_id])]
            )
            for batch, take in draws:
                unit_price = (
                    batch.selling_price
                    if batch is not None and batch.selling_price is not None
                    else med.unit_price
                ).quantize(MONEY)
                line_total = (unit_price * take).quantize(MONEY)
                total += line_total
                stock_ledger.post_movement(
                    db,
                    med=med,
                    batch=batch,
                    qty_delta=-take,
                    txn_type=stock_ledger.TXN_OTC_SALE,
                    actor_id=actor.id,
                    reason=f"OTC sale {sale.sale_number}",
                    reference_type="OTC_SALE",
                    reference_id=sale.id,
                )
                sale.items.append(
                    OtcSaleItem(
                        medicine_id=med.id,
                        batch_id=batch.id if batch is not None else None,
                        quantity=take,
                        unit_price=unit_price,
                        line_total=line_total,
                    )
                )
        sale.total_amount = total.quantize(MONEY)
        record_audit_log(
            db=db,
            actor_id=actor.id,
            action="OTC_SALE_COMPLETED",
            entity_type="OTC_SALE",
            entity_id=sale.id,
            before_after={"sale_number": sale.sale_number, "total": str(sale.total_amount)},
        )
        db.commit()
    except AppError:
        db.rollback()
        raise
    db.refresh(sale)
    return _otc_response(db, sale)


# ============================================================== Controlled register (FR-INV-013)


def list_controlled_register(
    db: Session, actor: AuthenticatedUser, medicine_id: UUID | None = None
) -> list[ControlledRegisterEntryResponse]:
    _require_inventory_role(actor)
    stmt = select(ControlledDrugRegisterEntry).order_by(
        ControlledDrugRegisterEntry.created_at.desc()
    )
    if medicine_id is not None:
        stmt = stmt.where(ControlledDrugRegisterEntry.medicine_id == medicine_id)
    return [
        ControlledRegisterEntryResponse.model_validate(r) for r in db.scalars(stmt.limit(500)).all()
    ]


# ============================================================== Reports (FR-INV-012)


def valuation_report(db: Session, actor: AuthenticatedUser) -> ValuationReportResponse:
    _require_inventory_role(actor)
    today = date.today()
    rows: list[ValuationRow] = []
    total_cost = Decimal("0.00")
    total_retail = Decimal("0.00")
    meds = db.scalars(
        select(Medicine).where(Medicine.is_deleted.is_(False)).order_by(Medicine.name)
    ).all()
    for med in meds:
        batches = stock_ledger.medicine_batches(db, med.id)
        cost = Decimal("0.00")
        retail = Decimal("0.00")
        missing = 0
        if batches:
            for b in batches:
                if b.batch_qty <= 0:
                    continue
                if b.cost_price is None:
                    missing += 1
                cost += (b.cost_price or Decimal("0")) * b.batch_qty
                retail += (b.selling_price or med.unit_price) * b.batch_qty
            available = sum(x.batch_qty for x in batches if stock_ledger.is_dispensable(x, today))
        else:
            retail = med.unit_price * med.stock_qty
            available = med.stock_qty
        rows.append(
            ValuationRow(
                medicine_id=med.id,
                medicine_name=f"{med.name} ({med.strength})",
                on_hand_qty=med.stock_qty,
                available_qty=available,
                cost_value=cost.quantize(MONEY),
                retail_value=retail.quantize(MONEY),
                batches_missing_cost=missing,
            )
        )
        total_cost += cost
        total_retail += retail
    return ValuationReportResponse(
        generated_at=datetime.now(UTC),
        total_cost_value=total_cost.quantize(MONEY),
        total_retail_value=total_retail.quantize(MONEY),
        rows=rows,
    )


def _date_window(date_from: date | None, date_to: date | None) -> tuple[date, date, datetime, datetime]:
    d_to = date_to or date.today()
    d_from = date_from or (d_to - timedelta(days=30))
    if d_from > d_to:
        raise AppError(status_code=422, code="INVALID_DATE_RANGE", message="date_from သည် date_to ထက် နောက်ကျ၍မရပါ။")
    start = datetime.combine(d_from, time.min, tzinfo=UTC)
    end = datetime.combine(d_to + timedelta(days=1), time.min, tzinfo=UTC)
    return d_from, d_to, start, end


def movement_report(
    db: Session,
    actor: AuthenticatedUser,
    date_from: date | None = None,
    date_to: date | None = None,
    medicine_id: UUID | None = None,
) -> MovementReportResponse:
    _require_inventory_role(actor)
    d_from, d_to, start, end = _date_window(date_from, date_to)
    stmt = (
        select(
            InventoryTransaction.medicine_id,
            InventoryTransaction.txn_type,
            func.count(InventoryTransaction.id),
            func.coalesce(func.sum(InventoryTransaction.qty_delta), 0),
        )
        .where(InventoryTransaction.created_at >= start, InventoryTransaction.created_at < end)
        .group_by(InventoryTransaction.medicine_id, InventoryTransaction.txn_type)
    )
    if medicine_id is not None:
        stmt = stmt.where(InventoryTransaction.medicine_id == medicine_id)
    rows: list[MovementRow] = []
    for med_id, txn_type, count, qty in db.execute(stmt).all():
        rows.append(
            MovementRow(
                medicine_id=med_id,
                medicine_name=_med_label(db.get(Medicine, med_id)) or str(med_id),
                txn_type=txn_type,
                txn_count=int(count),
                total_qty=int(qty),
            )
        )
    rows.sort(key=lambda r: (r.medicine_name, r.txn_type))
    return MovementReportResponse(date_from=d_from, date_to=d_to, rows=rows)


def expiry_loss_report(
    db: Session,
    actor: AuthenticatedUser,
    date_from: date | None = None,
    date_to: date | None = None,
) -> ExpiryLossReportResponse:
    _require_inventory_role(actor)
    d_from, d_to, start, end = _date_window(date_from, date_to)
    txns = db.scalars(
        select(InventoryTransaction).where(
            InventoryTransaction.txn_type == stock_ledger.TXN_WRITE_OFF,
            InventoryTransaction.reference_type == "WRITE_OFF_EXPIRED",
            InventoryTransaction.created_at >= start,
            InventoryTransaction.created_at < end,
        )
    ).all()
    agg: dict[tuple[UUID, UUID | None], tuple[int, Decimal]] = {}
    for t in txns:
        batch = db.get(MedicineBatch, t.batch_id) if t.batch_id else None
        cost = (batch.cost_price if batch and batch.cost_price is not None else Decimal("0")) * abs(
            t.qty_delta
        )
        qty0, cost0 = agg.get((t.medicine_id, t.batch_id), (0, Decimal("0")))
        agg[(t.medicine_id, t.batch_id)] = (qty0 + abs(t.qty_delta), cost0 + cost)
    rows = [
        ExpiryLossRow(
            medicine_id=med_id,
            medicine_name=_med_label(db.get(Medicine, med_id)) or str(med_id),
            batch_id=batch_id,
            qty_written_off=qty,
            cost_value=cost.quantize(MONEY),
        )
        for (med_id, batch_id), (qty, cost) in agg.items()
    ]
    total = sum((r.cost_value for r in rows), Decimal("0.00"))
    return ExpiryLossReportResponse(
        date_from=d_from, date_to=d_to, total_cost_value=total.quantize(MONEY), rows=rows
    )
