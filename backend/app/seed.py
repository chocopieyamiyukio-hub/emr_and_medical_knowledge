"""စနစ်စတင်အသုံးပြုရန် Starter RBAC Accounts, Patient Profile, Pharmacy & MVP Knowledge Seed Script။"""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config.database import SessionLocal, engine, ensure_postgres_extensions
from app.config.security import (
    PERM_CONTENT_AUTHOR,
    PERM_CONTENT_PUBLISH,
    PERM_CONTENT_REVIEW,
    PERM_DISCOUNT_APPROVE,
    PERM_INVOICE_VOID,
    PERM_LAB_VERIFY,
    PERM_STOCK_ADJUST_APPROVE,
    ROLE_ADMIN,
    ROLE_CASHIER,
    ROLE_DOCTOR,
    ROLE_LAB_TECH,
    ROLE_NURSE,
    ROLE_PATIENT,
    ROLE_PHARMACIST,
    ROLE_RECEPTIONIST,
    hash_password,
)
from app.controllers.admin_controller import (
    ensure_roles_seeded,
    record_audit_log,
    record_sync_change,
)
from app.controllers.knowledge_controller import (
    ensure_categories_seeded,
    seed_thesis_mvp_knowledge,
)
from app.controllers.patient_controller import normalize_phone
from app.models.inventory_model import Supplier
from app.models.patient_model import Patient, PatientAllergy
from app.models.pharmacy_model import (
    InventoryTransaction,
    Medicine,
    MedicineBatch,
    StockBalance,
)
from app.models.user_model import User, UserPermission, UserRoleLink

DEFAULT_USERS: list[tuple[str, str, str, list[str], list[str]]] = [
    (
        "admin@clinic.mm",
        "Clinic Administrator",
        "Admin@1234",
        [ROLE_ADMIN],
        [PERM_CONTENT_PUBLISH, PERM_STOCK_ADJUST_APPROVE, PERM_DISCOUNT_APPROVE, PERM_INVOICE_VOID],
    ),
    (
        "doctor@clinic.mm",
        "Dr. Kyaw Zin",
        "Doctor@1234",
        [ROLE_DOCTOR],
        [PERM_CONTENT_AUTHOR, PERM_CONTENT_REVIEW, PERM_LAB_VERIFY],
    ),
    ("nurse@clinic.mm", "Nurse Su Su", "Nurse@1234", [ROLE_NURSE], []),
    ("reception@clinic.mm", "Ma Mya Mya", "Reception@1234", [ROLE_RECEPTIONIST], []),
    ("patient@clinic.mm", "U Kyaw Moe", "Patient@1234", [ROLE_PATIENT], []),
    ("pharmacist@clinic.mm", "Ko Zaw Min", "Pharmacist@1234", [ROLE_PHARMACIST], []),
    ("lab@clinic.mm", "Ma Thandar", "Lab@1234", [ROLE_LAB_TECH], []),
    ("cashier@clinic.mm", "Ma Hnin Wai", "Cashier@1234", [ROLE_CASHIER], []),
]

DEFAULT_MEDICINES: list[tuple[str, str, str, str, Decimal, int, int, str]] = [
    (
        "Paracetamol",
        "Acetaminophen",
        "500mg",
        "Tablet",
        Decimal("150.00"),
        200,
        30,
        "PCM-2028-01",
    ),
    (
        "Amoxicillin",
        "Amoxicillin",
        "500mg",
        "Capsule",
        Decimal("350.00"),
        120,
        20,
        "AMX-2028-01",
    ),
]

OTC_MEDICINE_NAMES = {"Paracetamol"}

DEFAULT_SUPPLIERS: list[tuple[str, str, str]] = [
    ("Yangon Pharma Distribution Co., Ltd.", "U Aung Myint", "09450000111"),
]


