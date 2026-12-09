"""Phase 2 Pharmacy & Inventory Management Tests (SC-EMR-SRS-004-MY, FR-INV-001..013)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.config.security import (
    PERM_STOCK_ADJUST_APPROVE,
    ROLE_ADMIN,
    ROLE_PHARMACIST,
)
from app.models.pharmacy_model import MedicineBatch
from app.models.user_model import User
from tests.conftest import CreateUserFn


def test_supplier_po_grn_expiry_guard_and_low_stock_po(
    client: TestClient,
    staff_users: dict[str, tuple[User, dict[str, str]]],
    create_user: CreateUserFn,
) -> None:
    """FR-INV-001..004, 007, 011: Supplier, PO Lifecycle, GRN, Shelf-life Warning & Barcode."""
    _, pharmacist_headers = create_user(
        "pharmacist@clinic.mm", [ROLE_PHARMACIST], full_name="Ko Zaw Min"
    )
    _, admin_headers = staff_users["admin"]

    # 1. Supplier CRUD (FR-INV-001)
    sup_res = client.post(
        "/api/v1/suppliers",
        headers=pharmacist_headers,
        json={
            "name": "Myanmar Pharma Supply Co.",
            "contact_person": "U Kyaw",
            "phone": "09111222333",
            "payment_terms": "Net 30",
        },
    )
    assert sup_res.status_code == 201
    supplier = sup_res.json()

    assert len(client.get("/api/v1/suppliers", headers=pharmacist_headers).json()) == 1
    upd_sup = client.patch(
        f"/api/v1/suppliers/{supplier['id']}",
        headers=pharmacist_headers,
        json={"payment_terms": "Net 45"},
    )
    assert upd_sup.status_code == 200
    assert upd_sup.json()["payment_terms"] == "Net 45"

    # 2. Medicine with Barcode & Reorder Level (FR-INV-011)
    med = client.post(
        "/api/v1/medicines",
        headers=admin_headers,
        json={
            "name": "Vitamin C",
            "generic_name": "Ascorbic Acid",
            "strength": "500mg",
            "formulation": "Tablet",
            "unit_price": "150.00",
            "initial_stock_qty": 0,
            "reorder_level": 20,
            "barcode": "8850001122334",
            "is_otc": True,
        },
    ).json()

    barcode_res = client.get("/api/v1/medicines/by-barcode/8850001122334", headers=pharmacist_headers)
    assert barcode_res.status_code == 200
    assert barcode_res.json()["id"] == med["id"]

    # Low stock check before receiving
    low_stock = client.get("/api/v1/inventory/low-stock", headers=pharmacist_headers).json()
    assert any(item["medicine_id"] == med["id"] for item in low_stock)

    # 3. PO Lifecycle: Generate from low-stock -> DRAFT -> SUBMITTED (FR-INV-002, 007)
    po_res = client.post(
        "/api/v1/purchase-orders/from-low-stock",
        headers=pharmacist_headers,
        json={"supplier_id": supplier["id"], "notes": "Auto-reorder"},
    )
    assert po_res.status_code == 201
    po = po_res.json()
    assert po["status"] == "DRAFT"

    sub_po = client.post(f"/api/v1/purchase-orders/{po['id']}/submit", headers=pharmacist_headers)
    assert sub_po.status_code == 200
    assert sub_po.json()["status"] == "SUBMITTED"
    po_item_id = sub_po.json()["items"][0]["id"]
    qty_ordered = sub_po.json()["items"][0]["qty_ordered"]

    # 4. GRN Rejects Expired Batch (FR-INV-004)
    exp_grn = client.post(
        "/api/v1/goods-receipts",
        headers=pharmacist_headers,
        json={
            "purchase_order_id": po["id"],
            "items": [
                {
                    "medicine_id": med["id"],
                    "purchase_order_item_id": po_item_id,
                    "batch_number": "VITC-EXP",
                    "expiry_date": (date.today() - timedelta(days=2)).isoformat(),
                    "quantity": 5,
                    "unit_cost": "100.00",
                }
            ],
        },
    )
    assert exp_grn.status_code in (400, 422)

    # 5. GRN Partial Receipt with Short Shelf-life (< 90 days) produces warning (FR-INV-003, 004)
    grn1 = client.post(
        "/api/v1/goods-receipts",
        headers=pharmacist_headers,
        json={
            "purchase_order_id": po["id"],
            "supplier_invoice_no": "INV-1001",
            "items": [
                {
                    "medicine_id": med["id"],
                    "purchase_order_item_id": po_item_id,
                    "batch_number": "VITC-SHORT",
                    "expiry_date": (date.today() + timedelta(days=45)).isoformat(),
                    "quantity": 10,
                    "unit_cost": "100.00",
                }
            ],
        },
    )
    assert grn1.status_code == 201
    assert len(grn1.json()["warnings"]) >= 1
    assert client.get(f"/api/v1/purchase-orders/{po['id']}", headers=pharmacist_headers).json()["status"] == "PARTIALLY_RECEIVED"

    # 6. Second GRN completes PO -> RECEIVED
    grn2 = client.post(
        "/api/v1/goods-receipts",
        headers=pharmacist_headers,
        json={
            "purchase_order_id": po["id"],
            "items": [
                {
                    "medicine_id": med["id"],
                    "purchase_order_item_id": po_item_id,
                    "batch_number": "VITC-LONG",
                    "expiry_date": (date.today() + timedelta(days=365)).isoformat(),
                    "quantity": qty_ordered - 10,
                    "unit_cost": "110.00",
                }
            ],
        },
    )
    assert grn2.status_code == 201
    assert client.get(f"/api/v1/purchase-orders/{po['id']}", headers=pharmacist_headers).json()["status"] == "RECEIVED"


def test_fefo_split_dispensing_and_controlled_register(
    client: TestClient,
    db_session: Session,
    staff_users: dict[str, tuple[User, dict[str, str]]],
    create_user: CreateUserFn,
) -> None:
    """FR-INV-005, 013: FEFO Multi-batch Split Dispensing & Controlled Drug Register."""
    _, pharmacist_headers = create_user(
        "pharm_ctrl@clinic.mm", [ROLE_PHARMACIST], full_name="Pharmacist Aye"
    )
    _, admin_headers = staff_users["admin"]
    doc_user, doc_headers = staff_users["doctor"]

    early_exp = (date.today() + timedelta(days=30)).isoformat()
    late_exp = (date.today() + timedelta(days=300)).isoformat()

    med = client.post(
        "/api/v1/medicines",
        headers=admin_headers,
        json={
            "name": "Tramadol",
            "generic_name": "Tramadol HCl",
            "strength": "50mg",
            "formulation": "Capsule",
            "unit_price": "400.00",
            "initial_stock_qty": 4,
            "batch_number": "TRM-EARLY",
            "expiry_date": early_exp,
            "is_controlled": True,
        },
    ).json()

    grn = client.post(
        "/api/v1/goods-receipts",
        headers=pharmacist_headers,
        json={
            "items": [
                {
                    "medicine_id": med["id"],
                    "batch_number": "TRM-LATE",
                    "expiry_date": late_exp,
                    "quantity": 10,
                    "unit_cost": "250.00",
                }
            ]
        },
    )
    assert grn.status_code == 201

    pat = client.post(
        "/api/v1/patients",
        headers=doc_headers,
        json={"full_name": "Daw Aye", "dob": "1975-01-01", "gender": "FEMALE", "phone": "09444555666"},
    ).json()
    appt = client.post(
        "/api/v1/appointments",
        headers=doc_headers,
        json={
            "patient_id": pat["id"],
            "doctor_id": str(doc_user.id),
            "scheduled_at": datetime.now(UTC).isoformat(),
            "visit_type": "CLINIC",
        },
    ).json()
    enc = client.post(
        "/api/v1/encounters",
        headers=doc_headers,
        json={"patient_id": pat["id"], "appointment_id": appt["id"], "chief_complaint": "Post-op pain"},
    ).json()
    rx = client.post(
        "/api/v1/prescriptions",
        headers=doc_headers,
        json={
            "patient_id": pat["id"],
            "encounter_id": enc["id"],
            "authorize_immediately": True,
            "items": [
                {
                    "medicine_id": med["id"],
                    "dosage_instructions": "1 cap PRN",
                    "frequency": "BID",
                    "duration_days": 3,
                    "quantity": 6,
                }
            ],
        },
    ).json()

    # Controlled drug without note fails with 422/400
    disp_no_note = client.post(
        "/api/v1/dispensing",
        headers=pharmacist_headers,
        json={"prescription_id": rx["id"]},
    )
    assert disp_no_note.status_code in (400, 422)

    # Dispense with pharmacist note -> draws 4 from TRM-EARLY + 2 from TRM-LATE
    disp_ok = client.post(
        "/api/v1/dispensing",
        headers=pharmacist_headers,
        json={"prescription_id": rx["id"], "notes": "ID checked; register #C-101"},
    )
    assert disp_ok.status_code == 200

    db_session.expire_all()
    batches = (
        db_session.query(MedicineBatch)
        .filter(MedicineBatch.medicine_id == med["id"])
        .order_by(MedicineBatch.expiry_date.asc())
        .all()
    )
    assert batches[0].batch_number == "TRM-EARLY" and batches[0].batch_qty == 0
    assert batches[1].batch_number == "TRM-LATE" and batches[1].batch_qty == 8

    reg_res = client.get(
        f"/api/v1/inventory/controlled-register?medicine_id={med['id']}",
        headers=pharmacist_headers,
    )
    assert reg_res.status_code == 200
    assert len(reg_res.json()) >= 1


def test_otc_sale_expiry_quarantine_write_off_stock_take_and_reports(
    client: TestClient,
    staff_users: dict[str, tuple[User, dict[str, str]]],
    create_user: CreateUserFn,
) -> None:
    """FR-INV-006, 008..010, 012: OTC Sale, Expiry Quarantine, Write-off, Four-eyes Stock Take & Reports."""
    _, pharmacist_headers = create_user(
        "pharm_ops@clinic.mm", [ROLE_PHARMACIST], full_name="Pharm Ops"
    )
    _, approver_headers = create_user(
        "approver@clinic.mm",
        [ROLE_ADMIN],
        permissions=[PERM_STOCK_ADJUST_APPROVE],
        full_name="Stock Approver",
    )
    _, admin_headers = staff_users["admin"]

    # Create OTC medicine + Expired medicine
    otc_med = client.post(
        "/api/v1/medicines",
        headers=admin_headers,
        json={
            "name": "ORS Sachet",
            "generic_name": "Oral Rehydration Salts",
            "strength": "20.5g",
            "formulation": "Powder",
            "unit_price": "300.00",
            "initial_stock_qty": 20,
            "batch_number": "ORS-01",
            "expiry_date": (date.today() + timedelta(days=20)).isoformat(),
            "is_otc": True,
        },
    ).json()

    exp_med = client.post(
        "/api/v1/medicines",
        headers=admin_headers,
        json={
            "name": "Expired Drops",
            "generic_name": "Saline",
            "strength": "10ml",
            "formulation": "Drops",
            "unit_price": "200.00",
            "initial_stock_qty": 5,
            "batch_number": "SAL-EXP",
            "expiry_date": (date.today() - timedelta(days=3)).isoformat(),
        },
    ).json()

    # 1. OTC Walk-in Sale (FR-INV-010)
    otc_res = client.post(
        "/api/v1/otc-sales",
        headers=pharmacist_headers,
        json={
            "customer_name": "Walk-in Ko Aung",
            "items": [{"medicine_id": otc_med["id"], "quantity": 4}],
        },
    )
    assert otc_res.status_code == 201
    assert otc_res.json()["billing_status"] == "PENDING_INVOICE"
    assert len(client.get("/api/v1/otc-sales", headers=pharmacist_headers).json()) == 1

    # 2. Expiry Dashboard & Quarantine (FR-INV-006)
    exp_list = client.get("/api/v1/inventory/expiry?within_days=30", headers=pharmacist_headers).json()
    assert any(row["medicine_id"] == exp_med["id"] and row["bucket"] == "EXPIRED" for row in exp_list)
    assert any(row["medicine_id"] == otc_med["id"] and row["bucket"] == "WITHIN_30" for row in exp_list)

    quar = client.post("/api/v1/inventory/quarantine-expired", headers=pharmacist_headers)
    assert quar.status_code == 200
    assert quar.json()["quarantined_batches"] >= 1

    # Write-off expired batch (FR-INV-009)
    exp_batch_id = next(row["batch_id"] for row in exp_list if row["medicine_id"] == exp_med["id"])
    wo = client.post(
        "/api/v1/inventory/write-off",
        headers=pharmacist_headers,
        json={"batch_id": exp_batch_id, "quantity": 5, "reason_code": "EXPIRED", "notes": "Disposed"},
    )
    assert wo.status_code == 200

    # 3. Stock Take + Four-eyes Approval (FR-INV-008)
    st = client.post(
        "/api/v1/stock-takes",
        headers=pharmacist_headers,
        json={"medicine_ids": [otc_med["id"]], "notes": "Monthly cycle count"},
    ).json()
    line_id = st["lines"][0]["id"]
    assert st["lines"][0]["system_qty"] == 16

    cnt = client.put(
        f"/api/v1/stock-takes/{st['id']}/lines",
        headers=pharmacist_headers,
        json={"lines": [{"line_id": line_id, "counted_qty": 15, "note": "1 damaged"}]},
    )
    assert cnt.status_code == 200

    sub = client.post(f"/api/v1/stock-takes/{st['id']}/submit", headers=pharmacist_headers)
    assert sub.status_code == 200
    assert sub.json()["status"] == "SUBMITTED"

    # Same user cannot approve (403)
    self_app = client.post(f"/api/v1/stock-takes/{st['id']}/approve", headers=pharmacist_headers)
    assert self_app.status_code == 403

    # Approver with STOCK_ADJUST_APPROVE approves
    app_res = client.post(f"/api/v1/stock-takes/{st['id']}/approve", headers=approver_headers)
    assert app_res.status_code == 200
    assert app_res.json()["status"] == "APPROVED"

    # 4. Reports (JSON & CSV) (FR-INV-012)
    assert client.get("/api/v1/reports/inventory/valuation", headers=pharmacist_headers).status_code == 200
    val_csv = client.get("/api/v1/reports/inventory/valuation?format=csv", headers=pharmacist_headers)
    assert val_csv.status_code == 200 and "text/csv" in val_csv.headers["content-type"]

    assert client.get("/api/v1/reports/inventory/movement", headers=pharmacist_headers).status_code == 200
    assert client.get("/api/v1/reports/inventory/expiry-loss", headers=pharmacist_headers).status_code == 200

