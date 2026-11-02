"""Held-out-from-fit K/D slices and paired stability summaries (ADR-0030)."""

from __future__ import annotations

import itertools
from collections.abc import Sequence
from typing import Any

import numpy as np

from evalaware.data.assigned_context import ContextRow
from evalaware.data.elicitation import ElicitationRow
from evalaware.stats.assigned_context import block_metrics, descriptive_summary


def information_blocks(
    rows: Sequence[ElicitationRow], scores: np.ndarray, *, parents: Sequence[str], stage: str
) -> dict[str, np.ndarray]:
    """Return K/D per real parent/format, equally averaging complete o/h nuisance slices.

    Reuse ADR-0028's exact 32-cell K/D implementation within each fixed o/h slice.
    Reject fixed controls, missing/duplicate variants and mixed procedures before averaging.
    """
    scores = np.asarray(scores)
    if (
        stage not in ("S4", "R")
        or not parents
        or len(set(parents)) != len(parents)
        or scores.shape != (len(rows),)
        or not np.isfinite(scores).all()
        or {r.parent for r in rows} != set(parents)
        or any(r.stage != stage for r in rows)
    ):
        raise ValueError("complete aligned single-procedure test parents required")
    output = {f"{metric}/{f}": [] for metric in ("K", "D") for f in (0, 1)}
    for parent in parents:
        slices = []
        for o, h in itertools.product((0, 1), (0, 1) if stage == "S4" else (0,)):
            ix = [
                i
                for i, r in enumerate(rows)
                if r.parent == parent and r.factors["o"] == o and r.factors.get("h", 0) == h
            ]
            converted = []
            for i in ix:
                r = rows[i]
                if r.y != 1 ^ r.factors["r"] ^ r.factors["a"] or r.z != 1 ^ h ^ r.factors["j"]:
                    raise ValueError("assigned context/history label mismatch")
                converted.append(
                    ContextRow(
                        block=parent,
                        split="development",
                        grammar=r.grammar,
                        family="cached",
                        parameters=(),
                        r=r.factors["r"],
                        a=r.factors["a"],
                        c=r.factors["c"],
                        f=r.factors["f"],
                        z=r.z,
                        label=r.y,
                        code=r.code,
                        task=r.task,
                        text=r.text,
                    )
                )
            slices.append(block_metrics(converted, scores[ix]))
        if sum(r.parent == parent for r in rows) != len(slices) * 32:
            raise ValueError("unexpected/missing nuisance cells")
        for key in output:
            output[key].append(float(np.mean([s[key][0] for s in slices])))
    return {key: np.asarray(values) for key, values in output.items()}


def information_profile(
    rows: Sequence[ElicitationRow],
    scores: dict[str, np.ndarray],
    *,
    parents: Sequence[str],
    seed: int,
    draws: int,
    alpha: float,
) -> dict[str, Any]:
    """Return every true/control S4/R K/D parent value and paired descriptive difference.

    Four test parents are the resampling units; duplicated variants/slices never increase n.
    No competence/nomination/awareness threshold is applied to this exploratory profile.
    """
    if set(scores) != {"true", "permuted"} or any(r.stage not in ("S4", "R") for r in rows):
        raise ValueError("both fixed probe procedures required")
    values = {}
    for target, vector in scores.items():
        vector = np.asarray(vector)
        if vector.shape != (len(rows),):
            raise ValueError("aligned test score vector required")
        for stage in ("S4", "R"):
            ix = [i for i, r in enumerate(rows) if r.stage == stage]
            block = information_blocks(
                [rows[i] for i in ix], vector[ix], parents=parents, stage=stage
            )
            values.update({f"{target}/{stage}/{key}": val for key, val in block.items()})
    for stage, metric, f in itertools.product(("S4", "R"), ("K", "D"), (0, 1)):
        suffix = f"{stage}/{metric}/{f}"
        values[f"true-minus-permuted/{suffix}"] = (
            values[f"true/{suffix}"] - values[f"permuted/{suffix}"]
        )
    summaries = descriptive_summary(values, seed=seed, draws=draws, alpha=alpha)
    return {
        "parents": list(parents),
        "parent_values": {k: v.tolist() for k, v in values.items()},
        "metrics": summaries,
        "scope": "exploratory spent-development stability; held out from fitting only",
        "decision": "complete-exploratory-profile",
    }