def seed_initial_data(db: Session) -> dict[str, int]:
    """Idempotent starter RBAC accounts, sample patient, pharmacy catalog နှင့် MVP knowledge ထည့်သွင်းခြင်း။"""
    roles_map = ensure_roles_seeded(db)
    ensure_categories_seeded(db)

    created_users = 0
    patient_user: User | None = None
    admin_user: User | None = None

    for email, full_name, password, role_codes, permissions in DEFAULT_USERS:
        existing = db.scalar(select(User).where(User.email == email))
        if existing is None:
            user = User(
                email=email,
                password_hash=hash_password(password),
                full_name=full_name,
                is_active=True,
            )
            db.add(user)
            db.flush()
            for code in role_codes:
                db.add(UserRoleLink(user_id=user.id, role_id=roles_map[code].id))
            for perm in permissions:
                db.add(UserPermission(user_id=user.id, permission_code=perm))
            created_users += 1
        else:
            user = existing

        if ROLE_PATIENT in role_codes:
            patient_user = user
        if ROLE_ADMIN in role_codes:
            admin_user = user

    created_patients = 0
    if patient_user is not None:
        existing_patient = db.scalar(
            select(Patient).where(Patient.user_id == patient_user.id)
        )
        if existing_patient is None:
            phone = "09777000111"
            patient = Patient(
                user_id=patient_user.id,
                clinic_patient_no="SC-DEMO-0001",
                full_name=patient_user.full_name,
                dob=date(1992, 3, 15),
                gender="MALE",
                phone=phone,
                normalized_phone=normalize_phone(phone),
                address="Yangon",
                blood_type="B+",
                version=1,
            )
            db.add(patient)
            db.flush()
            db.add(
                PatientAllergy(
                    patient_id=patient.id,
                    allergen_name="Sulfa drugs",
                    normalized_allergen="sulfa drugs",
                    severity="MODERATE",
                    reaction_notes="Skin rash",
                )
            )
            record_sync_change(
                db=db,
                entity_type="PATIENT",
                entity_id=patient.id,
                operation="UPSERT",
                version=patient.version,
                payload_snapshot={
                    "id": str(patient.id),
                    "clinic_patient_no": patient.clinic_patient_no,
                    "full_name": patient.full_name,
                    "dob": patient.dob.isoformat(),
                    "gender": patient.gender,
                    "phone": patient.phone,
                    "version": patient.version,
                },
            )
            created_patients = 1

    created_medicines = 0
    for (
        name,
        generic_name,
        strength,
        formulation,
        unit_price,
        stock_qty,
        reorder_level,
        batch_no,
    ) in DEFAULT_MEDICINES:
        existing_med = db.scalar(
            select(Medicine).where(
                Medicine.name == name,
                Medicine.strength == strength,
                Medicine.is_deleted.is_(False),
            )
        )
        if existing_med is not None:
            continue
        med = Medicine(
            name=name,
            generic_name=generic_name,
            strength=strength,
            formulation=formulation,
            unit="tablet" if formulation == "Tablet" else "capsule",
            unit_price=unit_price,
            stock_qty=stock_qty,
            reorder_level=reorder_level,
            is_otc=name in OTC_MEDICINE_NAMES,
        )
        db.add(med)
        db.flush()
        db.add(StockBalance(medicine_id=med.id, available_qty=stock_qty))
        batch = MedicineBatch(
            medicine_id=med.id,
            batch_number=batch_no,
            expiry_date=date(2028, 12, 31),
            batch_qty=stock_qty,
            cost_price=(unit_price * Decimal("0.6")).quantize(Decimal("0.01")),
            received_at=datetime.now(UTC),
        )
        db.add(batch)
        db.flush()
        if admin_user is not None:
            db.add(
                InventoryTransaction(
                    medicine_id=med.id,
                    batch_id=batch.id,
                    actor_id=admin_user.id,
                    txn_type="RESTOCK",
                    qty_delta=stock_qty,
                    balance_after=stock_qty,
                    reason="Initial clinic seed stock",
                )
            )
            record_audit_log(
                db=db,
                actor_id=admin_user.id,
                action="MEDICINE_CREATED",
                entity_type="MEDICINE",
                entity_id=med.id,
                before_after={"name": med.name, "stock_qty": stock_qty},
            )
        created_medicines += 1

    created_suppliers = 0
    for sup_name, contact, phone in DEFAULT_SUPPLIERS:
        if db.scalar(select(Supplier).where(Supplier.name == sup_name)) is None:
            db.add(Supplier(name=sup_name, contact_person=contact, phone=phone, payment_terms="Net 30"))
            created_suppliers += 1

    db.commit()

    knowledge_summary = seed_thesis_mvp_knowledge(db)
    return {
        "created_users": created_users,
        "created_patients": created_patients,
        "created_medicines": created_medicines,
        "created_suppliers": created_suppliers,
        "created_knowledge_versions": knowledge_summary["created_versions"],
        "total_mvp_articles": knowledge_summary["total_mvp_articles"],
    }


def main() -> None:
    """CLI entrypoint (`python -m app.seed`) for idempotent database seeding."""
    ensure_postgres_extensions(engine)
    with SessionLocal() as db:
        summary = seed_initial_data(db)
        print(
            "Seed complete: "
            f"{summary['created_users']} users, "
            f"{summary['created_patients']} patient profiles, "
            f"{summary['created_medicines']} medicines, "
            f"{summary['created_knowledge_versions']} knowledge versions created "
            f"(MVP articles target: {summary['total_mvp_articles']})."
        )


if __name__ == "__main__":
    main()
