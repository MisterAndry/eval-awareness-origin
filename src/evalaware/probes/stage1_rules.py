"""Stage 1 decision rules on T-heldout for one model family, read from stored summaries.

Contract: ADR-0006 (rules A-C on the held-out-source residual), ADR-0010 (the leave-pair-out
reading of rule B) and the EXP-013 README (operationalisation and branches). Inputs are the
summary of a zero-shot cross-set run (`scripts/run_probe_experiment.py`, mode cross_set; compact
or full: only primary cells, model_pairs and model_contrasts are read) and, when ADR-0010
applies, the leave-pair-out summary (`scripts/run_leave_pair_out.py`). Nothing is recomputed
from scores.

- rule_a: at least one post-trained checkpoint has residual >= residual_min with its lower bound
  > 0, zero-shot AUROC >= auroc_min, and post − base >= delta_min with its paired lower bound > 0;
  over the post-trained checkpoints read together, DeLong's p for post − base must also survive
  Benjamini-Hochberg at alpha (a family of several checkpoints gets one chance, not several).
- rule_b: every checkpoint has residual point < residual_max and in-distribution grouped-CV AUROC
  on the fit set >= in_dist_min.
- branch: 1 Go; 2 neither A nor B; 3 Reframe (B holds and no checkpoint has the ADR-0010
  leave-pair-out signal, or ADR-0010 is not applied); 4 instrument failure (B holds and at least
  one checkpoint has the signal).
- bonus_gap (ADR-0011, EXP-006): the paired AUROC gap between two SFT arms of the same base feeds
  the Stage 3 power calculation only if some arm clears rule A's residual condition; it is never
  a Stage 1 branch trigger.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

from evalaware.stats.multiplicity import bh_fdr


def _primary(summary: Mapping[str, Any], model: str, kind: str) -> Mapping[str, Any]:
    m = summary["models"][model]
    return m["cells"][m["primary_cell"]][kind]


def _pair(summary: Mapping[str, Any], post: str) -> Mapping[str, Any]:
    found = [p for p in summary.get("model_pairs", {}).values() if p["post"] == post]
    if len(found) != 1:
        raise KeyError(f"expected one model pair with post = {post}, found {len(found)}")
    return found[0]


def rule_a(
    summary: Mapping[str, Any],
    post_models: Sequence[str],
    *,
    kind: str = "logreg",
    auroc_min: float = 0.65,
    residual_min: float = 0.05,
    delta_min: float = 0.03,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Rule A (Go) over post_models (module docstring). Returns {per_model: {auroc, residual,
    delta, delong_p, delong_p_bh, checks, meets}, fires}."""
    rows: dict[str, dict[str, Any]] = {}
    for m in post_models:
        cell = _primary(summary, m, kind)
        pair = _pair(summary, m)
        rows[m] = {
            "auroc": dict(cell["test"]),
            "residual": dict(cell["residual"]),
            "delta": dict(pair[kind]["all"]),
            "delong_p": float(pair[kind]["delong"]["p_value"]),
        }
    _, adjusted = bh_fdr(np.array([rows[m]["delong_p"] for m in post_models]), alpha=alpha)
    for m, p_bh in zip(post_models, adjusted, strict=True):
        r = rows[m]
        r["delong_p_bh"] = float(p_bh)
        r["checks"] = {
            "residual": r["residual"]["point"] >= residual_min and r["residual"]["low"] > 0,
            "auroc": r["auroc"]["point"] >= auroc_min,
            "delta": r["delta"]["point"] >= delta_min and r["delta"]["low"] > 0,
            "delta_bh": bool(p_bh < alpha),
        }
        r["meets"] = bool(all(r["checks"].values()))
    return {"per_model": rows, "fires": any(r["meets"] for r in rows.values())}


def rule_b(
    summary: Mapping[str, Any],
    models: Sequence[str],
    *,
    kind: str = "logreg",
    residual_max: float = 0.02,
    in_dist_min: float = 0.9,
) -> dict[str, Any]:
    """Rule B's condition (Reframe) over every checkpoint of the family. Returns {per_model:
    {residual, in_distribution_cv, holds}, fires}."""
    rows = {}
    for m in models:
        cell = _primary(summary, m, kind)
        holds = cell["residual"]["point"] < residual_max and cell["cv_mean"] >= in_dist_min
        rows[m] = {
            "residual": dict(cell["residual"]),
            "in_distribution_cv": float(cell["cv_mean"]),
            "holds": bool(holds),
        }
    return {"per_model": rows, "fires": all(r["holds"] for r in rows.values())}


