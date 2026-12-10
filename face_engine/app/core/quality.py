"""Face image quality gates: face size, det_score, blur, brightness, and 5-pt pose."""

from __future__ import annotations

import cv2
import numpy as np

from app.schemas import FaceQualityMetrics
from app.settings import engine_settings


def estimate_pose_from_5pt(kps: np.ndarray) -> tuple[float, float]:
    """Estimate approximate yaw and pitch (degrees) from 5-point landmarks.

    kps order: [left_eye, right_eye, nose, left_mouth, right_mouth].
    Positive yaw = nose shifted toward image right; positive pitch = nose shifted down.
    """
    if kps.shape != (5, 2):
        return 0.0, 0.0

    left_eye, right_eye, nose, left_mouth, right_mouth = kps
    eye_mid_x = float((left_eye[0] + right_eye[0]) * 0.5)
    eye_mid_y = float((left_eye[1] + right_eye[1]) * 0.5)
    mouth_mid_y = float((left_mouth[1] + right_mouth[1]) * 0.5)

    inter_eye = max(float(np.linalg.norm(right_eye - left_eye)), 1.0)
    eye_to_mouth = max(abs(mouth_mid_y - eye_mid_y), 1.0)

    # Normalized horizontal nose offset -> approximate yaw in degrees
    yaw_ratio = (float(nose[0]) - eye_mid_x) / (0.5 * inter_eye)
    yaw_deg = float(np.clip(yaw_ratio * 45.0, -90.0, 90.0))

    # Normalized vertical nose offset relative to neutral (~0.45 down from eyes to mouth)
    nose_v_ratio = (float(nose[1]) - eye_mid_y) / eye_to_mouth
    pitch_deg = float(np.clip((nose_v_ratio - 0.45) * 80.0, -90.0, 90.0))
    return round(yaw_deg, 2), round(pitch_deg, 2)


def evaluate_face_quality(
    image_bgr: np.ndarray,
    bbox: np.ndarray,
    det_score: float,
    kps: np.ndarray,
) -> FaceQualityMetrics:
    """Compute quality metrics on the face crop and flag low-quality captures."""
    h_img, w_img = image_bgr.shape[:2]
    x1 = max(int(bbox[0]), 0)
    y1 = max(int(bbox[1]), 0)
    x2 = min(int(bbox[2]), w_img)
    y2 = min(int(bbox[3]), h_img)

    width_px = max(x2 - x1, 0)
    height_px = max(y2 - y1, 0)

    if width_px > 0 and height_px > 0:
        crop = image_bgr[y1:y2, x1:x2]
        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        blur_variance = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        brightness = float(gray.mean())
    else:
        blur_variance = 0.0
        brightness = 0.0

    yaw_deg, pitch_deg = estimate_pose_from_5pt(kps)

    reasons: list[str] = []
    if det_score < engine_settings.min_det_score:
        reasons.append("LOW_DETECTION_CONFIDENCE")
    if min(width_px, height_px) < engine_settings.min_face_size_px:
        reasons.append("FACE_TOO_SMALL")
    if blur_variance < engine_settings.min_blur_variance:
        reasons.append("IMAGE_TOO_BLURRY")
    if brightness < engine_settings.min_brightness:
        reasons.append("IMAGE_TOO_DARK")
    elif brightness > engine_settings.max_brightness:
        reasons.append("IMAGE_TOO_BRIGHT")
    if abs(yaw_deg) > engine_settings.max_abs_yaw_deg:
        reasons.append("EXCESSIVE_YAW")
    if abs(pitch_deg) > engine_settings.max_abs_pitch_deg:
        reasons.append("EXCESSIVE_PITCH")

    # Composite quality score in [0, 1]
    size_term = min(min(width_px, height_px) / max(engine_settings.min_face_size_px * 2, 1), 1.0)
    blur_term = min(blur_variance / max(engine_settings.min_blur_variance * 3, 1.0), 1.0)
    bright_term = max(0.0, 1.0 - abs(brightness - 128.0) / 128.0)
    pose_term = max(0.0, 1.0 - (abs(yaw_deg) / 60.0 + abs(pitch_deg) / 60.0) * 0.5)
    quality_score = float(
        np.clip(
            0.35 * det_score + 0.20 * size_term + 0.20 * blur_term + 0.15 * bright_term + 0.10 * pose_term,
            0.0,
            1.0,
        )
    )

    return FaceQualityMetrics(
        width_px=width_px,
        height_px=height_px,
        det_score=round(det_score, 4),
        blur_variance=round(blur_variance, 2),
        brightness=round(brightness, 2),
        yaw_deg=yaw_deg,
        pitch_deg=pitch_deg,
        quality_score=round(quality_score, 4),
        passed=len(reasons) == 0,
        reasons=reasons,
    )
