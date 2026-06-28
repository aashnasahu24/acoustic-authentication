"""
matcher.py — Compares two fingerprint vectors and returns an auth decision.

Why cosine similarity:
  - Measures the angle between vectors, not their magnitude
  - Two mics at different distances/gains from the same noise source
    produce different magnitudes but very similar directions
  - Range [-1, 1] → normalised MFCC vectors will be in [0, 1]
  - Threshold at 0.92 empirically separates same-room vs different-room
    in typical indoor environments (tune per deployment)

Why NOT Euclidean distance:
  - Sensitive to gain/volume differences between devices
  - Harder to set a universal threshold
"""

import numpy as np
from config import SIMILARITY_THRESHOLD


def similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    """
    Cosine similarity between two L2-normalised fingerprint vectors.

    Both vectors must already be L2-normalised (fingerprint.extract() does this).
    For normalised vectors: cosine_sim = dot product.

    Returns
    -------
    float
        Value in [-1.0, 1.0]. Typical same-room range: 0.90–0.99.
        Typical different-room range: 0.40–0.80.
    """
    return float(np.dot(vec_a, vec_b))


def decide(vec_a: np.ndarray, vec_b: np.ndarray) -> dict:
    """
    Full authentication decision with diagnostics.

    Returns
    -------
    dict with keys:
        authenticated : bool   — final pass/fail decision
        similarity    : float  — raw cosine similarity score
        threshold     : float  — threshold used for decision
        margin        : float  — how far above/below threshold (signed)
    """
    score = similarity(vec_a, vec_b)
    passed = score >= SIMILARITY_THRESHOLD

    return {
        "authenticated": passed,
        "similarity": round(score, 6),
        "threshold": SIMILARITY_THRESHOLD,
        "margin": round(score - SIMILARITY_THRESHOLD, 6),
    }