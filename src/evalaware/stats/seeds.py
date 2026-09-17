"""Aggregation over training seeds and the residual eval-awareness quantity."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
from scipy import stats as sps


@dataclass(frozen=True)
class SeedSummary:
    mean: float
    sd: float
    n: int
    ci_low: float
    ci_high: float
    confidence: float

    def as_dict(self) -> dict[str, float]:
        return {
            "mean": self.mean,
            "sd": self.sd,
            "n": self.n,
            "ci_low": self.ci_low,
            "ci_high": self.ci_high,
        }


def summarize_seeds(values: Sequence[float], confidence: float = 0.95) -> SeedSummary:
    """Mean, sample sd and t-based CI over seeds (the unit of analysis for condition claims)."""
    v = np.asarray(values, dtype=np.float64)
    n = v.size
    if n == 0:
        raise ValueError("no values")
    mean = float(v.mean())
    if n == 1:
        return SeedSummary(mean, float("nan"), 1, float("nan"), float("nan"), confidence)
    sd = float(v.std(ddof=1))
    half = sps.t.ppf(0.5 + confidence / 2, df=n - 1) * sd / np.sqrt(n)
    return SeedSummary(mean, sd, n, mean - half, mean + half, confidence)


def residual_eval_awareness(probe_auroc: float, baseline_aurocs: Mapping[str, float]) -> float:
    """probe AUROC minus the best surface-feature baseline AUROC on the same items (ADR-0002)."""
    if not baseline_aurocs:
        raise ValueError("baseline_aurocs is empty; run evalaware.probes.baselines first")
    return float(probe_auroc - max(baseline_aurocs.values()))
