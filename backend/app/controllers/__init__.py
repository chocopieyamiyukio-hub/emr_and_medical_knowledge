"""Controllers Package Exports။"""

from app.controllers import (
    admin_controller,
    ai_controller,
    appointment_controller,
    auth_controller,
    encounter_controller,
    knowledge_controller,
    patient_controller,
    pharmacy_controller,
    sync_controller,
    telehealth_controller,
)

__all__ = [
    "admin_controller",
    "ai_controller",
    "appointment_controller",
    "auth_controller",
    "encounter_controller",
    "knowledge_controller",
    "patient_controller",
    "pharmacy_controller",
    "sync_controller",
    "telehealth_controller",
]
