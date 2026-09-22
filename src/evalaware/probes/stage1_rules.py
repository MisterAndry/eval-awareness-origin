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
- decision_inputs / lpo_decision_inputs (ADR-0012, review follow-up 4): the fields the rules
  read, extracted from a summary before it is rounded to 5 decimals for display. The runners
  write them unrounded to decision_inputs.json next to summary.json, in the same nested shape, so
  every function here reads either file. Which one an experiment's decision reads is fixed by its
  pre-registration (EXP-006 and earlier: the rounded summary.json).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

from evalaware.stats.multiplicity import bh_fdr

# Fields of a primary-cell classifier row that the rules and the report read.
DECISION_ROW_FIELDS = ("cv_mean", "cv_sd", "c", "test", "residual", "residual_vs_semantic")
LPO_DECISION_FIELDS = ("point", "low", "high", "residual_surface", "residual_semantic")


def _pair_entry(entry: Mapping[str, Any], kinds: Sequence[str]) -> dict[str, Any]:
    out = {k: v for k, v in entry.items() if not isinstance(v, dict)}
    for kind in kinds:
        if kind in entry:
            out[kind] = {"all": dict(entry[kind]["all"]), "delong": dict(entry[kind]["delong"])}
    return out


def decision_inputs(summary: Mapping[str, Any], kinds: Sequence[str]) -> dict[str, Any]:
    """The decision inputs of a cross-set summary (module docstring): per model its primary cell
    with DECISION_ROW_FIELDS of every kind, and the whole-set entry and DeLong test of every
    model_pairs and model_contrasts entry. Values are copied, never recomputed or rounded.
    Returns a dict with the summary's nesting that rule_a, rule_b, bonus_gap and transfer_report
    accept."""
    models = {}
    for m, entry in summary["models"].items():
        pk = entry["primary_cell"]
        cell = entry["cells"][pk]
        rows = {
            kind: {f: cell[kind][f] for f in DECISION_ROW_FIELDS if f in cell[kind]}
            for kind in kinds
        }
        models[m] = {"primary_cell": pk, "cells": {pk: rows}}
    return {
        "models": models,
        "model_pairs": {
            name: _pair_entry(p, kinds) for name, p in summary.get("model_pairs", {}).items()
        },
        "model_contrasts": {
            name: _pair_entry(c, kinds) for name, c in summary.get("model_contrasts", {}).items()
        },
    }


def lpo_decision_inputs(summary: Mapping[str, Any], kinds: Sequence[str]) -> dict[str, Any]:
    """The decision inputs of a leave-pair-out summary: per model the signal and, per kind, the
    mean test-part AUROC interval and both residual intervals (LPO_DECISION_FIELDS); model_pairs
    as written. Returns {models: {model: {primary_cell, signal, kind: {...}}}, model_pairs}."""
    models = {}
    for m, row in summary["models"].items():
        models[m] = {
            "primary_cell": row["primary_cell"],
            "signal": dict(row["signal"]),
            **{kind: {f: row[kind][f] for f in LPO_DECISION_FIELDS} for kind in kinds},
        }
    return {"models": models, "model_pairs": dict(summary.get("model_pairs", {}))}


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
