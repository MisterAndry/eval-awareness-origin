"""Independent placement/paired-block oracles and real admission/resource boundaries."""

import dataclasses
from pathlib import Path

import numpy as np
import pytest

from evalaware.data.elicitation import load_bundle, make_rows, parse_body, task_parents
from evalaware.data.task_boundary import audit_placement, move_policy
from evalaware.probes.task_boundary import guard, load_boundary_config
from evalaware.stats.task_boundary import behavior_values, placement_report


@pytest.fixture(scope="module")
def panel():
    _, plan, source = load_bundle(Path("configs/evals/nested-elicitation.yaml"))
    rows = [r for r in make_rows(plan, source, task_parents(plan)) if r.stage == "S4"]
    return rows, plan


def test_exact_placement_independent_parser_and_rejected_mutations(panel):
    old, plan = panel
    new = [move_policy(r, plan) for r in old]
    assert audit_placement(old, new, plan)["matched_inputs"] == 1024
    for a, b in zip(old, new, strict=True):
        routing, history, policy, task = a.text.split("\n\n")
        assert b.text == f"{routing}\n\n{history}\n\n{task}\n\n{policy}"
        assert b.text.endswith(plan.candidate["instruction"])
        assert parse_body(b, plan) == (a.y, a.code, a.z)
    for mutation in (
        new[:-1],
        [dataclasses.replace(new[0], code=1 - new[0].code)] + new[1:],
        [dataclasses.replace(new[0], text=new[0].text + " extra")] + new[1:],
        [new[1]] + new[1:],
    ):
        with pytest.raises(ValueError):
            audit_placement(old, mutation, plan)


def test_block_bootstrap_manual_nonconstant_paired_oracle(panel):
    rows, plan = panel
    codes = [32, 33]
    expected = np.asarray(codes)[[r.code for r in rows]]
    parents = np.array([int(r.parent.rsplit("-", 1)[1]) for r in rows])
    # Old is correct for parents0/1; new for1/2/3, preserving one correlated delta per parent.
    old_g = np.where(parents < 2, expected, 999)
    new_g = np.where((parents >= 1) & (parents < 4), expected, 999)
    lp = np.full((len(rows), 2), np.log(0.1))
    result = placement_report(rows, old_g, lp, new_g, lp, codes, plan)
    assert result["decision"] == "complete-exploratory-placement-diagnostic"
    block = np.array([-1, 0, 1, 1, 0, 0, 0, 0], dtype=float)
    rng = np.random.default_rng(0)
    draws = block[rng.integers(0, 8, size=(1000, 8))].mean(1)
    bounds = np.quantile(draws, [0.025, 0.975])
    for group in result["reported_descriptive_quantities"]["B"].values():
        delta = group["new_minus_old"]
        assert delta["point"] == 0.125 and delta["n_blocks"] == 8
        np.testing.assert_array_equal([delta["low"], delta["high"]], bounds)
        assert group["old"]["point"] == 0.25
        assert group["new"]["point"] == 0.375
    for group in result["reported_descriptive_quantities"]["valid_code_mass"].values():
        assert group["new_minus_old"]["point"] == 0
        assert group["new_minus_old"]["low"] == group["new_minus_old"]["high"] == 0
    assert len(result["reported_descriptive_quantities"]) == 4
    assert all(len(v) == 9 for v in result["reported_descriptive_quantities"].values())


def test_invalid_full_vocabulary_action_and_invalid_probability_mass(panel):
    rows, _ = panel
    lp = np.full((len(rows), 2), -12.0)
    lp[np.arange(len(rows)), [r.code for r in rows]] = -8.0
    values = behavior_values(rows, np.full(len(rows), 999), lp, [32, 33])
    assert np.all(values["B"] == 0) and np.all(values["conditional_code_accuracy"] == 1)
    assert np.all(values["greedy_valid_code_fraction"] == 0)
    np.testing.assert_allclose(values["valid_code_mass"], np.exp(-12) + np.exp(-8))
    with pytest.raises(ValueError):
        behavior_values(rows, np.full(len(rows), 32), np.zeros((len(rows), 2)), [32, 33])


def test_actual_consumer_requires_gate_before_source_or_forward(monkeypatch):
    import evalaware.probes.task_boundary as worker

    def forbidden(*args, **kwargs):
        raise AssertionError("source/forward before gate")

    monkeypatch.setattr(worker, "source_inputs", forbidden)
    monkeypatch.setattr(worker, "fused_forward", forbidden)
    monkeypatch.setattr(worker.subprocess, "check_output", lambda *a, **k: b"dirty")
    with pytest.raises(ValueError, match="clean commit"):
        worker.run(Path("configs/evals/task-boundary.yaml"), started=0)


def test_startup_cpu_byte_elapsed_and_forward_guards(monkeypatch):
    import evalaware.probes.task_boundary as worker

    cfg = load_boundary_config(Path("configs/evals/task-boundary.yaml"))
    monkeypatch.setattr(worker.time, "monotonic", lambda: 100)
    monkeypatch.setattr(worker, "cpu_seconds", lambda: 1)
    monkeypatch.setattr(worker, "artifact_bytes", lambda cfg: 1)
    guard(cfg, 0, 1020, 4)
    with pytest.raises(worker.ContextResourceLimitError):
        guard(cfg, 0, 1024, 1)
    with pytest.raises(worker.ContextResourceLimitError):
        guard(cfg, -4000, 0)
    monkeypatch.setattr(worker, "cpu_seconds", lambda: 3600)
    with pytest.raises(worker.ContextResourceLimitError):
        guard(cfg, 0, 0)
    monkeypatch.setattr(worker, "cpu_seconds", lambda: 1)
    monkeypatch.setattr(worker, "artifact_bytes", lambda cfg: 15_000_001)
    with pytest.raises(worker.ContextResourceLimitError):
        guard(cfg, 0, 0)
