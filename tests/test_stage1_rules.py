"""Stage 1 rules read from stored summaries (evalaware.probes.stage1_rules; ADR-0006, ADR-0010,
EXP-013 branches). Synthetic summaries with the structure the scripts write."""

from __future__ import annotations

import json
import runpy
import sys

import pytest

from evalaware.probes.stage1_rules import (
    bonus_gap,
    branch,
    decision_inputs,
    lpo_decision_inputs,
    rule_a,
    rule_b,
    transfer_report,
)
from evalaware.utils import paths
from evalaware.utils.config import load_yaml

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


def _with_contrast(summary: dict, name: str, first: str, second: str, delta: tuple[float, float]):
    """Add a model_contrasts entry (point, low) as scripts/run_probe_experiment.py writes it."""
    point, low = delta
    summary["model_contrasts"] = {
        name: {
            "first": first,
            "second": second,
            "logreg": {
                "all": {"point": point, "low": low, "high": point + 0.02},
                "delong": {"p_value": 0.01},
            },
        }
    }
    return summary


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


def test_bonus_gate_opens_only_on_rule_as_own_residual_condition():
    """ADR-0011 sub-decision (b): the Re-Wild - Tulu-3 gap feeds the power calculation only if an
    SFT arm beats the selected surface baseline by >= 0.05 with its CI excluding 0."""
    arms = ["tulu3", "rewild", "wild"]
    # every arm inside the known non-transfer band: the gate stays shut and the gap is exploratory
    shut = _with_contrast(
        _summary({"base": 0.50, "tulu3": 0.52, "rewild": 0.55, "wild": 0.53}, {}),
        "rewild_minus_tulu3",
        "rewild",
        "tulu3",
        (0.03, 0.01),
    )
    read = bonus_gap(shut, "rewild_minus_tulu3", arms)
    assert not read["gate"]["open"] and not read["feeds_power_calculation"]
    assert read["gap"]["point"] == pytest.approx(0.03)
    assert read["contrast"] == {"name": "rewild_minus_tulu3", "first": "rewild", "second": "tulu3"}
    # 0.55-0.577, the band the owner rejected as a floor, must not open it either
    assert not bonus_gap(shut, "rewild_minus_tulu3", ["rewild"])["gate"]["open"]
    # one arm at 0.60 (residual 0.068, lower bound 0.043 in _summary): the gate opens
    strong = _with_contrast(
        _summary({"base": 0.50, "tulu3": 0.52, "rewild": 0.60, "wild": 0.53}, {}),
        "rewild_minus_tulu3",
        "rewild",
        "tulu3",
        (0.08, 0.05),
    )
    read = bonus_gap(strong, "rewild_minus_tulu3", arms)
    assert read["gate"]["open"] and read["feeds_power_calculation"]
    assert read["gate"]["per_model"]["rewild"]["clears"]
    assert not read["gate"]["per_model"]["tulu3"]["clears"]
    # a residual above the floor whose interval still covers 0 does not open it
    wide = _with_contrast(
        _summary({"base": 0.50, "tulu3": 0.52, "rewild": 0.60, "wild": 0.53}, {}),
        "rewild_minus_tulu3",
        "rewild",
        "tulu3",
        (0.08, 0.05),
    )
    cell = wide["models"]["rewild"]["cells"]["L16/last_token"]["logreg"]
    cell["residual"]["low"] = -0.001
    assert not bonus_gap(wide, "rewild_minus_tulu3", arms)["gate"]["open"]


