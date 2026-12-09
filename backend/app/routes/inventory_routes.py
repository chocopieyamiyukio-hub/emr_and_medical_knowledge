"""Pharmacy & Inventory Management Endpoints (SC-EMR-SRS-004-MY, FR-INV-001..013)။"""

from __future__ import annotations

from datetime import date
from typing import Annotated, Any, Literal
from uuid import UUID

from fastapi import APIRouter, Query, Response, status

from app.config.security import CurrentUser, DbSession
from app.controllers import inventory_controller, pharmacy_controller
from app.schemas.inventory_schema import (
    ControlledRegisterEntryResponse,
    ExpiryBatchResponse,
    ExpiryLossReportResponse,
    GeneratePoFromLowStockRequest,
    GoodsReceiptCreateRequest,
    GoodsReceiptResponse,
    LowStockResponse,
    MovementReportResponse,
    OtcSaleCreateRequest,
    OtcSaleResponse,
    PurchaseOrderCreateRequest,
    PurchaseOrderResponse,
    QuarantineResultResponse,
    StockTakeCountRequest,
    StockTakeCreateRequest,
    StockTakeResponse,
    SupplierCreateRequest,
    SupplierResponse,
    SupplierReturnRequest,
    SupplierUpdateRequest,
    ValuationReportResponse,
    WriteOffRequest,
)
from app.schemas.pharmacy_schema import MedicineResponse

router = APIRouter(prefix="/api/v1", tags=["Pharmacy & Inventory Management"])

ReportFormat = Annotated[Literal["json", "csv"], Query()]


