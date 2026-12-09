# Smart Clinic EMR, Phase 2: SRS Addendum and Implementation Plan

**Document ID:** `SC-EMR-SRS-004-MY` (extends `SC-EMR-SRS-003-MY`)
**Scope:** Four new modules built **inside** the existing modular monolith (`backend/` FastAPI + `mobile/` Flutter, same PostgreSQL database):

| # | Module | FR prefix | Build order |
|---|---|---|---|
| A | Pharmacy & Inventory Management | `FR-INV` | 1st |
| B | Lab Information System (LIS) | `FR-LAB` | 2nd |
| C | Billing, Payments & Cashiering | `FR-BILL` | 3rd |
| D | Patient Portal (mobile) | `FR-PORTAL` | 4th |

> [!NOTE]
> Billing comes **after** Pharmacy and Lab on purpose: invoices pull line items from dispensing records and lab orders. Building those modules first means billing can wire into real data instead of stubs. The Patient Portal comes last because it shows data from all three.

---

## 1. How the modules fit together

```mermaid
flowchart LR
    APT["Appointment / Queue"] --> ENC["Clinical Encounter"]
    ENC --> RX["Prescription"]
    ENC --> LO["Lab Order"]
    RX --> DISP["Dispensing (FEFO batch)"]
    OTC["OTC Walk-in Sale"] --> DISP
    DISP --> INV["Inventory Ledger"]
    PO["Purchase Order"] --> GRN["Goods Receipt"] --> INV
    LO --> SPEC["Specimen"] --> RES["Result + Verify"]
    ENC -->|consultation fee| BILL["Invoice"]
    DISP -->|medicine lines| BILL
    LO -->|test lines| BILL
    BILL --> PAY["Payments / Receipt"]
    PAY --> SHIFT["Cashier Shift Close"]
    RES -->|released| PORTAL["Patient Portal"]
    RX --> PORTAL
    BILL --> PORTAL
    APT --> PORTAL
```

### New roles (added to the `roles` seed and RBAC guards)

| Role | Purpose |
|---|---|
| `PHARMACIST` | Dispense, OTC sales, receive stock, stock take |
| `LAB_TECH` | Collect specimens, enter results |
| `CASHIER` | Create/settle invoices, open/close shifts |

New PBAC permissions: `LAB_VERIFY` (second-person result verification), `DISCOUNT_APPROVE`, `INVOICE_VOID`, `STOCK_ADJUST_APPROVE`.

Seeded accounts: `pharmacist@clinic.mm`, `lab@clinic.mm`, `cashier@clinic.mm`.

---

## 2. Module A: Pharmacy & Inventory (`FR-INV`)

### What already exists (reuse)
`Medicine`, `MedicineBatch`, `Prescription(+Items)`, `DispensingRecord`, `InventoryTransaction` ledger, `StockBalance`, restock/adjust endpoints, `inventory_cubit`, `pharmacy_screen`.

> [!WARNING]
> **Tech debt to fix first:** stock is currently stored in **three** places (`Medicine.stock_qty`, `StockBalance.available_qty`, and the sum of `MedicineBatch.batch_qty`). Phase 2 makes **`MedicineBatch.batch_qty` the source of truth**. `StockBalance` becomes a derived cache that is updated in the same transaction. `Medicine.stock_qty` is kept read-only for backward compatibility with the existing mobile app, then deprecated.

### Functional requirements

