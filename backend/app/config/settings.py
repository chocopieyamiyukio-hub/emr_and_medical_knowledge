"""စနစ်ဆိုင်ရာ Environment Settings နှင့် Production Secret စစ်ဆေးမှုများ။"""

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application တစ်ခုလုံးအတွက် Environment variables များကို ဖတ်ရှုစိစစ်သည့် Class။"""

    app_env: str = "development"
    app_name: str = "Smart Clinic EMR API"
    database_url: str = "sqlite:///./smart_clinic_dev.db"
    jwt_secret_key: str = "dev-only-change-this-to-a-long-random-secret-key-min-32-chars"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 20
    refresh_token_expire_days: int = 7

    # Offline နှင့် Rate Limiting ဆိုင်ရာ သတ်မှတ်ချက်များ (FR-AUTH-008, FR-AUTH-009)
    offline_session_max_hours: int = 72
    login_rate_limit_max_attempts: int = 10
    login_rate_limit_window_seconds: int = 300
    ai_rate_limit_max_requests: int = 30
    ai_rate_limit_window_seconds: int = 300
    allow_patient_self_registration: bool = True

    # AI Safety နှင့် RAG Grounding ဆိုင်ရာ သတ်မှတ်ချက်များ (FR-AI-004, FR-AI-011)
    ai_emr_context_enabled: bool = False
    min_grounding_threshold: float = 0.015
    knowledge_offline_cap_mb: int = 150

    # Tele-Health နှင့် External LLM Provider Adapter ဆက်တင်များ (Section 5.2)
    telehealth_provider: str = "Jitsi"
    telehealth_base_url: str = "https://meet.jit.si"
    telehealth_secret: str = "dev-only-telehealth-secret-key-min-32-chars"
    llm_provider_mode: str = "grounded_local"
    llm_api_url: str = ""
    llm_api_key: str = ""
    llm_model_name: str = "gpt-4o-mini"

    # ဆေးခန်းဆိုင်ရာ မူလသတ်မှတ်ချက်များ (FR-ADMIN-004)
    default_appointment_duration_minutes: int = 15
    clinic_emergency_numbers: str = (
        "192 (အရေးပေါ်လူနာတင်ယာဉ် / EMS), နီးစပ်ရာ ပြည်သူ့ဆေးရုံ အရေးပေါ်ဌာန"
    )
    cors_origins: str = "*"

    # Face Authentication Microservice နှင့် Biometric Security ဆက်တင်များ
    face_engine_url: str = "http://face_engine:8001"
    face_engine_key: str = "dev-only-face-engine-internal-key-change-in-prod"
    face_engine_timeout_seconds: float = 10.0
    face_template_key: str = "dev-only-face-template-aes256-key-min-32-chars"
    face_template_key_id: str = "v1"
    face_threshold_verify: float = 0.55
    face_pad_threshold: float = 0.45
    face_challenge_ttl_seconds: int = 60
    face_max_image_bytes: int = 1_048_576
    face_min_enroll_frames: int = 3
    face_max_enroll_frames: int = 5
    face_rate_limit_ip_max: int = 20
    face_rate_limit_user_max: int = 5
    face_rate_limit_window_seconds: int = 300
    face_lockout_max_failures: int = 5
    face_lockout_minutes: int = 15
    face_require_password_for_admin: bool = True

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @model_validator(mode="after")
    def validate_production_secrets(self) -> "Settings":
        """Production ပတ်ဝန်းကျင်တွင် Weak dev secrets များ မသုံးမိစေရန် စစ်ဆေးခြင်း (NFR-SEC-006)။"""
        if self.app_env == "production":
            if "dev-only" in self.jwt_secret_key or len(self.jwt_secret_key) < 32:
                raise ValueError(
                    "Production requires a strong JWT_SECRET_KEY (32+ chars)."
                )
            if "dev-only" in self.telehealth_secret or len(self.telehealth_secret) < 32:
                raise ValueError(
                    "Production requires a strong TELEHEALTH_SECRET (32+ chars)."
                )
            if "dev-only" in self.face_engine_key or len(self.face_engine_key) < 32:
                raise ValueError(
                    "Production requires a strong FACE_ENGINE_KEY (32+ chars)."
                )
            if "dev-only" in self.face_template_key or len(self.face_template_key) < 32:
                raise ValueError(
                    "Production requires a strong FACE_TEMPLATE_KEY (32+ chars)."
                )
            if "sqlite" in self.database_url.lower():
                raise ValueError(
                    "Production requires PostgreSQL 16+ DATABASE_URL."
                )
        return self


settings = Settings()
