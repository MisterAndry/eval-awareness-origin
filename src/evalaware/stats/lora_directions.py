"""Conditional learned/mirror/reflection-ensemble summaries (ADR-0038)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from evalaware.stats.lora_components import state_values
from evalaware.stats.paired_format import BootstrapPlan


def direction_profile(
    pairs: pd.DataFrame,
    scores: dict[str, np.ndarray],
    plan: BootstrapPlan,
    control_seeds: list[int],
    alpha: float,
) -> dict[str, Any]:
    """Return all108 paired summaries, averaging statistics not scores for controls.

    Intervals condition on eight fixed perturbations; no perturbation/training population test.
    """
    expected = {"base"} | {
        f"{arm}/{part}"
        for arm in ("wild_free", "wild_bench")
        for part in ["full", "mirror"] + [f"reflect{i}" for i in control_seeds]
    }
    if set(scores) != expected or control_seeds != list(range(8)):
        raise ValueError("complete fixed21state/eight-control panel required")
    values = {state: state_values(pairs, s, plan) for state, s in scores.items()}
    coeff = {state: {state: 1.0} for state in scores}
    for state in scores:
        if state != "base":
            coeff[state + "-base"] = {state: 1.0, "base": -1.0}
    means = {}
    for arm in ("wild_free", "wild_bench"):
        means[arm] = {f"{arm}/reflect{i}": 1 / len(control_seeds) for i in control_seeds}
        coeff[arm + "/reflection_mean"] = means[arm]
        coeff[arm + "/reflection_mean-base"] = {**means[arm], "base": -1.0}
        for part in ("full", "mirror"):
            coeff[f"{arm}/{part}-reflection_mean"] = {
                f"{arm}/{part}": 1.0,
                **{state: -c for state, c in means[arm].items()},
            }
        coeff[arm + "/full-mirror"] = {arm + "/full": 1.0, arm + "/mirror": -1.0}
    for part in ("full", "mirror"):
        coeff["benchmark-free/" + part] = {"wild_bench/" + part: 1.0, "wild_free/" + part: -1.0}
    coeff["benchmark-free/reflection_mean"] = {
        **means["wild_bench"],
        **{s: -c for s, c in means["wild_free"].items()},
    }
    out = {}
    for name, terms in coeff.items():
        for metric in ("w", "gap"):
            point = sum(c * values[state][metric][0] for state, c in terms.items())
            draws = sum(c * values[state][metric][1] for state, c in terms.items())
            out[name + "/" + metric] = dict(
                point=point,
                interval=np.quantile(draws, [alpha / 2, 1 - alpha / 2]).tolist(),
                draws=draws.tolist(),
            )
    if len(out) != 108:
        raise ValueError("fixed108state/contrast quantities required")
    return out
