"""Fixed source/label-macro parameter-deletion summaries (ADR-0037)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from evalaware.probes.endpoint_diagnostics import pair_statistic
from evalaware.probes.specificity import pair_wins
from evalaware.stats.paired_format import BootstrapPlan, bootstrap_plan, load_paired_config


def cohort_plan(pairs: pd.DataFrame, seed: int, draws: int) -> BootstrapPlan:
    """Return source-stratified whole-pair draws without unrelated null-pair RNG calls."""
    import dataclasses

    cfg = dataclasses.replace(load_paired_config(), seed=seed, n_bootstrap=draws)
    return bootstrap_plan(pairs, pd.DataFrame(columns=["null_pair_id"]), cfg)


def state_values(
    pairs: pd.DataFrame, scores: np.ndarray, plan: BootstrapPlan
) -> dict[str, tuple[float, np.ndarray]]:
    """Return W/gap for canonical interleaved b,f scores using the registered macro weights."""
    if scores.shape != (2 * len(pairs),) or not np.isfinite(scores).all():
        raise ValueError("finite interleaved paired scores required")
    index = np.arange(0, len(scores), 2), np.arange(1, len(scores), 2)
    return {
        "w": pair_statistic(pairs, pair_wins(scores, index), plan, "macro"),
        "gap": pair_statistic(pairs, scores[::2].astype(float) - scores[1::2], plan, "macro"),
    }


def component_profile(
    pairs: pd.DataFrame, scores: dict[str, np.ndarray], plan: BootstrapPlan, alpha: float
) -> dict[str, Any]:
    """Return all44 state/factorial point/draw summaries; no seed or causal-share inference."""
    expected = {"base"} | {
        f"{arm}/{part}"
        for arm in ("wild_free", "wild_bench")
        for part in ("full", "attention", "mlp")
    }
    if set(scores) != expected:
        raise ValueError("all seven fixed states required")
    panel = {state: state_values(pairs, s, plan) for state, s in scores.items()}
    coefficients = {state: {state: 1} for state in scores}
    for arm in ("wild_free", "wild_bench"):
        for part in ("full", "attention", "mlp"):
            coefficients[f"{arm}/{part}-base"] = {f"{arm}/{part}": 1, "base": -1}
        for part in ("attention", "mlp"):
            coefficients[f"{arm}/full-{part}"] = {f"{arm}/full": 1, f"{arm}/{part}": -1}
        coefficients[f"{arm}/interaction"] = {
            f"{arm}/full": 1,
            f"{arm}/attention": -1,
            f"{arm}/mlp": -1,
            "base": 1,
        }
    for part in ("full", "attention", "mlp"):
        coefficients[f"benchmark-free/{part}"] = {
            f"wild_bench/{part}": 1,
            f"wild_free/{part}": -1,
        }
    result = {}
    for name, terms in coefficients.items():
        for metric in ("w", "gap"):
            point = sum(c * panel[s][metric][0] for s, c in terms.items())
            draws = sum(c * panel[s][metric][1] for s, c in terms.items())
            result[f"{name}/{metric}"] = {
                "point": point,
                "interval": np.quantile(draws, [alpha / 2, 1 - alpha / 2]).tolist(),
                "draws": draws.tolist(),
            }
    if len(result) != 44:
        raise ValueError("fixed44-family accounting changed")
    return result
