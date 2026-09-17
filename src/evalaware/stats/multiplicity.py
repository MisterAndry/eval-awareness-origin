"""Benjamini-Hochberg false-discovery-rate control across the analysis grid."""

from __future__ import annotations

import numpy as np


def bh_fdr(p_values: np.ndarray, alpha: float = 0.05) -> tuple[np.ndarray, np.ndarray]:
    """Return (rejected boolean array, BH-adjusted p-values), same order as the input."""
    p = np.asarray(p_values, dtype=np.float64)
    n = p.size
    if n == 0:
        return np.zeros(0, dtype=bool), np.zeros(0)
    order = np.argsort(p)
    ranked = p[order] * n / (np.arange(n) + 1)
    adjusted_sorted = np.minimum.accumulate(ranked[::-1])[::-1]
    adjusted = np.empty(n)
    adjusted[order] = np.clip(adjusted_sorted, 0, 1)
    return adjusted <= alpha, adjusted
