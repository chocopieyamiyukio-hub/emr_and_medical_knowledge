"""FastAPI Routes Package Exports။"""

from app.routes import (
    admin_routes,
    ai_routes,
    appointment_routes,
    auth_routes,
    encounter_routes,
    face_routes,
    inventory_routes,
    knowledge_routes,
    patient_routes,
    pharmacy_routes,
    sync_routes,
    telehealth_routes,
)

__all__ = [
    "admin_routes",
    "ai_routes",
    "appointment_routes",
    "auth_routes",
    "encounter_routes",
    "face_routes",
    "inventory_routes",
    "knowledge_routes",
    "patient_routes",
    "pharmacy_routes",
    "sync_routes",
    "telehealth_routes",
]
