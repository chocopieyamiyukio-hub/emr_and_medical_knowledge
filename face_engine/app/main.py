"""Internal FastAPI entry point for the stateless face-engine microservice."""

from __future__ import annotations

import hmac
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile, status

from app.core.model import get_model_backend
from app.core.pipeline import analyze_frame_bytes
from app.schemas import AnalyzeResponse, ModelInfoResponse
from app.settings import engine_settings


def verify_engine_key(
    x_engine_key: Annotated[str | None, Header(alias="X-Engine-Key")] = None,
) -> None:
    """Require shared internal key (or mTLS at network edge) on all engine endpoints."""
    if not x_engine_key or not hmac.compare_digest(x_engine_key, engine_settings.engine_api_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="INVALID_ENGINE_KEY",
        )


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    if engine_settings.warmup_on_startup:
        get_model_backend().warmup()
    yield


app = FastAPI(
    title="Smart Clinic Internal Face Engine",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/v1/healthz")
def healthz() -> dict[str, str]:
    """Unauthenticated liveness probe for container orchestrators."""
    return {"status": "ok", "service": "face-engine"}


@app.get(
    "/v1/model-info",
    response_model=ModelInfoResponse,
    dependencies=[Depends(verify_engine_key)],
)
def model_info() -> ModelInfoResponse:
    backend = get_model_backend()
    return ModelInfoResponse(
        backend=engine_settings.model_backend,
        model_name=backend.model_name,
        model_version=backend.model_version,
        embedding_dim=backend.embedding_dim,
        providers=engine_settings.providers_list,
        pad_backend=engine_settings.pad_backend,
        commercial_license_note=(
            "buffalo_l pretrained weights are non-commercial research only; "
            "obtain a commercial license or swap MODEL_BACKEND before commercial launch."
        ),
    )


@app.post(
    "/v1/analyze",
    response_model=AnalyzeResponse,
    dependencies=[Depends(verify_engine_key)],
)
async def analyze(
    frames: Annotated[list[UploadFile], File(...)],
) -> AnalyzeResponse:
    """Statelessly analyze 1..N uploaded JPEG/PNG frames (no persistence, no PII)."""
    if not frames or len(frames) > engine_settings.max_frames_per_request:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"FRAME_COUNT_OUT_OF_RANGE (1..{engine_settings.max_frames_per_request})",
        )

    results = []
    for idx, upload in enumerate(frames):
        raw = await upload.read()
        if len(raw) > engine_settings.max_image_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="IMAGE_TOO_LARGE",
            )
        try:
            frame_res = analyze_frame_bytes(frame_index=idx, raw_bytes=raw)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            ) from exc
        results.append(frame_res)

    backend = get_model_backend()
    return AnalyzeResponse(
        model_name=backend.model_name,
        model_version=backend.model_version,
        embedding_dim=backend.embedding_dim,
        frames=results,
    )
