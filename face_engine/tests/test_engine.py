"""Unit and contract tests for the internal face_engine microservice."""

from __future__ import annotations

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.core.model import RawDetectedFace, set_model_backend
from app.main import app
from app.settings import engine_settings


class FakeFaceBackend:
    """Deterministic pluggable model backend for fast unit/contract tests."""

    model_name = "fake_buffalo_l"
    model_version = "fake-v1"
    embedding_dim = 512

    def __init__(self, faces: list[RawDetectedFace]) -> None:
        self._faces = faces

    def warmup(self) -> None:
        return None

    def detect_and_embed(self, image_bgr: np.ndarray) -> list[RawDetectedFace]:
        return list(self._faces)


def _make_textured_jpeg(width: int = 320, height: int = 320, bright: int = 128) -> bytes:
    rng = np.random.default_rng(42)
    img = np.clip(
        rng.normal(loc=bright, scale=40.0, size=(height, width, 3)),
        0,
        255,
    ).astype(np.uint8)
    ok, buf = cv2.imencode(".jpg", img)
    assert ok
    return buf.tobytes()


def _neutral_face(emb_val: float = 1.0, det_score: float = 0.95) -> RawDetectedFace:
    emb = np.zeros(512, dtype=np.float32)
    emb[0] = emb_val
    emb[1] = emb_val * 0.5
    kps = np.array(
        [
            [120.0, 120.0],  # left eye
            [200.0, 120.0],  # right eye
            [160.0, 160.0],  # nose
            [130.0, 210.0],  # left mouth
            [190.0, 210.0],  # right mouth
        ],
        dtype=np.float32,
    )
    return RawDetectedFace(
        bbox=np.array([80.0, 70.0, 240.0, 250.0], dtype=np.float32),
        det_score=det_score,
        kps=kps,
        embedding=emb,
    )


@pytest.fixture(autouse=True)
def _reset_backend():
    yield
    set_model_backend(None)


def test_healthz_is_open() -> None:
    client = TestClient(app)
    res = client.get("/v1/healthz")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_model_info_requires_engine_key() -> None:
    set_model_backend(FakeFaceBackend([]))
    client = TestClient(app)
    assert client.get("/v1/model-info").status_code == 401
    res = client.get(
        "/v1/model-info",
        headers={"X-Engine-Key": engine_settings.engine_api_key},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["model_name"] == "fake_buffalo_l"
    assert body["embedding_dim"] == 512


def test_analyze_normalizes_embedding_and_computes_quality() -> None:
    set_model_backend(FakeFaceBackend([_neutral_face(emb_val=3.0)]))
    client = TestClient(app)
    jpg = _make_textured_jpeg()
    res = client.post(
        "/v1/analyze",
        headers={"X-Engine-Key": engine_settings.engine_api_key},
        files=[("frames", ("f0.jpg", jpg, "image/jpeg"))],
    )
    assert res.status_code == 200
    data = res.json()
    assert len(data["frames"]) == 1
    face = data["frames"][0]["faces"][0]
    norm = float(np.linalg.norm(np.array(face["embedding"], dtype=np.float32)))
    assert abs(norm - 1.0) < 1e-4
    assert face["quality"]["passed"] is True
    assert 0.0 <= face["pad_score"] <= 1.0


def test_zero_norm_embedding_is_skipped() -> None:
    zero_face = _neutral_face(emb_val=0.0)
    set_model_backend(FakeFaceBackend([zero_face]))
    client = TestClient(app)
    jpg = _make_textured_jpeg()
    res = client.post(
        "/v1/analyze",
        headers={"X-Engine-Key": engine_settings.engine_api_key},
        files=[("frames", ("f0.jpg", jpg, "image/jpeg"))],
    )
    assert res.status_code == 200
    assert res.json()["frames"][0]["face_count"] == 0


def test_undecodable_and_oversized_images_rejected() -> None:
    set_model_backend(FakeFaceBackend([]))
    client = TestClient(app)
    bad = client.post(
        "/v1/analyze",
        headers={"X-Engine-Key": engine_settings.engine_api_key},
        files=[("frames", ("bad.jpg", b"not-a-jpeg", "image/jpeg"))],
    )
    assert bad.status_code == 400
    assert bad.json()["detail"] == "UNDECODABLE_IMAGE"

    huge = client.post(
        "/v1/analyze",
        headers={"X-Engine-Key": engine_settings.engine_api_key},
        files=[
            ("frames", ("huge.jpg", b"x" * (engine_settings.max_image_bytes + 1), "image/jpeg"))
        ],
    )
    assert huge.status_code == 413
    assert huge.json()["detail"] == "IMAGE_TOO_LARGE"
