"""Pure-Python 1:1 cosine similarity matcher (refactored from Project B's app.py)."""

from __future__ import annotations

import math


def l2_normalize(vector: list[float]) -> list[float]:
    """L2-normalize a float vector with zero-norm guard."""
    norm = math.sqrt(sum(v * v for v in vector))
    if norm == 0.0 or not math.isfinite(norm):
        raise ValueError("ZERO_NORM_EMBEDDING")
    return [v / norm for v in vector]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Cosine similarity between two unit-normalized vectors of equal dimension."""
    if len(a) != len(b) or not a:
        raise ValueError("EMBEDDING_DIMENSION_MISMATCH")
    return sum(x * y for x, y in zip(a, b, strict=True))


def verify_1_to_1(
    probe: list[float],
    enrolled_templates: list[list[float]],
    threshold: float,
) -> tuple[bool, float]:
    """1:1 verification against a user's multi-template gallery.

    Returns (matched, best_cosine_score).
    """
    if not enrolled_templates:
        return False, -1.0
    unit_probe = l2_normalize(probe)
    best_score = max(
        cosine_similarity(unit_probe, l2_normalize(tpl)) for tpl in enrolled_templates
    )
    return best_score >= threshold, round(best_score, 6)