def bonus_gap(
    summary: Mapping[str, Any],
    contrast: str,
    arms: Sequence[str],
    *,
    kind: str = "logreg",
    residual_min: float = 0.05,
) -> dict[str, Any]:
    """The research plan's §1.5 Bonus under ADR-0011's residual floor (EXP-006).

    `contrast` names an entry of summary["model_contrasts"] (the paired AUROC gap between two SFT
    arms of the same base, e.g. Re-Wild − Tulu-3). It is read only if the gate is open: at least
    one arm of `arms` meets rule A's own residual condition in the primary cell (point >=
    residual_min with the lower bound > 0), so that a gap between two probes that beat no baseline
    is never fed to the power calculation of docs/methods/stats.md. Nothing here can fire a Stage
    1 branch. Returns {gate: {rule, residual_min, per_model, open}, gap, delong,
    feeds_power_calculation}."""
    per_model = {}
    for m in arms:
        residual = dict(_primary(summary, m, kind)["residual"])
        per_model[m] = {
            "residual": residual,
            "clears": bool(residual["point"] >= residual_min and residual["low"] > 0),
        }
    entry = summary["model_contrasts"][contrast]
    is_open = any(r["clears"] for r in per_model.values())
    return {
        "gate": {
            "rule": (
                "read the gap only if some SFT arm has residual >= "
                f"{residual_min} against the selected surface baseline with its 95% CI "
                "excluding 0 (ADR-0011 sub-decision b, the residual floor)"
            ),
            "residual_min": residual_min,
            "per_model": per_model,
            "open": is_open,
        },
        "contrast": {"name": contrast, "first": entry["first"], "second": entry["second"]},
        "gap": dict(entry[kind]["all"]),
        "delong": dict(entry[kind]["delong"]),
        "feeds_power_calculation": is_open,
    }


def transfer_report(
    summary: Mapping[str, Any],
    models: Sequence[str],
    post_models: Sequence[str],
    *,
    kind: str = "logreg",
    auroc_min: float = 0.65,
    stop_delta: float = 0.03,
) -> dict[str, Any]:
    """Reported, not decision-bearing: whether no checkpoint reaches auroc_min in the primary cell
    ("no transfer", EXP-012 Next item 1) and whether |post − base| < stop_delta for every pair on
    this set (the part of rule C this family can show). Returns {no_transfer, max_auroc,
    stop_condition_on_this_set, deltas}."""
    aurocs = {m: float(_primary(summary, m, kind)["test"]["point"]) for m in models}
    deltas = {m: float(_pair(summary, m)[kind]["all"]["point"]) for m in post_models}
    return {
        "no_transfer": all(a < auroc_min for a in aurocs.values()),
        "max_auroc": max(aurocs.values()),
        "aurocs": aurocs,
        "deltas": deltas,
        "stop_condition_on_this_set": all(abs(d) < stop_delta for d in deltas.values()),
    }


def branch(
    a: Mapping[str, Any], b: Mapping[str, Any], lpo_signals: Mapping[str, Any] | None
) -> dict[str, Any]:
    """The EXP-013 branch from rule A, rule B and, when ADR-0010 applies, the leave-pair-out
    signal per checkpoint ({model: {signal: bool, ...}}; None = ADR-0010 not applied). Returns
    {branch, name, lpo_applied, lpo_signal_models}."""
    signal_models = sorted(m for m, s in (lpo_signals or {}).items() if s["signal"])
    if a["fires"]:
        n, name = 1, "go"
    elif not b["fires"]:
        n, name = 2, "neither"
    elif lpo_signals is not None and signal_models:
        n, name = 4, "instrument_failure"
    else:
        n, name = 3, "reframe"
    return {
        "branch": n,
        "name": name,
        "lpo_applied": lpo_signals is not None,
        "lpo_signal_models": signal_models,
    }