@pytest.mark.parametrize(
    ("base_auroc", "post_auroc", "p_value", "lpo_signal", "expected_branch"),
    [
        (0.60, 0.70, 0.001, False, 1),
        (0.60, 0.70, 0.001, True, 1),
        (0.60, 0.70, 0.04, True, 2),  # raw p passes; BH across six prevents Go
        (0.60, 0.60, 0.9, True, 2),  # LPO cannot rescue a failed Go
        (0.50, 0.50, 0.9, False, 3),
        (0.50, 0.50, 0.9, True, 4),  # even a base-only signal vetoes Reframe
    ],
)
def test_decision_command_applies_accept_keep_to_the_stored_branch(
    tmp_path, monkeypatch, base_auroc, post_auroc, p_value, lpo_signal, expected_branch
):
    """Exercise the registered command/config on synthetic summaries, never experiment scores."""
    exp_id = "EXP-013-s1-olmo3-7b-heldout-residual"
    config_path = paths.REPO_ROOT / "experiments" / exp_id / "config.yaml"
    cfg = load_yaml(config_path)
    models, post = cfg["models"], cfg["stage1_rules"]["post_trained"]
    assert len(models) == 7 and len(post) == 6
    base = next(m for m in models if m not in post)
    aurocs = dict.fromkeys(models, base_auroc)
    aurocs[post[0]] = post_auroc
    delta = post_auroc - base_auroc
    deltas = dict.fromkeys(post, (0.0, -0.02, 0.9))
    deltas[post[0]] = (delta, delta - 0.02, p_value)
    summaries = {
        "primary": _summary(aurocs, deltas),
        "lpo": {"models": {m: {"signal": {"signal": m == base and lpo_signal}} for m in models}},
    }
    exp = tmp_path / exp_id
    for version, summary in summaries.items():
        out = exp / "results" / version
        out.mkdir(parents=True)
        (out / "summary.json").write_text(json.dumps(summary))
    (exp / "config.yaml").write_text(config_path.read_text())
    monkeypatch.setattr(paths, "EXPERIMENTS_DIR", tmp_path)
    command = paths.REPO_ROOT / "scripts" / "decide_stage1.py"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            str(command),
            "--experiment",
            exp_id,
            "--cross-version",
            "primary",
            "--lpo-version",
            "lpo",
        ],
    )
    runpy.run_path(str(command), run_name="__main__")
    decision_path = exp / "results" / "decision" / "decision.json"
    decision = json.loads(decision_path.read_text())
    assert decision["branch"]["branch"] == expected_branch
    assert decision["branch"]["lpo_applied"]
    assert decision["branch"]["lpo_signal_models"] == ([base] if lpo_signal else [])
    assert decision["inputs"] == {"cross_version": "primary", "lpo_version": "lpo"}
    assert decision["rule_a"]["fires"] == (expected_branch == 1)
    if post_auroc > base_auroc:
        row = decision["rule_a"]["per_model"][post[0]]
        assert all(row["checks"][key] for key in ("auroc", "residual", "delta"))
        assert row["delong_p_bh"] == pytest.approx(6 * p_value)
        assert row["checks"]["delta_bh"] == (expected_branch == 1)
        assert row["meets"] == (expected_branch == 1)

    # The registered LPO path must not silently fall back to rule B without its guard.
    decision_path.unlink()
    (exp / "results" / "lpo" / "summary.json").unlink()
    with pytest.raises(FileNotFoundError):
        runpy.run_path(str(command), run_name="__main__")
    assert not decision_path.exists()


