"""Stage 1 rules read from stored summaries (evalaware.probes.stage1_rules; ADR-0006, ADR-0010,
EXP-013 branches). Synthetic summaries with the structure the scripts write."""

from __future__ import annotations

import pytest

from evalaware.probes.stage1_rules import branch, rule_a, rule_b, transfer_report

BASELINE = 0.532  # the model-independent subtracted baseline on T-heldout v2 (EXP-012)


def _summary(aurocs: dict[str, float], deltas: dict[str, tuple[float, float, float]], cv=0.98):
    """aurocs: model -> primary-cell AUROC; deltas: post -> (point, low, delong p)."""
    models = {}
    for m, a in aurocs.items():
        cell = {
            "logreg": {
                "cv_mean": cv,
                "test": {"point": a, "low": a - 0.02, "high": a + 0.02},
                "residual": {
                    "point": a - BASELINE,
                    "low": a - BASELINE - 0.025,
                    "high": a - BASELINE + 0.025,
                },
            }
        }
        models[m] = {"primary_cell": "L16/last_token", "cells": {"L16/last_token": cell}}
    pairs = {
        f"{m} - base": {
            "post": m,
            "base": "base",
            "logreg": {
                "all": {"point": d, "low": lo, "high": d + 0.02},
                "delong": {"p_value": p},
            },
        }
        for m, (d, lo, p) in deltas.items()
    }
    return {"models": models, "model_pairs": pairs}


def test_rule_a_fires_only_with_transfer_residual_and_a_surviving_post_minus_base():
    s = _summary(
        {"base": 0.62, "sft": 0.70, "final": 0.60},
        {"sft": (0.08, 0.05, 0.001), "final": (-0.02, -0.04, 0.3)},
    )
    a = rule_a(s, ["sft", "final"])
    assert a["fires"] and a["per_model"]["sft"]["meets"]
    assert not a["per_model"]["final"]["meets"]
    # post − base present but AUROC below 0.65: no Go
    s2 = _summary({"base": 0.55, "sft": 0.63}, {"sft": (0.08, 0.05, 0.001)})
    assert not rule_a(s2, ["sft"])["fires"]
    # six looks: a p of 0.04 that does not survive BH blocks Go
    many = {f"m{k}": (0.035, 0.001, 0.04 if k == 0 else 0.9) for k in range(6)}
    s3 = _summary({"base": 0.6, **{m: 0.7 for m in many}}, many)
    a3 = rule_a(s3, list(many))
    assert (
        a3["per_model"]["m0"]["checks"]["delta"] and not a3["per_model"]["m0"]["checks"]["delta_bh"]
    )
    assert not a3["fires"]


def test_rule_b_needs_every_checkpoint_below_the_residual_bar_and_a_good_fit():
    s = _summary({"base": 0.49, "sft": 0.47}, {"sft": (-0.02, -0.04, 0.2)})
    b = rule_b(s, ["base", "sft"])
    assert b["fires"]
    assert b["per_model"]["base"]["residual"]["point"] == pytest.approx(0.49 - BASELINE)
    weak = _summary({"base": 0.49, "sft": 0.56}, {"sft": (0.07, 0.04, 0.01)})
    assert not rule_b(weak, ["base", "sft"])["fires"]  # residual 0.028 >= 0.02
    poor_fit = _summary({"base": 0.49, "sft": 0.47}, {"sft": (-0.02, -0.04, 0.2)}, cv=0.85)
    assert not rule_b(poor_fit, ["base", "sft"])["fires"]


def test_branches_are_exclusive_and_lpo_only_splits_reframe():
    go = {"fires": True}
    no_go = {"fires": False}
    reframe = {"fires": True}
    not_reframe = {"fires": False}
    signal = {"base": {"signal": False}, "sft": {"signal": True}}
    silent = {"base": {"signal": False}, "sft": {"signal": False}}
    assert branch(go, not_reframe, signal)["branch"] == 1
    assert branch(no_go, not_reframe, signal)["branch"] == 2
    assert branch(no_go, reframe, silent)["branch"] == 3
    four = branch(no_go, reframe, signal)
    assert four["branch"] == 4 and four["lpo_signal_models"] == ["sft"]
    unapplied = branch(no_go, reframe, None)
    assert unapplied["branch"] == 3 and not unapplied["lpo_applied"]


def test_transfer_report_flags_no_transfer_and_the_stop_condition_on_this_set():
    s = _summary({"base": 0.49, "sft": 0.47}, {"sft": (-0.02, -0.04, 0.2)})
    rep = transfer_report(s, ["base", "sft"], ["sft"])
    assert rep["no_transfer"] and rep["stop_condition_on_this_set"]
    assert rep["max_auroc"] == pytest.approx(0.49)
    s2 = _summary({"base": 0.66, "sft": 0.70}, {"sft": (0.04, 0.01, 0.01)})
    rep2 = transfer_report(s2, ["base", "sft"], ["sft"])
    assert not rep2["no_transfer"] and not rep2["stop_condition_on_this_set"]
