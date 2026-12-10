"""Configuration for the internal stateless face-engine microservice."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class EngineSettings(BaseSettings):
    """Environment-driven settings for face-engine."""

    engine_env: str = "development"
    engine_api_key: str = "dev-only-face-engine-internal-key-change-in-prod"

    # Model-pluggable configuration (buffalo_l for dev/demo; swap for commercial launch)
    model_backend: str = "insightface"
    model_name: str = "buffalo_l"
    model_version: str = "buffalo_l-w600k_r50-v1"
    onnx_providers: str = "CPUExecutionProvider"
    det_size: int = 640
    warmup_on_startup: bool = False

    # Input limits
    max_image_bytes: int = 1_048_576  # 1 MiB per frame
    max_frames_per_request: int = 5

    # Quality gate thresholds (calibrated for mobile front-camera selfies)
    min_det_score: float = 0.55
    min_face_size_px: int = 70
    min_blur_variance: float = 12.0
    min_brightness: float = 30.0
    max_brightness: float = 235.0
    max_abs_yaw_deg: float = 45.0
    max_abs_pitch_deg: float = 35.0

    # Passive PAD configuration
    pad_backend: str = "heuristic"  # "heuristic" or "onnx" when PAD_MODEL_PATH is provided
    pad_model_path: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def providers_list(self) -> list[str]:
        return [p.strip() for p in self.onnx_providers.split(",") if p.strip()]


engine_settings = EngineSettings()