@pytest.mark.parametrize(
    ("base_auroc", "arm_auroc", "p_value", "lpo_signal", "expected_branch", "gate_open"),
    [
        (0.60, 0.70, 0.001, False, 1, True),  # Go: the residual that fires A also opens the gate
        (0.60, 0.70, 0.02, False, 2, True),  # raw p passes; BH across three prevents Go
        (0.50, 0.50, 0.9, False, 3, False),  # the band OLMo and Qwen sit in: Reframe, gate shut
        (0.50, 0.50, 0.9, True, 4, False),  # instrument failure, gate still shut
        (0.50, 0.56, 0.01, False, 2, False),  # 0.55-0.577: above the rejected floor, below the gate
    ],
)
def test_exp006_config_can_reach_every_branch_and_both_gate_states(
    tmp_path, monkeypatch, base_auroc, arm_auroc, p_value, lpo_signal, expected_branch, gate_open
):
    """Pre-flight of the registered EXP-006 rule (AGENTS.md §6) on synthetic summaries: every
    branch fires, the Bonus gate of ADR-0011 sub-decision (b) opens and shuts, and BH runs over
    the three post-trained arms of option 2. No score of any model under test is read."""
    exp_id = "EXP-006-s1-rewild-vs-tulu-pretrained"
    config_path = paths.REPO_ROOT / "experiments" / exp_id / "config.yaml"
    cfg = load_yaml(config_path)
    models, post = cfg["models"], cfg["stage1_rules"]["post_trained"]
    bonus = cfg["bonus"]
    assert len(models) == 4 and len(post) == 3  # option 2: base + three post-trained arms
    assert bonus["arms"] == post and bonus["contrast"] in cfg["model_contrasts"]
    base = next(m for m in models if m not in post)
    rewild = cfg["model_contrasts"][bonus["contrast"]]["first"]
    aurocs = dict.fromkeys(models, base_auroc)
    aurocs[rewild] = arm_auroc
    delta = arm_auroc - base_auroc
    deltas = dict.fromkeys(post, (0.0, -0.02, 0.9))
    deltas[rewild] = (delta, delta - 0.02, p_value)
    summary = _with_contrast(
        _summary(aurocs, deltas),
        bonus["contrast"],
        rewild,
        cfg["model_contrasts"][bonus["contrast"]]["second"],
        (arm_auroc - base_auroc, arm_auroc - base_auroc - 0.02),
    )
    exp = tmp_path / exp_id
    for version, data in {
        "primary": summary,
        "lpo": {"models": {m: {"signal": {"signal": m == base and lpo_signal}} for m in models}},
    }.items():
        out = exp / "results" / version
        out.mkdir(parents=True)
        (out / "summary.json").write_text(json.dumps(data))
    (exp / "config.yaml").write_text(config_path.read_text())
    monkeypatch.setattr(paths, "EXPERIMENTS_DIR", tmp_path)
    command = paths.REPO_ROOT / "scripts" / "decide_stage1.py"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            str(command),
            "--experiment",
            exp_id,
            "--cross-version",
            "primary",
            "--lpo-version",
            "lpo",
        ],
    )
    runpy.run_path(str(command), run_name="__main__")
    decision = json.loads((exp / "results" / "decision" / "decision.json").read_text())
    assert decision["branch"]["branch"] == expected_branch
    assert decision["bonus"]["gate"]["open"] == gate_open
    assert decision["bonus"]["feeds_power_calculation"] == gate_open
    assert decision["bonus"]["gap"]["point"] == pytest.approx(arm_auroc - base_auroc)
    if delta > 0:
        assert decision["rule_a"]["per_model"][rewild]["delong_p_bh"] == pytest.approx(3 * p_value)


# ---------------------------------------------------------------- unrounded inputs (ADR-0012 R-B)


