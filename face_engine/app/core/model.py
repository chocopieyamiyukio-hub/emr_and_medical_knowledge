"""Pluggable face detection & embedding model loader (InsightFace buffalo_l default)."""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass
from typing import Any, Protocol

import numpy as np

from app.settings import engine_settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RawDetectedFace:
    """Normalized internal representation returned by any model backend."""

    bbox: np.ndarray  # shape (4,) [x1, y1, x2, y2]
    det_score: float
    kps: np.ndarray  # shape (5, 2) [left_eye, right_eye, nose, left_mouth, right_mouth]
    embedding: np.ndarray  # shape (D,) float32


class FaceModelBackend(Protocol):
    """Protocol so models (buffalo_l, YuNet+SFace, commercial) can be swapped cleanly."""

    model_name: str
    model_version: str
    embedding_dim: int

    def detect_and_embed(self, image_bgr: np.ndarray) -> list[RawDetectedFace]: ...

    def warmup(self) -> None: ...


class InsightFaceBackend:
    """Refactored from Project B: loads only detection + recognition modules."""

    def __init__(
        self,
        model_name: str,
        model_version: str,
        providers: list[str],
        det_size: int = 640,
    ) -> None:
        self.model_name = model_name
        self.model_version = model_version
        self.embedding_dim = 512
        self._providers = providers
        self._det_size = (det_size, det_size)
        self._app: Any = None
        self._lock = threading.Lock()

    def _ensure_loaded(self) -> Any:
        if self._app is not None:
            return self._app
        with self._lock:
            if self._app is None:
                from insightface.app import FaceAnalysis

                logger.info(
                    "Loading InsightFace model=%s modules=[detection, recognition] providers=%s",
                    self.model_name,
                    self._providers,
                )
                fa = FaceAnalysis(
                    name=self.model_name,
                    allowed_modules=["detection", "recognition"],
                    providers=self._providers,
                )
                fa.prepare(ctx_id=-1, det_size=self._det_size)
                self._app = fa
        return self._app

    def warmup(self) -> None:
        fa = self._ensure_loaded()
        dummy = np.zeros((320, 320, 3), dtype=np.uint8)
        fa.get(dummy)

    def detect_and_embed(self, image_bgr: np.ndarray) -> list[RawDetectedFace]:
        fa = self._ensure_loaded()
        raw_faces = fa.get(image_bgr)
        results: list[RawDetectedFace] = []
        for f in raw_faces:
            emb = np.asarray(f.embedding, dtype=np.float32)
            bbox = np.asarray(f.bbox, dtype=np.float32)
            kps = np.asarray(f.kps, dtype=np.float32)
            results.append(
                RawDetectedFace(
                    bbox=bbox,
                    det_score=float(f.det_score),
                    kps=kps,
                    embedding=emb,
                )
            )
        return results


_singleton_backend: FaceModelBackend | None = None
_singleton_lock = threading.Lock()


def get_model_backend() -> FaceModelBackend:
    """Return process-wide singleton model backend."""
    global _singleton_backend
    if _singleton_backend is not None:
        return _singleton_backend
    with _singleton_lock:
        if _singleton_backend is None:
            if engine_settings.model_backend == "insightface":
                _singleton_backend = InsightFaceBackend(
                    model_name=engine_settings.model_name,
                    model_version=engine_settings.model_version,
                    providers=engine_settings.providers_list,
                    det_size=engine_settings.det_size,
                )
            else:
                raise ValueError(
                    f"Unsupported MODEL_BACKEND: {engine_settings.model_backend}"
                )
    return _singleton_backend


def set_model_backend(backend: FaceModelBackend | None) -> None:
    """Override model backend (used by tests or dynamic model swap)."""
    global _singleton_backend
    with _singleton_lock:
        _singleton_backend = backend
