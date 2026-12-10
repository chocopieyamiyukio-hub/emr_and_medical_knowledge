"""Core image decoding, face detection/embedding, L2 normalization, quality, and PAD."""

from __future__ import annotations

import cv2
import numpy as np

from app.core.liveness import get_pad_detector
from app.core.model import get_model_backend
from app.core.quality import evaluate_face_quality
from app.schemas import AnalyzedFace, FrameAnalysisResult


def decode_jpeg_bytes(raw_bytes: bytes) -> np.ndarray:
    """Decode raw image bytes into an OpenCV BGR ndarray."""
    if not raw_bytes:
        raise ValueError("EMPTY_IMAGE")
    buf = np.frombuffer(raw_bytes, dtype=np.uint8)
    img = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("UNDECODABLE_IMAGE")
    return img


def analyze_frame_bytes(frame_index: int, raw_bytes: bytes) -> FrameAnalysisResult:
    """Run detection, L2-normalized embedding extraction, quality gates, and passive PAD."""
    image_bgr = decode_jpeg_bytes(raw_bytes)
    backend = get_model_backend()
    pad_detector = get_pad_detector()

    raw_faces = backend.detect_and_embed(image_bgr)
    analyzed: list[AnalyzedFace] = []

    # Sort largest face first (reused convention from Project B)
    raw_faces.sort(
        key=lambda f: float(max(f.bbox[2] - f.bbox[0], 0.0) * max(f.bbox[3] - f.bbox[1], 0.0)),
        reverse=True,
    )

    for face in raw_faces:
        emb = np.asarray(face.embedding, dtype=np.float32)
        norm = float(np.linalg.norm(emb))
        if norm == 0.0 or not np.isfinite(norm):
            # Zero-norm guard (fixes Project B create_database.py / recognize.py defect)
            continue
        unit_emb = emb / norm
        quality = evaluate_face_quality(
            image_bgr=image_bgr,
            bbox=face.bbox,
            det_score=face.det_score,
            kps=face.kps,
        )
        pad_score = pad_detector.score(image_bgr, face.bbox)
        analyzed.append(
            AnalyzedFace(
                bbox=[round(float(v), 2) for v in face.bbox.tolist()],
                det_score=round(float(face.det_score), 4),
                kps=[[round(float(x), 2), round(float(y), 2)] for x, y in face.kps.tolist()],
                embedding=[float(x) for x in unit_emb.tolist()],
                quality=quality,
                pad_score=pad_score,
            )
        )

    return FrameAnalysisResult(
        frame_index=frame_index,
        face_count=len(analyzed),
        faces=analyzed,
    )
