"""Internal HTTP client for the stateless face-engine microservice."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from app.config.security import AppError
from app.config.settings import settings


@dataclass(frozen=True)
class EngineFaceQuality:
    width_px: int
    height_px: int
    det_score: float
    blur_variance: float
    brightness: float
    yaw_deg: float
    pitch_deg: float
    quality_score: float
    passed: bool
    reasons: list[str]


@dataclass(frozen=True)
class EngineAnalyzedFace:
    bbox: list[float]
    det_score: float
    kps: list[list[float]]
    embedding: list[float]
    quality: EngineFaceQuality
    pad_score: float


@dataclass(frozen=True)
class EngineFrameResult:
    frame_index: int
    face_count: int
    faces: list[EngineAnalyzedFace]


@dataclass(frozen=True)
class EngineAnalyzeResult:
    model_name: str
    model_version: str
    embedding_dim: int
    frames: list[EngineFrameResult]


class FaceEngineClient:
    """Thin httpx client calling the private face-engine container."""

    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        timeout_seconds: float | None = None,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._base_url = (base_url or settings.face_engine_url).rstrip("/")
        self._api_key = api_key or settings.face_engine_key
        self._timeout = timeout_seconds or settings.face_engine_timeout_seconds
        self._transport = transport

    def analyze_frames(self, frames: list[tuple[str, bytes, str]]) -> EngineAnalyzeResult:
        """Send 1..N JPEG frames to face-engine `/v1/analyze`."""
        files = [
            ("frames", (filename, raw_bytes, content_type))
            for filename, raw_bytes, content_type in frames
        ]
        try:
            with httpx.Client(
                base_url=self._base_url,
                timeout=self._timeout,
                transport=self._transport,
            ) as client:
                response = client.post(
                    "/v1/analyze",
                    headers={"X-Engine-Key": self._api_key},
                    files=files,
                )
        except httpx.HTTPError as exc:
            raise AppError(
                status_code=503,
                code="FACE_ENGINE_UNAVAILABLE",
                message="Face recognition service ကို ချိတ်ဆက်၍မရပါ။ Password ဖြင့် Login ဝင်ပါ။",
            ) from exc

        if response.status_code == 413:
            raise AppError(
                status_code=413,
                code="IMAGE_TOO_LARGE",
                message="ပုံအရွယ်အစား ကြီးလွန်းပါသည်။",
            )
        if response.status_code == 400:
            raise AppError(
                status_code=400,
                code="INVALID_FACE_IMAGE",
                message="ပုံဖိုင် ဖတ်ရှု၍မရပါ။",
            )
        if response.status_code >= 500 or response.status_code == 401:
            raise AppError(
                status_code=503,
                code="FACE_ENGINE_UNAVAILABLE",
                message="Face recognition service ယာယီ မရရှိနိုင်ပါ။ Password ဖြင့် Login ဝင်ပါ။",
            )

        data: dict[str, Any] = response.json()
        parsed_frames: list[EngineFrameResult] = []
        for frame_raw in data.get("frames", []):
            parsed_faces: list[EngineAnalyzedFace] = []
            for face_raw in frame_raw.get("faces", []):
                q = face_raw["quality"]
                parsed_faces.append(
                    EngineAnalyzedFace(
                        bbox=list(face_raw["bbox"]),
                        det_score=float(face_raw["det_score"]),
                        kps=[list(pt) for pt in face_raw["kps"]],
                        embedding=[float(v) for v in face_raw["embedding"]],
                        quality=EngineFaceQuality(
                            width_px=int(q["width_px"]),
                            height_px=int(q["height_px"]),
                            det_score=float(q["det_score"]),
                            blur_variance=float(q["blur_variance"]),
                            brightness=float(q["brightness"]),
                            yaw_deg=float(q["yaw_deg"]),
                            pitch_deg=float(q["pitch_deg"]),
                            quality_score=float(q["quality_score"]),
                            passed=bool(q["passed"]),
                            reasons=list(q.get("reasons", [])),
                        ),
                        pad_score=float(face_raw["pad_score"]),
                    )
                )
            parsed_frames.append(
                EngineFrameResult(
                    frame_index=int(frame_raw["frame_index"]),
                    face_count=int(frame_raw["face_count"]),
                    faces=parsed_faces,
                )
            )

        return EngineAnalyzeResult(
            model_name=str(data["model_name"]),
            model_version=str(data["model_version"]),
            embedding_dim=int(data["embedding_dim"]),
            frames=parsed_frames,
        )


def get_face_engine_client() -> FaceEngineClient:
    """FastAPI dependency returning a configured FaceEngineClient."""
    return FaceEngineClient()