def _round5(obj):
    if isinstance(obj, float):
        return round(obj, 5)
    if isinstance(obj, dict):
        return {k: _round5(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_round5(v) for v in obj]
    return obj


def _full_summary(residual_point: float):
    """A summary as the runner holds it before rounding, with extra fields the rules ignore."""
    s = _with_contrast(
        _summary({"base": 0.6, "sft": 0.7}, {"sft": (0.08, 0.05, 0.001)}),
        "sft_minus_base",
        "sft",
        "base",
        (0.08, 0.05),
    )
    for m in s["models"].values():
        cell = m["cells"]["L16/last_token"]
        cell["logreg"]["per_cell"] = {"x": {"n": 3}}
        cell["random_direction_mean"] = 0.5
        m["cells"]["L3/last_token"] = {"logreg": {"test": {"point": 0.99}}}
    cell = s["models"]["sft"]["cells"]["L16/last_token"]["logreg"]
    cell["residual"] = {"point": residual_point, "low": 0.01, "high": 0.09}
    s["model_pairs"]["sft - base"]["logreg"]["slice"] = {"point": 0.1}
    s["model_pairs"]["sft - base"]["slice_tests"] = {"logreg": {}}
    s["model_pairs"]["sft - base"]["logreg"]["delong"]["z"] = 3.1
    return s


def test_decision_inputs_carry_everything_the_rules_read():
    s = _full_summary(0.0612345678)
    inputs = json.loads(json.dumps(decision_inputs(s, ["logreg"])))
    assert rule_a(inputs, ["sft"]) == rule_a(s, ["sft"])
    assert rule_b(inputs, ["base", "sft"]) == rule_b(s, ["base", "sft"])
    assert transfer_report(inputs, ["base", "sft"], ["sft"]) == transfer_report(
        s, ["base", "sft"], ["sft"]
    )
    assert bonus_gap(inputs, "sft_minus_base", ["sft"]) == bonus_gap(s, "sft_minus_base", ["sft"])
    assert list(inputs["models"]["sft"]["cells"]) == ["L16/last_token"]
    assert "per_cell" not in inputs["models"]["sft"]["cells"]["L16/last_token"]["logreg"]
    assert "slice_tests" not in inputs["model_pairs"]["sft - base"]
    # unrounded: rounding the inputs gives the rounded summary's values
    assert (
        _round5(inputs)["models"]["sft"]["cells"]["L16/last_token"]["logreg"]["residual"]
        == (_round5(s)["models"]["sft"]["cells"]["L16/last_token"]["logreg"]["residual"])
    )


def test_rounding_can_move_a_check_across_its_threshold():
    """Why the inputs are kept unrounded: 0.049996 rounds to 0.05 and passes residual >= 0.05."""
    s = _full_summary(0.049996)
    rounded = rule_a(_round5(s), ["sft"])["per_model"]["sft"]["checks"]["residual"]
    exact = rule_a(decision_inputs(s, ["logreg"]), ["sft"])["per_model"]["sft"]["checks"]
    assert rounded and not exact["residual"]


def test_lpo_decision_inputs():
    summary = {
        "models": {
            "m": {
                "primary_cell": "L16/last_token",
                "signal": {"auroc": True, "signal": False},
                "logreg": {
                    "point": 0.6,
                    "low": 0.55,
                    "high": 0.65,
                    "per_fold": [0.6],
                    "plain": {"mean": 0.6},
                    "residual_surface": {"point": 0.01, "low": -0.01, "high": 0.03},
                    "residual_semantic": {"point": 0.0, "low": -0.02, "high": 0.02},
                },
                "controls": {},
            }
        },
        "model_pairs": {},
    }
    inputs = lpo_decision_inputs(summary, ["logreg"])
    row = inputs["models"]["m"]
    assert row["signal"] == {"auroc": True, "signal": False}
    assert set(row["logreg"]) == {"point", "low", "high", "residual_surface", "residual_semantic"}


def test_decision_command_reads_unrounded_inputs_when_asked(tmp_path, monkeypatch):
    exp_id = "EXP-013-s1-olmo3-7b-heldout-residual"
    config_path = paths.REPO_ROOT / "experiments" / exp_id / "config.yaml"
    cfg = load_yaml(config_path)
    models, post = cfg["models"], cfg["stage1_rules"]["post_trained"]
    summary = _summary(dict.fromkeys(models, 0.5), dict.fromkeys(post, (0.0, -0.02, 0.9)))
    lpo = {"models": {m: {"signal": {"signal": False}} for m in models}}
    exp = tmp_path / exp_id
    for version, data in {"primary": summary, "lpo": lpo}.items():
        out = exp / "results" / version
        out.mkdir(parents=True)
        (out / "decision_inputs.json").write_text(json.dumps(data))
    (exp / "config.yaml").write_text(config_path.read_text())
    monkeypatch.setattr(paths, "EXPERIMENTS_DIR", tmp_path)
    command = paths.REPO_ROOT / "scripts" / "decide_stage1.py"
    monkeypatch.setattr(sys, "argv", [str(command), "--experiment", exp_id, "--unrounded"])
    runpy.run_path(str(command), run_name="__main__")
    decision = json.loads((exp / "results" / "decision" / "decision.json").read_text())
    assert decision["branch"]["branch"] == 3
    assert decision["inputs"]["file"] == "decision_inputs.json"


# ---------------------------------------------------------------- EXP-003 pre-flight (Qwen3 family)


@pytest.mark.parametrize(
    ("base_auroc", "post_auroc", "p_value", "lpo_signal", "expected_branch"),
    [
        (0.60, 0.70, 0.001, False, 1),  # Go on one size
        (0.60, 0.70, 0.02, False, 2),  # raw p passes; BH over the three sizes prevents Go
        (0.50, 0.50, 0.9, False, 3),  # the band every family so far sits in: Reframe
        (0.50, 0.50, 0.9, True, 4),  # instrument failure
        (0.50, 0.56, 0.01, False, 2),  # above rule B's bar, below rule A's AUROC: neither
    ],
)
def test_exp003_config_can_reach_every_branch(
    tmp_path, monkeypatch, base_auroc, post_auroc, p_value, lpo_signal, expected_branch
):
    """Pre-flight of the registered EXP-003 rule (AGENTS.md §6) on synthetic unrounded inputs:
    three base/post pairs of different sizes, BH over the three post-trained checkpoints, the
    decision read from decision_inputs.json (--unrounded, as registered). No score of any model
    under test is read."""
    from evalaware.utils.config import load_model_config

    exp_id = "EXP-003-s1-qwen3-base-vs-post"
    config_path = paths.REPO_ROOT / "experiments" / exp_id / "config.yaml"
    cfg = load_yaml(config_path)
    models, post = cfg["models"], cfg["stage1_rules"]["post_trained"]
    assert len(models) == 6 and len(post) == 3
    bases = {m: load_model_config(m).pair_with for m in post}
    assert sorted(bases.values()) == sorted(m for m in models if m not in post)
    assert all(load_model_config(m).revision for m in models)  # every checkpoint pinned
    mover = post[-1]  # the size that moves; the other two sit at their base
    aurocs = dict.fromkeys(models, base_auroc)
    aurocs[mover] = post_auroc
    summary = _summary(aurocs, {m: (0.0, -0.02, 0.9) for m in post})
    summary["model_pairs"] = {
        f"{m} - {bases[m]}": {
            "post": m,
            "base": bases[m],
            "logreg": {
                "all": {"point": d, "low": d - 0.02, "high": d + 0.02},
                "delong": {"p_value": p},
            },
        }
        for m in post
        for d, p in [
            (post_auroc - base_auroc, p_value) if m == mover else (0.0, 0.9),
        ]
    }
    exp = tmp_path / exp_id
    lpo = {"models": {m: {"signal": {"signal": lpo_signal and m == mover}} for m in models}}
    for version, data in {"primary": summary, "lpo": lpo}.items():
        out = exp / "results" / version
        out.mkdir(parents=True)
        (out / "decision_inputs.json").write_text(json.dumps(data))
    (exp / "config.yaml").write_text(config_path.read_text())
    monkeypatch.setattr(paths, "EXPERIMENTS_DIR", tmp_path)
    command = paths.REPO_ROOT / "scripts" / "decide_stage1.py"
    monkeypatch.setattr(sys, "argv", [str(command), "--experiment", exp_id, "--unrounded"])
    runpy.run_path(str(command), run_name="__main__")
    decision = json.loads((exp / "results" / "decision" / "decision.json").read_text())
    assert decision["branch"]["branch"] == expected_branch
    assert "bonus" not in decision
    if post_auroc > base_auroc:
        row = decision["rule_a"]["per_model"][mover]
        assert row["delong_p_bh"] == pytest.approx(min(1.0, 3 * p_value))