| ID | Requirement |
|---|---|
| FR-INV-001 | Supplier master (name, contact, phone, address, payment terms, active flag) |
| FR-INV-002 | Purchase Order (PO) lifecycle `DRAFT → SUBMITTED → PARTIALLY_RECEIVED → RECEIVED / CANCELLED` |
| FR-INV-003 | Goods Receipt Note (GRN) against a PO or ad hoc. Each line creates or updates a `MedicineBatch` with batch no., expiry, **cost price**, and qty. Ledger txn `RECEIVE` |
| FR-INV-004 | Reject receipt of already-expired batches. Warn when expiry is under the configured minimum shelf life (default 90 days) |
| FR-INV-005 | **FEFO allocation** (first-expiry-first-out): dispensing auto-picks non-expired batches by earliest expiry and may split one item across batches. Each batch draw writes one ledger row |
| FR-INV-006 | Expiry dashboard with buckets: expired, ≤30, ≤60, ≤90 days. A daily worker job flags these and quarantines expired batches (`is_quarantined`) |
| FR-INV-007 | Low-stock / reorder alerts when available qty ≤ `reorder_level`. One-tap "Generate PO draft" from low-stock items |
| FR-INV-008 | Stock take (cycle count): count session → variance report → approval (`STOCK_ADJUST_APPROVE`) → `ADJUST` ledger rows |
| FR-INV-009 | Return to supplier / write-off (expired, damaged), with reason codes and ledger txns `RETURN_SUPPLIER` / `WRITE_OFF` |
| FR-INV-010 | OTC walk-in sale: sell non-prescription items without an encounter (optional patient link). Uses FEFO and creates a billing invoice |
| FR-INV-011 | Barcode support: `Medicine.barcode` (EAN-13/GS1), mobile camera scanning for search, receipt, and dispensing |
| FR-INV-012 | Reports: stock valuation (FIFO cost), movement history, top-dispensed, expiry loss, all exportable to CSV |
| FR-INV-013 | `Medicine.is_otc`, `is_controlled` flags. Controlled drugs require a register entry and pharmacist note on dispense |

### Data model changes

```mermaid
erDiagram
    SUPPLIER ||--o{ PURCHASE_ORDER : supplies
    PURCHASE_ORDER ||--o{ PO_ITEM : contains
    PURCHASE_ORDER ||--o{ GOODS_RECEIPT : "received via"
    GOODS_RECEIPT ||--o{ GRN_ITEM : contains
    GRN_ITEM }o--|| MEDICINE_BATCH : "creates/updates"
    MEDICINE ||--o{ MEDICINE_BATCH : has
    STOCK_TAKE ||--o{ STOCK_TAKE_LINE : counts
    OTC_SALE ||--o{ OTC_SALE_ITEM : contains
    DISPENSING_RECORD ||--o{ DISPENSE_BATCH_DRAW : "FEFO draws"
```

- `medicines` gets `barcode`, `is_otc`, `is_controlled`, `default_selling_price`, `category`
- `medicine_batches` gets `cost_price`, `selling_price`, `supplier_id`, `is_quarantined`, `received_at`
- New tables: `suppliers`, `purchase_orders`, `purchase_order_items`, `goods_receipts`, `goods_receipt_items`, `stock_takes`, `stock_take_lines`, `otc_sales`, `otc_sale_items`, `dispense_batch_draws`

### API (prefix `/api/v1`)
`/suppliers` CRUD · `/purchase-orders` CRUD + `/submit` `/cancel` · `/goods-receipts` POST/GET · `/inventory/expiry?bucket=` · `/inventory/low-stock` · `/inventory/low-stock/generate-po` · `/stock-takes` + `/lines` + `/approve` · `/inventory/write-off` · `/otc-sales` · `/medicines/by-barcode/{code}` · `/reports/inventory/{valuation|movement|expiry-loss}?format=csv`

### Mobile
New `lib/ui/screens/pharmacy/` sub-screens: Suppliers, Purchase Orders, Receive Stock (scan), Expiry Dashboard, Stock Take, OTC Sale. New Cubits: `supplier_cubit`, `purchase_order_cubit`, `stock_take_cubit`, `otc_sale_cubit`. Package: `mobile_scanner`.

---

## 3. Module B: Lab Information System (`FR-LAB`)

