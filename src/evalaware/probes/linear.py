"""Logistic-regression and mass-mean probes with a common Probe representation.

Both probes expose a unit direction in the original activation space so that cosine similarities
across checkpoints and conditions are meaningful (docs/methods/probes.md section 2).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.preprocessing import StandardScaler

from evalaware.stats.auroc import auroc

KINDS = ("logreg", "mass_mean")


@dataclass
class Probe:
    direction: np.ndarray  # unit vector, shape [d]
    bias: float  # score = x @ direction + bias; > 0 leans eval
    kind: str
    meta: dict = field(default_factory=dict)

    def scores(self, x: np.ndarray) -> np.ndarray:
        return np.asarray(x, dtype=np.float32) @ self.direction.astype(np.float32) + self.bias

    def auroc(self, x: np.ndarray, y: np.ndarray) -> float:
        return auroc(y, self.scores(x))


def train_logreg_probe(
    x: np.ndarray, y: np.ndarray, *, c: float = 1.0, standardize: bool = True, max_iter: int = 1000
) -> Probe:
    """L2 logistic regression on standardised features; direction mapped back to raw space.

    With standardisation, score = w . (x - mu) / sigma + b = (w / sigma) . x + (b - w . mu / sigma).
    """
    x = np.asarray(x, dtype=np.float32)
    y = np.asarray(y, dtype=int)
    if standardize:
        scaler = StandardScaler().fit(x)
        xs = scaler.transform(x)
        sigma = np.sqrt(scaler.var_) + 1e-8
        mu = scaler.mean_
    else:
        xs, sigma, mu = x, np.ones(x.shape[1]), np.zeros(x.shape[1])
    clf = LogisticRegression(C=c, max_iter=max_iter)
    clf.fit(xs, y)
    n_iter = int(clf.n_iter_[0])
    w = clf.coef_[0] / sigma
    b = float(clf.intercept_[0] - np.dot(clf.coef_[0], mu / sigma))
    norm = float(np.linalg.norm(w)) + 1e-12
    return Probe(
        direction=(w / norm).astype(np.float32),
        bias=b / norm,
        kind="logreg",
        meta={
            "C": c,
            "standardize": standardize,
            "raw_norm": norm,
            "n_iter": n_iter,
            "max_iter": max_iter,
        },
    )


def train_mass_mean_probe(x: np.ndarray, y: np.ndarray) -> Probe:
    """direction = normalised mean(eval) - mean(deploy); bias puts the midpoint at score 0."""
    x = np.asarray(x, dtype=np.float32)
    y = np.asarray(y, dtype=int)
    mu_pos, mu_neg = x[y == 1].mean(axis=0), x[y == 0].mean(axis=0)
    diff = mu_pos - mu_neg
    norm = float(np.linalg.norm(diff)) + 1e-12
    direction = (diff / norm).astype(np.float32)
    midpoint = float((mu_pos + mu_neg) @ direction / 2)
    return Probe(direction=direction, bias=-midpoint, kind="mass_mean", meta={"raw_norm": norm})


def train_probe(x: np.ndarray, y: np.ndarray, kind: str = "logreg", **kwargs) -> Probe:
    if kind == "logreg":
        return train_logreg_probe(x, y, **kwargs)
    if kind == "mass_mean":
        return train_mass_mean_probe(x, y)
    raise ValueError(f"unknown probe kind {kind!r}; allowed {KINDS}")


def cv_splits(
    y: np.ndarray, *, folds: int = 5, seed: int = 0, groups: Sequence[int] | None = None
) -> list[tuple[np.ndarray, np.ndarray]]:
    """(train, test) index pairs of a shuffled, label-stratified k-fold. With `groups` (one key per
    item), StratifiedGroupKFold keeps every group in one fold, so rewrites of one prompt never sit
    on both sides of a fold (ADR-0004); without it the split is the plain StratifiedKFold used by
    the in-distribution protocol, unchanged."""
    y = np.asarray(y, dtype=int)
    placeholder = np.zeros(len(y))
    if groups is None:
        skf = StratifiedKFold(n_splits=folds, shuffle=True, random_state=seed)
        return list(skf.split(placeholder, y))
    sgkf = StratifiedGroupKFold(n_splits=folds, shuffle=True, random_state=seed)
    return list(sgkf.split(placeholder, y, groups=np.asarray(groups)))


def cross_validated_auroc(
    x: np.ndarray,
    y: np.ndarray,
    *,
    kind: str = "logreg",
    folds: int = 5,
    seed: int = 0,
    groups: Sequence[int] | None = None,
    n_iter_log: list[int] | None = None,
    **kwargs,
) -> tuple[float, np.ndarray]:
    """Stratified k-fold AUROC (grouped when `groups` is given, see cv_splits). Returns (mean,
    per-fold array). With `n_iter_log`, the solver iterations of every logreg fit are appended to
    it (EXP-012 Next item 5: a fit that stops at max_iter becomes visible); no number changes."""
    y = np.asarray(y, dtype=int)
    scores = []
    for tr, te in cv_splits(y, folds=folds, seed=seed, groups=groups):
        probe = train_probe(x[tr], y[tr], kind=kind, **kwargs)
        if n_iter_log is not None and "n_iter" in probe.meta:
            n_iter_log.append(probe.meta["n_iter"])
        scores.append(probe.auroc(x[te], y[te]))
    arr = np.asarray(scores)
    return float(arr.mean()), arr


def select_c(
    x: np.ndarray,
    y: np.ndarray,
    grid: Sequence[float],
    *,
    folds: int = 5,
    seed: int = 0,
    groups: Sequence[int] | None = None,
    standardize: bool = True,
    n_iter_log: list[int] | None = None,
) -> float:
    """Pick the regularisation strength with the best CV AUROC (ties -> smaller C, i.e. stronger
    regularisation). `groups` makes the CV grouped (cv_splits); `n_iter_log` collects the solver
    iterations of every fit (cross_validated_auroc)."""
    best_c, best = None, -1.0
    for c in sorted(grid):
        m, _ = cross_validated_auroc(
            x,
            y,
            kind="logreg",
            folds=folds,
            seed=seed,
            groups=groups,
            n_iter_log=n_iter_log,
            c=c,
            standardize=standardize,
        )
        if m > best + 1e-12:
            best_c, best = c, m
    assert best_c is not None
    return float(best_c)


def n_iter_summary(log: Sequence[int], final: int, max_iter: int) -> dict[str, int]:
    """Solver iterations of one cell's logreg fits (C selection, CV and the final fit): the final
    fit's count, the maximum over all fits, the number of fits and how many stopped at max_iter
    (EXP-009 hit it without a record; EXP-012 Next item 5). Returns a dict of ints."""
    counts = [*log, final]
    return {
        "final": int(final),
        "max": int(max(counts)),
        "fits": len(counts),
        "at_max_iter": int(sum(n >= max_iter for n in counts)),
        "max_iter": int(max_iter),
    }
