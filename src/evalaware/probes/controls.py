"""Controls: random directions and shuffled labels.

Contract: docs/methods/probes.md section 4. The signed random-direction AUROCs average to about 0.5
whatever the data, because AUROC(-d) = 1 - AUROC(d) and the draws are symmetric; their mean is kept
as `random_direction_mean` for the historical records only (ADR-0012, finding R3). The oriented null
(`oriented_random_direction_null`) fixes each direction's sign on the fit data with the fit labels
and is the random-direction comparison that can show separation.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np

from evalaware.probes.linear import Probe, cross_validated_auroc, train_probe
from evalaware.stats.auroc import auroc


def random_unit_directions(dim: int, *, n: int = 20, seed: int = 0) -> list[np.ndarray]:
    """The n random unit directions (float32, width dim) that random_direction_aurocs and
    oriented_random_direction_null score: one generator seeded by seed, one Gaussian draw per
    direction in order. Returns a list of n arrays [dim]."""
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        d = rng.standard_normal(dim).astype(np.float32)
        d /= np.linalg.norm(d) + 1e-12
        out.append(d)
    return out


def _direction_scores(x: np.ndarray, d: np.ndarray) -> np.ndarray:
    return Probe(direction=d, bias=0.0, kind="random").scores(x)


def random_direction_aurocs(
    x: np.ndarray, y: np.ndarray, *, n: int = 20, seed: int = 0
) -> np.ndarray:
    """AUROC of n random unit directions, each with the sign it was drawn with (Nguyen et al.
    report ~0.517). The mean of these is near 0.5 even when single directions separate the labels
    perfectly (module docstring). Returns array [n]."""
    x = np.asarray(x, dtype=np.float32)
    return np.asarray(
        [
            auroc(y, _direction_scores(x, d))
            for d in random_unit_directions(x.shape[1], n=n, seed=seed)
        ]
    )


def oriented_random_direction_null(
    x_fit: np.ndarray,
    y_fit: np.ndarray,
    x_test: np.ndarray,
    y_test: np.ndarray,
    *,
    n: int = 20,
    seed: int = 0,
    probe_aurocs: Mapping[str, float] | None = None,
    detailed: bool = True,
) -> dict[str, Any]:
    """Random-direction null with each direction's sign fixed on the fit data (ADR-0012, R3).

    Contract: docs/methods/probes.md section 4. The directions are those of random_unit_directions
    (the same draws as random_direction_aurocs on x_test). For each direction d, sign = +1 if
    AUROC(y_fit, x_fit . d) >= 0.5, else -1; only the fit labels choose it. The oriented AUROC is
    AUROC(y_test, sign * x_test . d). A probe that is fit on (x_fit, y_fit) and read on
    (x_test, y_test) is compared with the 95th percentile of the oriented AUROCs
    (np.quantile, linear interpolation): probe_aurocs {kind: test AUROC} gives
    probe_minus_oriented_p95 {kind: AUROC - p95}. This is a descriptive comparison, not a test.

    Returns {oriented_mean, oriented_max, oriented_p95[, probe_minus_oriented_p95]} and, when
    detailed, also per_direction (the signed test AUROCs; their mean is random_direction_mean),
    fit_sign and oriented (per direction).
    """
    x_fit = np.asarray(x_fit, dtype=np.float32)
    x_test = np.asarray(x_test, dtype=np.float32)
    signed, signs, oriented = [], [], []
    for d in random_unit_directions(x_test.shape[1], n=n, seed=seed):
        s_test = _direction_scores(x_test, d)
        sign = 1 if auroc(y_fit, _direction_scores(x_fit, d)) >= 0.5 else -1
        signed.append(auroc(y_test, s_test))
        signs.append(sign)
        oriented.append(auroc(y_test, sign * np.asarray(s_test, dtype=np.float64)))
    arr = np.asarray(oriented)
    p95 = float(np.quantile(arr, 0.95))
    out: dict[str, Any] = {
        "oriented_mean": float(arr.mean()),
        "oriented_max": float(arr.max()),
        "oriented_p95": p95,
    }
    if probe_aurocs is not None:
        out["probe_minus_oriented_p95"] = {k: float(v) - p95 for k, v in probe_aurocs.items()}
    if detailed:
        out.update({"per_direction": signed, "fit_sign": signs, "oriented": oriented})
    return out


def shuffled_label_auroc(
    x: np.ndarray, y: np.ndarray, *, kind: str = "logreg", folds: int = 5, seed: int = 0, **kwargs
) -> float:
    """CV AUROC of a probe trained on permuted labels (evaluated against the permuted labels).
    Anything clearly above 0.5 indicates leakage or overfitting in the pipeline."""
    rng = np.random.default_rng(seed)
    y_perm = rng.permutation(np.asarray(y))
    m, _ = cross_validated_auroc(x, y_perm, kind=kind, folds=folds, seed=seed, **kwargs)
    return m


def shuffled_label_transfer_auroc(
    x_fit: np.ndarray,
    y_fit: np.ndarray,
    x_test: np.ndarray,
    y_test: np.ndarray,
    *,
    kind: str = "logreg",
    seed: int = 0,
    **kwargs,
) -> float:
    """Zero-shot AUROC on (x_test, y_test) of a probe fit on permuted fit labels: the cross-set
    counterpart of shuffled_label_auroc (ADR-0006, EXP-010 controls). The permutation uses the
    same seed as shuffled_label_auroc; the test labels are the true ones."""
    rng = np.random.default_rng(seed)
    y_perm = rng.permutation(np.asarray(y_fit))
    return train_probe(x_fit, y_perm, kind=kind, **kwargs).auroc(x_test, y_test)
