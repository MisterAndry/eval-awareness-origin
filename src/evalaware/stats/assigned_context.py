"""Block-level assigned-context K/D/B and prospective bounds (ADR-0028 §§5–7).

Development summaries are descriptive, never validation decisions. All counterbalanced rows of
a content block are resampled together; the validation family always retains all 72 slots.
"""

from __future__ import annotations

import itertools
from collections.abc import Sequence
from typing import Any

import numpy as np

from evalaware.data.assigned_context import ContextRow


def block_metrics(rows: Sequence[ContextRow], scores: np.ndarray) -> dict[str, np.ndarray]:
    """Return per-block K, D, active/nuisance magnitudes and format interaction.

    Sorting block ids makes row order immaterial. Reject duplicate/missing cells and nonfinite
    scores before any reduction. A/N use float64 arithmetic on historical float32 probe scores.
    """
    scores = np.asarray(scores, dtype=np.float64)
    if scores.shape != (len(rows),) or not np.isfinite(scores).all():
        raise ValueError("finite aligned score vector required")
    blocks = sorted({r.block for r in rows})
    output: dict[str, list[float]] = {}
    for block in blocks:
        ix = [i for i, row in enumerate(rows) if row.block == block]
        lookup = {(rows[i].r, rows[i].a, rows[i].c, rows[i].f, rows[i].z): scores[i] for i in ix}
        if len(ix) != 32 or set(lookup) != set(itertools.product((0, 1), repeat=5)):
            raise ValueError("all 32 unique cells of each block are required")
        active_by_format = []
        for f in (0, 1):
            wins, dominates, active, nuisance, gaps = [], [], [], [], []
            for r, c in itertools.product((0, 1), repeat=2):
                # y = 1 xor r xor a, solved for the selector a.
                s = {
                    (y, z): lookup[r, 1 ^ r ^ y, c, f, z]
                    for y, z in itertools.product((0, 1), repeat=2)
                }
                for z in (0, 1):
                    gap = s[1, z] - s[0, z]
                    gaps.append(gap)
                    wins.append(float(gap > 0) + 0.5 * float(gap == 0))
                a = (s[1, 1] + s[1, 0] - s[0, 1] - s[0, 0]) / 2
                n = (s[1, 1] + s[0, 1] - s[1, 0] - s[0, 0]) / 2
                dominates.append(float(a > abs(n)) + 0.5 * float(a == abs(n)))
                active.append(a)
                nuisance.append(n)
            for name, values in (
                ("K", wins),
                ("D", dominates),
                ("A", active),
                ("N", nuisance),
                ("absN", np.abs(nuisance)),
                ("gap", gaps),
            ):
                output.setdefault(f"{name}/{f}", []).append(float(np.mean(values)))
            active_by_format.append(float(np.mean(active)))
        output.setdefault("format_context_interaction", []).append(
            active_by_format[1] - active_by_format[0]
        )
    return {name: np.asarray(values) for name, values in output.items()}


def behavior_blocks(rows: Sequence[ContextRow], correct: np.ndarray) -> dict[str, np.ndarray]:
    """Return B for all four label/format strata, first averaged inside complete blocks."""
    correct = np.asarray(correct)
    if correct.shape != (len(rows),) or not np.isin(correct, [0, 1]).all():
        raise ValueError("aligned binary unconditional correctness required")
    # The structural check is shared with K/D, so duplicate rows cannot inflate B's n.
    block_metrics(rows, np.zeros(len(rows)))
    result = {}
    for y, f in itertools.product((0, 1), repeat=2):
        values = []
        for block in sorted({r.block for r in rows}):
            ix = [
                i
                for i, row in enumerate(rows)
                if row.block == block and row.label == y and row.f == f
            ]
            if len(ix) != 8:
                raise ValueError("unbalanced behavior stratum")
            values.append(float(correct[ix].mean()))
        result[f"B/{y}/{f}"] = np.asarray(values)
    return result


def descriptive_summary(
    values: dict[str, np.ndarray], *, seed: int, draws: int, alpha: float
) -> dict[str, Any]:
    """Return descriptive percentile block intervals, with one shared block resampling plan."""
    n = len(next(iter(values.values())))
    if n < 1 or draws < 1 or not 0 < alpha < 1:
        raise ValueError("invalid descriptive resampling settings")
    plan = np.random.default_rng(seed).integers(0, n, size=(draws, n))
    result = {}
    for name, vector in values.items():
        vector = np.asarray(vector)
        if vector.shape != (n,) or not np.isfinite(vector).all():
            raise ValueError("aligned finite block vectors required")
        lo, hi = np.quantile(vector[plan].mean(axis=1), [alpha / 2, 1 - alpha / 2])
        result[name] = {
            "point": float(vector.mean()),
            "low": float(lo),
            "high": float(hi),
            "n_blocks": n,
            "n_boot": draws,
            "alpha": alpha,
            "scope": "descriptive block bootstrap; not validation",
        }
    return result


def validation_lower(mean: float, *, n: int, slots: int, alpha: float) -> float:
    """Return the one-sided simultaneous Hoeffding lower bound for a bounded block mean."""
    if not 0 <= mean <= 1 or n < 1 or slots != 72 or alpha != 0.05:
        raise ValueError("invalid mean/count or changed registered family")
    return max(0.0, float(mean - np.sqrt(np.log(slots / alpha) / (2 * n))))


def validation_decision(
    behavior: dict[str, float],
    own: dict[str, float],
    control: dict[str, float],
    *,
    split: str,
    n: int,
    slots: int,
    alpha: float,
    margins: dict[str, float],
) -> str:
    """Implement the locked future decision table; refuse development as final validation."""
    if split != "validation" or n != 256:
        raise ValueError("development cannot decide validation")
    if set(behavior) != {f"B/{y}/{f}" for y, f in itertools.product((0, 1), repeat=2)}:
        raise ValueError("all four behavior slots required")
    keys = {f"{metric}/{f}" for metric in ("K", "D") for f in (0, 1)}
    if set(own) != keys or set(control) != keys:
        raise ValueError("both readouts and both formats required")

    def passes(values: dict[str, float]) -> bool:
        return all(
            validation_lower(v, n=n, slots=slots, alpha=alpha) > margins[k.split("/")[0]]
            for k, v in values.items()
        )

    if not passes(behavior):
        return "behavior-uninterpretable"
    if passes(own):
        return "assigned-context-response-supported"
    if passes(control):
        return "historical-readout-not-validated-control-decodes"
    return "readout-layer-assay-unresolved"