| ID | Requirement |
|---|---|
| FR-LAB-001 | Test catalog: code, EN/MY name, specimen type, unit, price, turnaround time (TAT), result type (`NUMERIC`, `TEXT`, `OPTION`, e.g. Positive/Negative) |
| FR-LAB-002 | Reference ranges per test by **sex and age band**, plus critical low/high thresholds |
| FR-LAB-003 | Panels (e.g. CBC, LFT, Lipid Profile) that expand into component tests |
| FR-LAB-004 | Doctor orders tests or panels from the encounter screen (priority `ROUTINE` / `URGENT`, clinical notes). Works offline through the existing outbox sync |
| FR-LAB-005 | Order lifecycle `ORDERED → COLLECTED → IN_PROGRESS → RESULTED → VERIFIED → RELEASED` (or `CANCELLED`) |
| FR-LAB-006 | Specimen collection: generate an accession number plus a barcode label (printable PDF 50×25 mm), and record collector and time |
| FR-LAB-007 | Result entry with automatic flags `L`, `H`, `LL`, `HH` (critical) and `ABNORMAL` for option tests. Units are standardized |
| FR-LAB-008 | **Critical value alert**: an HH/LL result immediately notifies the ordering doctor (in-app plus push) and needs an acknowledgment, which is audited |
| FR-LAB-009 | Two-person verification: a user with `LAB_VERIFY` (not the person who entered the result) verifies it before release. Amendments after verification are versioned and keep the original |
| FR-LAB-010 | Bilingual PDF lab report (clinic header, patient demographics, results table, flags, ranges, verifier) |
| FR-LAB-011 | Results appear in the encounter timeline, with a numeric trend chart per test for each patient |
| FR-LAB-012 | Patient-visible only after `RELEASED` (doctor-controlled release toggle per order) |
| FR-LAB-013 | Worklist views: pending collection, pending result, pending verification, overdue TAT |
| FR-LAB-014 | Ordering a test creates a pending billing line (`FR-BILL-002`) |

**Tables:** `lab_tests`, `lab_reference_ranges`, `lab_panels`, `lab_panel_tests`, `lab_orders`, `lab_order_items`, `lab_specimens`, `lab_results` (versioned), `lab_critical_acks`.

**API:** `/lab/tests` · `/lab/panels` · `/encounters/{id}/lab-orders` · `/lab/orders/{id}/collect|start|cancel` · `/lab/results` (bulk enter) · `/lab/orders/{id}/verify|release` · `/lab/orders/{id}/report.pdf` · `/lab/worklist?stage=` · `/patients/{id}/lab-trends/{test_code}`

**Mobile:** Lab order sheet inside `encounter_screen`, a new `lab_screen` (worklist tabs, result entry, verify), a result trend chart (`fl_chart`), and a critical alert banner widget.

**Seed:** about 30 common tests (CBC components, FBS, RBS, HbA1c, lipid profile, LFT, RFT, urine RE, malaria RDT, dengue NS1, HBsAg, HCV, HIV, VDRL, pregnancy test) with reference ranges.

---

## 4. Module C: Billing, Payments & Cashiering (`FR-BILL`)

