"""Pydantic schemas for internal face-engine REST API."""

from __future__ import annotations

from pydantic import BaseModel, Field


class FaceQualityMetrics(BaseModel):
    """Per-face image quality and pose metrics."""

    width_px: int
    height_px: int
    det_score: float
    blur_variance: float
    brightness: float
    yaw_deg: float
    pitch_deg: float
    quality_score: float = Field(..., ge=0.0, le=1.0)
    passed: bool
    reasons: list[str] = Field(default_factory=list)


class AnalyzedFace(BaseModel):
    """Single detected face with normalized embedding, quality, and PAD score."""

    bbox: list[float]
    det_score: float
    kps: list[list[float]]
    embedding: list[float]
    quality: FaceQualityMetrics
    pad_score: float = Field(..., ge=0.0, le=1.0)


class FrameAnalysisResult(BaseModel):
    """Analysis result for one submitted frame."""

    frame_index: int
    face_count: int
    faces: list[AnalyzedFace] = Field(default_factory=list)


class AnalyzeResponse(BaseModel):
    """Response from POST /v1/analyze."""

    model_name: str
    model_version: str
    embedding_dim: int
    frames: list[FrameAnalysisResult]


class ModelInfoResponse(BaseModel):
    """Response from GET /v1/model-info."""

    backend: str
    model_name: str
    model_version: str
    embedding_dim: int
    providers: list[str]
    pad_backend: str
    commercial_license_note: str
