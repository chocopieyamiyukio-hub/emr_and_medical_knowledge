"""Pluggable passive Presentation Attack Detection (PAD) module.

Default backend uses a lightweight texture/frequency/color-space heuristic suitable
for development & integration testing. For production, configure PAD_BACKEND=onnx
with a calibrated MiniFASNet / Silent-Face-Anti-Spoofing ONNX model path.
"""

from __future__ import annotations

import logging
from typing import Protocol

import cv2
import numpy as np

from app.settings import engine_settings

logger = logging.getLogger(__name__)


class PassivePADDetector(Protocol):
    """Returns a live-probability score in [0.0, 1.0] (higher = more likely live)."""

    def score(self, image_bgr: np.ndarray, bbox: np.ndarray) -> float: ...


class HeuristicPADDetector:
    """Dev/demo passive PAD combining high-frequency texture & chromatic variance."""

    def score(self, image_bgr: np.ndarray, bbox: np.ndarray) -> float:
        h_img, w_img = image_bgr.shape[:2]
        x1 = max(int(bbox[0]), 0)
        y1 = max(int(bbox[1]), 0)
        x2 = min(int(bbox[2]), w_img)
        y2 = min(int(bbox[3]), h_img)
        if x2 <= x1 or y2 <= y1:
            return 0.0

        crop = image_bgr[y1:y2, x1:x2]
        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        ycrcb = cv2.cvtColor(crop, cv2.COLOR_BGR2YCrCb)
        chroma_std = float(np.std(ycrcb[:, :, 1]) + np.std(ycrcb[:, :, 2]))

        # Flat / printed low-detail or monochrome images score low;
        # calibrated for mobile front-camera face crops (which have smooth skin regions).
        texture_score = min(lap_var / 30.0, 1.0)
        chroma_score = min(chroma_std / 12.0, 1.0)
        return round(float(np.clip(0.55 * texture_score + 0.45 * chroma_score, 0.0, 1.0)), 4)


class OnnxPADDetector:
    """ONNXRuntime passive PAD wrapper (e.g. MiniFASNet 80x80 RGB/BGR)."""

    def __init__(self, model_path: str) -> None:
        import onnxruntime as ort

        self._session = ort.InferenceSession(
            model_path,
            providers=engine_settings.providers_list,
        )
        self._input_name = self._session.get_inputs()[0].name
        shape = self._session.get_inputs()[0].shape
        self._height = int(shape[2]) if len(shape) >= 4 and isinstance(shape[2], int) else 80
        self._width = int(shape[3]) if len(shape) >= 4 and isinstance(shape[3], int) else 80

    def score(self, image_bgr: np.ndarray, bbox: np.ndarray) -> float:
        h_img, w_img = image_bgr.shape[:2]
        x1 = max(int(bbox[0]), 0)
        y1 = max(int(bbox[1]), 0)
        x2 = min(int(bbox[2]), w_img)
        y2 = min(int(bbox[3]), h_img)
        if x2 <= x1 or y2 <= y1:
            return 0.0

        crop = cv2.resize(image_bgr[y1:y2, x1:x2], (self._width, self._height))
        tensor = crop.astype(np.float32).transpose(2, 0, 1)[None, ...]
        logits = self._session.run(None, {self._input_name: tensor})[0][0]
        exp_vals = np.exp(logits - np.max(logits))
        probs = exp_vals / np.sum(exp_vals)
        # Convention: index 1 is live class in MiniFASNet; clamp to [0, 1]
        live_prob = float(probs[1]) if len(probs) > 1 else float(probs[0])
        return round(float(np.clip(live_prob, 0.0, 1.0)), 4)


_pad_detector: PassivePADDetector | None = None


def get_pad_detector() -> PassivePADDetector:
    global _pad_detector
    if _pad_detector is None:
        if engine_settings.pad_backend == "onnx" and engine_settings.pad_model_path:
            logger.info("Loading ONNX PAD model from %s", engine_settings.pad_model_path)
            _pad_detector = OnnxPADDetector(engine_settings.pad_model_path)
        else:
            _pad_detector = HeuristicPADDetector()
    return _pad_detector


def set_pad_detector(detector: PassivePADDetector | None) -> None:
    global _pad_detector
    _pad_detector = detector
