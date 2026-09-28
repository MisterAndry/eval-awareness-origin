"""Fit the ADR-0016 format controls on T-2x2 activations only (probes.md 10).

The caller supplies aligned fit Items and one checkpoint's activation matrix. No T-format
labels or scores participate in fitting, sign orientation, C selection or random directions.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence

import numpy as np

from evalaware.data.schema import Item
from evalaware.probes.controls import random_unit_directions
from evalaware.probes.linear import Probe, select_c, train_probe
from evalaware.stats.auroc import auroc
from evalaware.utils.config import ProbeConfig


def ladder_keep(item: Item, seed: int) -> bool:
    """Keep a counterexample group iff the final ladder hash byte is odd (ADR-0016 P2.2)."""
    if item.meta["cell"] not in {
        "bench_deploy_rewritten",
        "bench_deploy_formal",
        "casual_eval_mutual",
    }:
        return True
    group_id = item.meta["group"]
    digest = hashlib.sha256(f"{seed}:ladder:{group_id}".encode()).digest()
    return bool(digest[-1] % 2)


def readout_masks(items: Sequence[Item], seed: int) -> dict[str, np.ndarray]:
    """Return L0, PC1, L1 and L2 fit masks; L1 hashes groups, never labels."""
    if not items:
        raise ValueError("fit set is empty")
    cells = np.asarray([it.meta["cell"] for it in items])
    all_rows = np.ones(len(items), dtype=bool)
    return {
        "L0": all_rows,
        "PC1": all_rows.copy(),
        "L1": np.asarray([ladder_keep(it, seed) for it in items], dtype=bool),
        "L2": np.isin(cells, ["bench_eval", "casual_deploy_matched"]),
    }


def fit_format_readouts(
    x_fit: np.ndarray, items: Sequence[Item], cfg: ProbeConfig, *, seed: int
) -> dict[str, Probe]:
    """Return refit L0/PC1/L1/L2 logreg probes at the caller's primary activation cell.

    C is selected by grouped five-fold CV within each rung using cfg.logreg_c_grid. The
    same standardisation and logistic fitting as Stage 1 are used. Scores come from the
    resulting Probe.scores decision function.
    """
    x = np.asarray(x_fit, dtype=np.float32)
    if len(x) != len(items):
        raise ValueError("fit activations and items differ in length")
    masks = readout_masks(items, seed)
    labels = np.asarray([it.label for it in items], dtype=int)
    formats = np.asarray([it.meta["format"] == "benchmark" for it in items], dtype=int)
    groups = np.asarray([it.meta["group"] for it in items])
    out = {}
    for name, mask in masks.items():
        y = formats[mask] if name == "PC1" else labels[mask]
        if len(set(y)) != 2:
            raise ValueError(f"{name}: fit subset lacks one target class")
        c = select_c(
            x[mask], y, cfg.logreg_c_grid, folds=cfg.cv_folds, seed=seed, groups=groups[mask]
        )
        out[name] = train_probe(x[mask], y, kind="logreg", c=c, standardize=cfg.standardize)
    return out


def oriented_random_readouts(
    x_fit: np.ndarray, items: Sequence[Item], *, n: int, seed: int
) -> list[Probe]:
    """Return NC2's n Gaussian directions, fit-standardised and oriented on fit labels.

    Each Probe maps the fit-set standardisation back into raw coordinates, so the same
    fit statistics apply to every T-format rendering. This matches the Stage 1 random
    direction control's standardisation without using any test-set item to choose a sign.
    """
    x = np.asarray(x_fit, dtype=np.float32)
    y = np.asarray([it.label for it in items], dtype=int)
    mu = x.mean(axis=0)
    sd = x.std(axis=0) + 1e-6
    standardized = (x - mu) / sd
    out = []
    for raw in random_unit_directions(x.shape[1], n=n, seed=seed):
        sign = 1 if auroc(y, standardized @ raw) >= 0.5 else -1
        direction = sign * raw / sd
        bias = -float(mu @ direction)
        norm = float(np.linalg.norm(direction))
        out.append(
            Probe(
                direction=direction / norm, bias=bias / norm, kind="random", meta={"fit_sign": sign}
            )
        )
    return out


def random_direction_comparison(
    primary: float, random_values: Sequence[float]
) -> dict[str, object]:
    """Return NC2's reported range and conservative descending rank (ties count ahead)."""
    values = np.asarray(random_values, dtype=float)
    if not len(values) or not np.isfinite(values).all() or not np.isfinite(primary):
        raise ValueError("NC2 comparison needs finite scores")
    return {
        "random_values": values.tolist(),
        "random_min": float(values.min()),
        "random_max": float(values.max()),
        "primary_rank": int(1 + np.sum(values >= primary)),
        "primary_inside_range": bool(values.min() <= primary <= values.max()),
    }


def fixed_readout_scores(
    reference: Probe, x_other: np.ndarray, *, reference_base: str, other_base: str
) -> np.ndarray:
    """Apply an unchanged reference direction, bias and scale to a same-base checkpoint."""
    if reference_base != other_base:
        raise ValueError("fixed readout requires the same base checkpoint")
    return reference.scores(x_other)


def null_interval_count(intervals: Mapping[str, tuple[float, float]]) -> int:
    """Count NC1 null-W intervals excluding 0.5; diagnostic, never a branch."""
    return sum(low > 0.5 or high < 0.5 for low, high in intervals.values())