def _csv_response(rows: list[dict[str, Any]], filename: str) -> Response:
    return Response(
        content=inventory_controller.rows_to_csv(rows),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ---------------------------------------------------------------- Barcode (FR-INV-011)


@router.get("/medicines/by-barcode/{barcode}", response_model=MedicineResponse)
def medicine_by_barcode(barcode: str, current_user: CurrentUser, db: DbSession) -> MedicineResponse:
    """Barcode Scan ဖြင့် ဆေးဝါးရှာဖွေခြင်း။"""
    return pharmacy_controller.get_medicine_by_barcode(db, current_user, barcode)


# ---------------------------------------------------------------- Suppliers (FR-INV-001)


@router.get("/suppliers", response_model=list[SupplierResponse])
def list_suppliers(
    current_user: CurrentUser,
    db: DbSession,
    include_inactive: Annotated[bool, Query()] = False,
) -> list[SupplierResponse]:
    return inventory_controller.list_suppliers(db, current_user, include_inactive)


@router.post("/suppliers", response_model=SupplierResponse, status_code=status.HTTP_201_CREATED)
def create_supplier(
    payload: SupplierCreateRequest, current_user: CurrentUser, db: DbSession
) -> SupplierResponse:
    return inventory_controller.create_supplier(db, current_user, payload)


@router.patch("/suppliers/{supplier_id}", response_model=SupplierResponse)
def update_supplier(
    supplier_id: UUID, payload: SupplierUpdateRequest, current_user: CurrentUser, db: DbSession
) -> SupplierResponse:
    return inventory_controller.update_supplier(db, current_user, supplier_id, payload)


# ---------------------------------------------------------------- Purchase Orders (FR-INV-002, 007)


@router.get("/purchase-orders", response_model=list[PurchaseOrderResponse])
def list_purchase_orders(
    current_user: CurrentUser,
    db: DbSession,
    status_filter: Annotated[str | None, Query(alias="status")] = None,
) -> list[PurchaseOrderResponse]:
    return inventory_controller.list_purchase_orders(db, current_user, status_filter)


@router.post(
    "/purchase-orders", response_model=PurchaseOrderResponse, status_code=status.HTTP_201_CREATED
)
def create_purchase_order(
    payload: PurchaseOrderCreateRequest, current_user: CurrentUser, db: DbSession
) -> PurchaseOrderResponse:
    return inventory_controller.create_purchase_order(db, current_user, payload)


@router.post(
    "/purchase-orders/from-low-stock",
    response_model=PurchaseOrderResponse,
    status_code=status.HTTP_201_CREATED,
)
def generate_po_from_low_stock(
    payload: GeneratePoFromLowStockRequest, current_user: CurrentUser, db: DbSession
) -> PurchaseOrderResponse:
    """Low-stock ဆေးဝါးများမှ DRAFT PO အလိုအလျောက်ဖန်တီးခြင်း။"""
    return inventory_controller.generate_po_from_low_stock(db, current_user, payload)


@router.get("/purchase-orders/{po_id}", response_model=PurchaseOrderResponse)
def get_purchase_order(po_id: UUID, current_user: CurrentUser, db: DbSession) -> PurchaseOrderResponse:
    return inventory_controller.get_purchase_order(db, current_user, po_id)


@router.post("/purchase-orders/{po_id}/submit", response_model=PurchaseOrderResponse)
def submit_purchase_order(
    po_id: UUID, current_user: CurrentUser, db: DbSession
) -> PurchaseOrderResponse:
    return inventory_controller.submit_purchase_order(db, current_user, po_id)


@router.post("/purchase-orders/{po_id}/cancel", response_model=PurchaseOrderResponse)
def cancel_purchase_order(
    po_id: UUID, current_user: CurrentUser, db: DbSession
) -> PurchaseOrderResponse:
    return inventory_controller.cancel_purchase_order(db, current_user, po_id)


# ---------------------------------------------------------------- Goods Receipt (FR-INV-003, 004)


@router.get("/goods-receipts", response_model=list[GoodsReceiptResponse])
def list_goods_receipts(
    current_user: CurrentUser,
    db: DbSession,
    purchase_order_id: Annotated[UUID | None, Query()] = None,
) -> list[GoodsReceiptResponse]:
    return inventory_controller.list_goods_receipts(db, current_user, purchase_order_id)


@router.post(
    "/goods-receipts", response_model=GoodsReceiptResponse, status_code=status.HTTP_201_CREATED
)
def create_goods_receipt(
    payload: GoodsReceiptCreateRequest, current_user: CurrentUser, db: DbSession
) -> GoodsReceiptResponse:
    """PO (သို့) Ad-hoc ပစ္စည်းလက်ခံခြင်း → Batch + RECEIVE Ledger။"""
    return inventory_controller.create_goods_receipt(db, current_user, payload)


# ---------------------------------------------------------------- Expiry / Low-stock / Quarantine


@router.get("/inventory/expiry", response_model=list[ExpiryBatchResponse])
def list_expiry(
    current_user: CurrentUser,
    db: DbSession,
    within_days: Annotated[int, Query(ge=0, le=3650)] = 90,
) -> list[ExpiryBatchResponse]:
    """Expired / ≤30 / ≤60 / ≤90 ရက် Expiry Dashboard (FR-INV-006)။"""
    return inventory_controller.list_expiry(db, current_user, within_days)


@router.post("/inventory/quarantine-expired", response_model=QuarantineResultResponse)
def quarantine_expired(current_user: CurrentUser, db: DbSession) -> QuarantineResultResponse:
    return inventory_controller.quarantine_expired_by_user(db, current_user)


@router.get("/inventory/low-stock", response_model=list[LowStockResponse])
def list_low_stock(current_user: CurrentUser, db: DbSession) -> list[LowStockResponse]:
    """Reorder Level အောက်ရောက်နေသော ဆေးဝါးများ (FR-INV-007)။"""
    return inventory_controller.list_low_stock(db, current_user)


# ---------------------------------------------------------------- Write-off / Supplier return


@router.post("/inventory/write-off")
def write_off(payload: WriteOffRequest, current_user: CurrentUser, db: DbSession) -> dict[str, Any]:
    """Expired / Damaged / Lost / Recalled Stock Write-off (FR-INV-009)။"""
    return inventory_controller.write_off_stock(db, current_user, payload)


@router.post("/inventory/supplier-returns")
def supplier_return(
    payload: SupplierReturnRequest, current_user: CurrentUser, db: DbSession
) -> dict[str, Any]:
    return inventory_controller.return_to_supplier(db, current_user, payload)


# ---------------------------------------------------------------- Controlled register


@router.get("/inventory/controlled-register", response_model=list[ControlledRegisterEntryResponse])
def controlled_register(
    current_user: CurrentUser,
    db: DbSession,
    medicine_id: Annotated[UUID | None, Query()] = None,
) -> list[ControlledRegisterEntryResponse]:
    return inventory_controller.list_controlled_register(db, current_user, medicine_id)


# ---------------------------------------------------------------- Stock Take (FR-INV-008)


@router.get("/stock-takes", response_model=list[StockTakeResponse])
def list_stock_takes(current_user: CurrentUser, db: DbSession) -> list[StockTakeResponse]:
    return inventory_controller.list_stock_takes(db, current_user)


@router.post("/stock-takes", response_model=StockTakeResponse, status_code=status.HTTP_201_CREATED)
def create_stock_take(
    payload: StockTakeCreateRequest, current_user: CurrentUser, db: DbSession
) -> StockTakeResponse:
    return inventory_controller.create_stock_take(db, current_user, payload)


@router.get("/stock-takes/{st_id}", response_model=StockTakeResponse)
def get_stock_take(st_id: UUID, current_user: CurrentUser, db: DbSession) -> StockTakeResponse:
    return inventory_controller.get_stock_take(db, current_user, st_id)


@router.put("/stock-takes/{st_id}/lines", response_model=StockTakeResponse)
def record_counts(
    st_id: UUID, payload: StockTakeCountRequest, current_user: CurrentUser, db: DbSession
) -> StockTakeResponse:
    return inventory_controller.record_stock_take_counts(db, current_user, st_id, payload)


@router.post("/stock-takes/{st_id}/submit", response_model=StockTakeResponse)
def submit_stock_take(st_id: UUID, current_user: CurrentUser, db: DbSession) -> StockTakeResponse:
    return inventory_controller.submit_stock_take(db, current_user, st_id)


@router.post("/stock-takes/{st_id}/approve", response_model=StockTakeResponse)
def approve_stock_take(st_id: UUID, current_user: CurrentUser, db: DbSession) -> StockTakeResponse:
    """Four-eyes (STOCK_ADJUST_APPROVE) Variance Approval။"""
    return inventory_controller.approve_stock_take(db, current_user, st_id)


@router.post("/stock-takes/{st_id}/cancel", response_model=StockTakeResponse)
def cancel_stock_take(st_id: UUID, current_user: CurrentUser, db: DbSession) -> StockTakeResponse:
    return inventory_controller.cancel_stock_take(db, current_user, st_id)


# ---------------------------------------------------------------- OTC Sale (FR-INV-010)


@router.get("/otc-sales", response_model=list[OtcSaleResponse])
def list_otc_sales(current_user: CurrentUser, db: DbSession) -> list[OtcSaleResponse]:
    return inventory_controller.list_otc_sales(db, current_user)


@router.post("/otc-sales", response_model=OtcSaleResponse, status_code=status.HTTP_201_CREATED)
def create_otc_sale(
    payload: OtcSaleCreateRequest, current_user: CurrentUser, db: DbSession
) -> OtcSaleResponse:
    return inventory_controller.create_otc_sale(db, current_user, payload)


# ---------------------------------------------------------------- Reports (FR-INV-012)


@router.get("/reports/inventory/valuation", response_model=None)
def valuation_report(
    current_user: CurrentUser, db: DbSession, format: ReportFormat = "json"
) -> ValuationReportResponse | Response:
    report = inventory_controller.valuation_report(db, current_user)
    if format == "csv":
        return _csv_response([r.model_dump() for r in report.rows], "inventory_valuation.csv")
    return report


@router.get("/reports/inventory/movement", response_model=None)
def movement_report(
    current_user: CurrentUser,
    db: DbSession,
    date_from: Annotated[date | None, Query()] = None,
    date_to: Annotated[date | None, Query()] = None,
    medicine_id: Annotated[UUID | None, Query()] = None,
    format: ReportFormat = "json",
) -> MovementReportResponse | Response:
    report = inventory_controller.movement_report(db, current_user, date_from, date_to, medicine_id)
    if format == "csv":
        return _csv_response([r.model_dump() for r in report.rows], "inventory_movement.csv")
    return report


@router.get("/reports/inventory/expiry-loss", response_model=None)
def expiry_loss_report(
    current_user: CurrentUser,
    db: DbSession,
    date_from: Annotated[date | None, Query()] = None,
    date_to: Annotated[date | None, Query()] = None,
    format: ReportFormat = "json",
) -> ExpiryLossReportResponse | Response:
    report = inventory_controller.expiry_loss_report(db, current_user, date_from, date_to)
    if format == "csv":
        return _csv_response([r.model_dump() for r in report.rows], "inventory_expiry_loss.csv")
    return report