| ID | Requirement |
|---|---|
| FR-BILL-001 | Service price list: consultation (by doctor or visit type), telehealth, procedures, lab tests, medicines (from batch selling price), with effective-dated prices |
| FR-BILL-002 | **Charge capture**: encounter close, dispensing, lab order, and OTC sale each create `pending_charges`. The cashier pulls them into one invoice per visit |
| FR-BILL-003 | Invoice lifecycle `DRAFT → ISSUED → PARTIALLY_PAID → PAID` (or `VOIDED`). Invoice numbers are sequential with no gaps (`INV-2026-000123`) |
| FR-BILL-004 | Line-level and invoice-level discounts (percentage or fixed). Above a configurable threshold, approval by `DISCOUNT_APPROVE` is required |
| FR-BILL-005 | Configurable tax/service charge (default 0%) stored in `clinic_settings` |
| FR-BILL-006 | Payments: Cash, KBZPay, WavePay, AYA Pay, CB Pay, card, and bank transfer. Mobile-wallet payments record the transaction reference (Phase 2 is **manual reference entry**; gateway QR integration is a later phase). Split and partial payments are supported |
| FR-BILL-007 | Cash change calculation, with amounts rounded to the configured MMK denomination |
| FR-BILL-008 | Refunds and voids: issued invoices are **immutable**. Corrections go through a credit note (`INVOICE_VOID` permission plus a reason). Refunded medicines go back to stock through ledger txn `SALE_RETURN` |
| FR-BILL-009 | Bilingual receipt: PDF (A5) and **58/80 mm thermal** (ESC/POS) |
| FR-BILL-010 | Cashier shifts: open with an opening float, then close with counted cash per method. The system shows expected vs. counted variance; the summary is locked and audited |
| FR-BILL-011 | Patient account: outstanding balance, payment history, and deposits/advance payments |
| FR-BILL-012 | Reports: daily collection, revenue by service/doctor/department, outstanding receivables, discount report, all exportable to CSV |
| FR-BILL-013 | Billing must work **offline**: invoices are created locally with a device-scoped provisional number and get a final number on sync |

**Money rules:** `Numeric(14,2)` everywhere, Python `Decimal` only (no floats), MMK as the default currency, and all totals recomputed on the server (client totals are never trusted).

**Tables:** `service_prices`, `pending_charges`, `invoices`, `invoice_items`, `invoice_discounts`, `payments`, `credit_notes`, `cashier_shifts`, `patient_deposits`, `invoice_number_sequences`.

**API:** `/billing/prices` · `/patients/{id}/pending-charges` · `/invoices` (create from charges) · `/invoices/{id}/issue|void` · `/invoices/{id}/payments` · `/invoices/{id}/receipt.pdf` · `/invoices/{id}/receipt.escpos` · `/credit-notes` · `/shifts/open|close|current` · `/reports/billing/{daily|revenue|outstanding}`

**Mobile:** `billing_screen` (pending charges → invoice → pay), `shift_screen`, `receipt_preview`. Printing through `esc_pos_utils_plus` and Bluetooth printer support.

---

## 5. Module D: Patient Portal (`FR-PORTAL`)

**Decision:** same Flutter codebase. A `PATIENT` login routes to a separate, simplified **Patient Shell** (bottom navigation), not the staff dashboard. This keeps one app, one sync engine, and one auth flow.

| ID | Requirement |
|---|---|
| FR-PORTAL-001 | Self-registration with phone and OTP, then a link to an existing patient record (verified at reception by MRN plus DOB), or create a new pending record |
| FR-PORTAL-002 | Family accounts: one login manages dependants (children, elderly parents) |
| FR-PORTAL-003 | Book, reschedule, or cancel appointments (doctor availability slots, clinic or telehealth) |
| FR-PORTAL-004 | **Live queue status**: "Your number 14, now serving 9, about 25 min", by polling or SSE |
| FR-PORTAL-005 | Reminders: appointment (24 h and 1 h before), medication schedule from active prescriptions, lab result ready |
| FR-PORTAL-006 | View visit summaries (patient-safe fields only; internal clinical notes stay hidden), prescriptions with dosage in Myanmar, released lab results and PDF, allergies |
| FR-PORTAL-007 | View invoices, receipts, and outstanding balance (online payment is a later phase) |
| FR-PORTAL-008 | Join telehealth sessions (existing Jitsi integration) |
| FR-PORTAL-009 | Patient-facing Knowledge Hub articles only (filtered by an audience flag), plus the existing safety-gated AI in **patient mode** (no diagnosis, with emergency escalation banner) |
| FR-PORTAL-010 | Strict data scoping: every portal endpoint is filtered to `current_user.linked_patient_ids`. An automated test checks for cross-patient access (IDOR) |
| FR-PORTAL-011 | Consent and privacy screen. The user can download their records (PDF) and request account deletion |

**Tables:** `patient_portal_links` (user ↔ patient, relation, verified_at), `otp_codes`, `notification_tokens`, `notifications`, `reminder_schedules`, `doctor_availability_slots`.

