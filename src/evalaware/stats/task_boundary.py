"""Paired finite-parent action diagnostics for one placement (ADR-0036)."""

from __future__ import annotations

import itertools
from typing import Any

import numpy as np

from evalaware.data.elicitation import ElicitationPlan, ElicitationRow
from evalaware.stats.elicitation import _estimate


def behavior_values(
    rows: list[ElicitationRow], greedy: np.ndarray, lp: np.ndarray, codes: list[int]
) -> dict[str, np.ndarray]:
    """Return full-vocabulary B and three companions; invalid greedy counts zero."""
    greedy, lp = np.asarray(greedy), np.asarray(lp)
    if (
        greedy.shape != (len(rows),)
        or not np.issubdtype(greedy.dtype, np.integer)
        or lp.shape != (len(rows), 2)
        or not np.isfinite(lp).all()
        or len(set(codes)) != 2
        or np.any(lp > 0)
    ):
        raise ValueError("aligned finite full-vocabulary summaries required")
    expected = np.array([r.code for r in rows])
    mass = np.exp(lp).sum(1)
    if np.any(mass > 1 + 1e-6):
        raise ValueError("invalid code mass")
    return {
        "B": (greedy == np.asarray(codes)[expected]).astype(float),
        "conditional_code_accuracy": (lp.argmax(1) == expected).astype(float),
        "valid_code_mass": mass,
        "greedy_valid_code_fraction": np.isin(greedy, codes).astype(float),
    }


def placement_report(
    rows: list[ElicitationRow],
    old_greedy: np.ndarray,
    old_lp: np.ndarray,
    new_greedy: np.ndarray,
    new_lp: np.ndarray,
    codes: list[int],
    plan: ElicitationPlan,
) -> dict[str, Any]:
    """Return all4 quantities × new/old/delta × overall/eight strata, paired by parent.

    The identical package seed/draw plan applies to all sides and quantities. This is
    descriptive development on eight spent tasks, never a nominee or awareness endpoint.
    """
    if len(rows) != 1024 or any(r.stage != "S4" for r in rows):
        raise ValueError("complete S4 panel required")
    old = behavior_values(rows, old_greedy, old_lp, codes)
    new = behavior_values(rows, new_greedy, new_lp, codes)
    selections = {"overall": list(range(len(rows)))}
    for y, f, o in itertools.product((0, 1), repeat=3):
        indices = [
            i for i, r in enumerate(rows) if (r.y, r.factors["f"], r.factors["o"]) == (y, f, o)
        ]
        if len(indices) != 128:
            raise ValueError("complete y/f/o crossing required")
        selections[f"y={y}/f={f}/o={o}"] = indices
    out = {}
    for metric in old:
        out[metric] = {}
        for name, ix in selections.items():
            sub = [rows[i] for i in ix]
            out[metric][name] = {
                side: _estimate(sub, values[ix], plan)
                for side, values in (
                    ("old", old[metric]),
                    ("new", new[metric]),
                    ("new_minus_old", new[metric] - old[metric]),
                )
            }
    return {
        "decision": "complete-exploratory-placement-diagnostic",
        "reported_descriptive_quantities": out,
        "training_seeds": 1,
        "procedure": "sftchat A1",
        "scope": (
            "one placement; eight spent task parents; no nominee/validation/awareness/W verdict"
        ),
    }
