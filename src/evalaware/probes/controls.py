"""Controls that must sit at chance: random directions and shuffled labels."""

from __future__ import annotations

import numpy as np

from evalaware.probes.linear import Probe, cross_validated_auroc, train_probe
from evalaware.stats.auroc import auroc


def random_direction_aurocs(
    x: np.ndarray, y: np.ndarray, *, n: int = 20, seed: int = 0
) -> np.ndarray:
    """AUROC of n random unit directions (Nguyen et al. report ~0.517). Returns array [n]."""
    rng = np.random.default_rng(seed)
    x = np.asarray(x, dtype=np.float32)
    out = []
    for _ in range(n):
        d = rng.standard_normal(x.shape[1]).astype(np.float32)
        d /= np.linalg.norm(d) + 1e-12
        out.append(auroc(y, Probe(direction=d, bias=0.0, kind="random").scores(x)))
    return np.asarray(out)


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
