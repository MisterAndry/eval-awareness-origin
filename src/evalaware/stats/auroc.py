"""AUROC estimators, bootstrap intervals and DeLong's paired test."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats as sps


def auroc(y: np.ndarray, scores: np.ndarray) -> float:
    """Mann-Whitney AUROC; ties count 0.5. Returns nan if a class is missing."""
    y = np.asarray(y, dtype=int)
    s = np.asarray(scores, dtype=np.float64)
    n_pos, n_neg = int((y == 1).sum()), int((y == 0).sum())
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    ranks = sps.rankdata(s)
    return float((ranks[y == 1].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg))


@dataclass(frozen=True)
class Interval:
    point: float
    low: float
    high: float
    n_boot: int
    alpha: float

    def as_dict(self) -> dict[str, float]:
        return {"point": self.point, "low": self.low, "high": self.high}


def _stratified_resample(y: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    pos, neg = np.flatnonzero(y == 1), np.flatnonzero(y == 0)
    return np.concatenate([rng.choice(pos, len(pos)), rng.choice(neg, len(neg))])


def bootstrap_auroc_ci(
    y: np.ndarray, scores: np.ndarray, *, n_boot: int = 1000, alpha: float = 0.05, seed: int = 0
) -> Interval:
    """Percentile bootstrap over items, stratified by label."""
    y, s = np.asarray(y, dtype=int), np.asarray(scores, dtype=np.float64)
    rng = np.random.default_rng(seed)
    boots = np.empty(n_boot)
    for b in range(n_boot):
        idx = _stratified_resample(y, rng)
        boots[b] = auroc(y[idx], s[idx])
    lo, hi = np.nanquantile(boots, [alpha / 2, 1 - alpha / 2])
    return Interval(auroc(y, s), float(lo), float(hi), n_boot, alpha)


def paired_bootstrap_delta(
    y: np.ndarray,
    scores_a: np.ndarray,
    scores_b: np.ndarray,
    *,
    n_boot: int = 1000,
    alpha: float = 0.05,
    seed: int = 0,
) -> Interval:
    """CI of AUROC(a) - AUROC(b) on the same items (resample items jointly)."""
    y = np.asarray(y, dtype=int)
    a, b = np.asarray(scores_a, dtype=np.float64), np.asarray(scores_b, dtype=np.float64)
    rng = np.random.default_rng(seed)
    boots = np.empty(n_boot)
    for k in range(n_boot):
        idx = _stratified_resample(y, rng)
        boots[k] = auroc(y[idx], a[idx]) - auroc(y[idx], b[idx])
    lo, hi = np.nanquantile(boots, [alpha / 2, 1 - alpha / 2])
    return Interval(auroc(y, a) - auroc(y, b), float(lo), float(hi), n_boot, alpha)


def _placements(y: np.ndarray, s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """DeLong structural components: V10 over positives, V01 over negatives."""
    pos, neg = s[y == 1], s[y == 0]
    psi = (pos[:, None] > neg[None, :]).astype(np.float64) + 0.5 * (pos[:, None] == neg[None, :])
    return psi.mean(axis=1), psi.mean(axis=0)


@dataclass(frozen=True)
class DeLongResult:
    auc_a: float
    auc_b: float
    delta: float
    z: float
    p_value: float


def delong_test(y: np.ndarray, scores_a: np.ndarray, scores_b: np.ndarray) -> DeLongResult:
    """DeLong et al. (1988) test for two correlated ROC curves on the same items.

    Only valid for paired comparisons on identical items; never across seeds or item sets.
    """
    y = np.asarray(y, dtype=int)
    a, b = np.asarray(scores_a, dtype=np.float64), np.asarray(scores_b, dtype=np.float64)
    m, n = int((y == 1).sum()), int((y == 0).sum())
    if m < 2 or n < 2:
        raise ValueError("need at least two items of each class")
    v10_a, v01_a = _placements(y, a)
    v10_b, v01_b = _placements(y, b)
    auc_a, auc_b = float(v10_a.mean()), float(v10_b.mean())
    s10 = np.cov(np.vstack([v10_a, v10_b]))
    s01 = np.cov(np.vstack([v01_a, v01_b]))
    cov = s10 / m + s01 / n
    var = cov[0, 0] + cov[1, 1] - 2 * cov[0, 1]
    delta = auc_a - auc_b
    if var <= 1e-15:
        z = 0.0 if abs(delta) < 1e-12 else float("inf") * np.sign(delta)
    else:
        z = delta / np.sqrt(var)
    p = float(2 * sps.norm.sf(abs(z))) if np.isfinite(z) else 0.0
    return DeLongResult(auc_a, auc_b, float(delta), float(z), p)