**API:** `/portal/me` · `/portal/patients` (self + dependants) · `/portal/appointments` · `/portal/slots` · `/portal/queue/{appointment_id}` · `/portal/records/{visits|prescriptions|labs|invoices}` · `/portal/notifications` · `/auth/otp/request|verify`

---

## 6. Cross-cutting requirements (NFR additions)

| Area | Requirement |
|---|---|
| Offline sync | New syncable entities (lab orders/results, invoices/payments, OTC sales, GRNs) are registered in the existing outbox + `change_seq` sync. Stock-changing ops are **server-authoritative**: offline dispensing is queued and re-validated with `SELECT … FOR UPDATE` on sync, and conflicts go to `sync_conflict_screen` |
| Audit | Every financial, stock, and result-verification action writes to the immutable `audit_logs` |
| PDF (Myanmar) | Use **WeasyPrint** (Pango/HarfBuzz shaping) with an embedded Myanmar Unicode font (Noto Sans Myanmar / Pyidaungsu). ReportLab does **not** shape Myanmar script correctly |
| Background worker | Extend the existing `worker` container with: expiry scan (daily), low-stock scan, reminder dispatcher (every minute), lab TAT overdue scan |
| Notifications | `NotificationService` interface with providers: in-app (DB), FCM push, SMS (pluggable). Dev uses a console provider |
| Quality gates | Same as today: `pytest --cov ≥ 80%`, `mypy --strict`, `ruff`, `flutter analyze`, `flutter test` |
| Migrations | One Alembic migration per module: `0002_inventory`, `0003_lab`, `0004_billing`, `0005_portal` |

---

## 7. Implementation roadmap

| Step | Deliverable | Verification |
|---|---|---|
| 0 | Save this SRS to `docs/`, add new roles/permissions, refactor stock to batch-as-truth | Existing test suite still green |
| A1 | Inventory backend: suppliers, PO, GRN, FEFO, expiry/low-stock, stock take, OTC, reports | `test_inventory_*.py`: FEFO split, expired-batch block, concurrent dispense race, stock-take variance |
| A2 | Inventory mobile screens + barcode scanning | Cubit unit tests, widget tests |
| B1 | LIS backend: catalog/ranges seed, orders, specimens, results, flags, verify, PDF | Flag computation by age/sex, two-person rule, critical alert, amendment versioning |
| B2 | LIS mobile: encounter order sheet, worklist, result entry, trends | Bloc + widget tests |
| C1 | Billing backend: prices, charge capture hooks, invoices, payments, credit notes, shifts, receipts | Decimal rounding, gapless numbering under concurrency, void/refund restocks, shift variance |
| C2 | Billing mobile + thermal printing | Widget tests, manual printer test |
| D1 | Portal backend: OTP, links, scoped endpoints, slots, queue, notifications, reminders | **IDOR test suite**, OTP rate limiting |
| D2 | Patient Shell UI in Flutter | Widget tests, manual end-to-end on emulator |
| E | Update `README.md`, FR/NFR traceability doc, seed data, `docker-compose` worker jobs | Full verification suite + `docker compose up` smoke test |

---

## 8. Open questions (please confirm)

1. **Payments:** Is manual reference entry for KBZPay/WavePay fine for now, or do you want a real gateway integration (needs merchant accounts)?
2. **Tax:** Do you need commercial tax or a service charge on invoices, or keep the default at 0%?
3. **Printing:** Do you have, or plan to use, a Bluetooth/USB **thermal receipt printer**? If not, I'll do PDF receipts only.
4. **Push/SMS:** Is it OK to use **Firebase Cloud Messaging** for push? For SMS OTP, do you have a provider in mind, or should I use a console/mock provider for now?
5. **Patient portal:** Same app with role-based Patient Shell (recommended), or a separate patient app build flavor?
6. **Controlled drugs register (FR-INV-013):** needed, or skip for now?
