"""Synthetic discriminating tests of the EXP-023 saved-score diagnostic panel."""

from __future__ import annotations

import json
from dataclasses import asdict, replace

import numpy as np
import pandas as pd
import pytest
import yaml

from evalaware.probes import endpoint_diagnostics as ed
from evalaware.probes.specificity import pair_index, pair_wins, w_point
from evalaware.stats.paired_format import bootstrap_plan, load_paired_config


def _cfg(**changes):
    values = dict(
        source_experiment="source",
        readouts=["refit", "fixed"],
        weightings=["macro", "micro"],
        gap_readout="fixed",
        accounting_atol=1e-12,
        max_cpu_seconds=60,
        max_result_bytes=500000,
        output_subdir="results/panel",
    )
    return ed.EndpointDiagnosticConfig(**(values | changes))


def _data():
    rows, ids = [], []
    for label, source, n in [
        (0, "chat-a", 3),
        (0, "chat-b", 1),
        (1, "eval-a", 2),
        (1, "eval-b", 2),
    ]:
        for i in range(n):
            pid = f"{source}-{i}"
            rows.append(
                dict(
                    pair_id=pid,
                    label=label,
                    source_name=source,
                    b_id=pid + "b",
                    f_id=pid + "f",
                    log_len_ratio=0.0,
                )
            )
            ids.extend([pid + "b", pid + "f"])
    pairs = pd.DataFrame(rows)
    cfg = replace(load_paired_config(), n_bootstrap=30)
    plan = bootstrap_plan(pairs, pd.DataFrame(columns=["null_pair_id"]), cfg)
    return pairs, plan, pair_index(pairs, ids)


def test_macro_and_micro_expose_unequal_source_sizes_and_share_draws():
    pairs, plan, _ = _data()
    values = np.array([1, 1, 1, 0, 0, 0, 1, 1], dtype=float)
    macro, md = ed.pair_statistic(pairs, values, plan, "macro")
    micro, ud = ed.pair_statistic(pairs, values, plan, "micro")
    assert macro == w_point(pairs, values) == 0.5
    assert micro == 5 / 8
    assert np.array_equal(md, np.full(len(plan.format_draws), 0.5))
    assert np.array_equal(ud, np.full(len(plan.format_draws), 5 / 8))


def test_micro_bootstrap_uses_the_actual_pair_draw_not_unweighted_source_means():
    pairs, plan, _ = _data()
    values = np.arange(len(pairs), dtype=float)
    point, draws = ed.pair_statistic(pairs, values, plan, "micro")
    assert point == 3.5
    first = plan.format_draws[0]
    weighted_source_mean = sum(len(i) * values[i].mean() for i in first.values()) / len(values)
    assert draws[0] == pytest.approx(weighted_source_mean)
    assert len(np.unique(draws)) > 1


def test_gain_loss_handles_half_ties_and_exactly_accounts_for_every_pair():
    base = np.array([1, 1, 0.5, 0, 0])
    adapted = np.array([0, 0.5, 1, 0.5, 0])
    gain, loss = ed.win_change_values(base, adapted)
    assert np.array_equal(gain, [0, 0, 0.5, 0.5, 0])
    assert np.array_equal(loss, [1, 0.5, 0, 0, 0])
    assert np.array_equal(gain - loss, adapted - base)
    with pytest.raises(ValueError, match="wins must"):
        ed.win_change_values(base, np.full(5, 0.25))


def test_complete_panel_preserves_win_invariance_but_keeps_gap_magnitude():
    pairs, plan, index = _data()
    base = np.tile([2.0, 1.0], len(pairs))
    scores = base.copy()
    scores[:4] = [1.0, 2.0, 1.0, 1.0]  # one loss, one half-tie
    wins = pair_wins(base, index)
    first = ed.checkpoint_panel(pairs, index, plan, dict(refit=scores, fixed=scores), wins, _cfg())
    scaled = ed.checkpoint_panel(
        pairs, index, plan, dict(refit=3 * scores, fixed=3 * scores), wins, _cfg()
    )
    shifted = ed.checkpoint_panel(
        pairs, index, plan, dict(refit=scores + 10, fixed=scores + 10), wins, _cfg()
    )
    assert len(first) == 14 and not any(k.startswith("refit/") and k.endswith("gap") for k in first)
    for key, (p, d) in first.items():
        assert shifted[key][0] == p and np.array_equal(shifted[key][1], d)
        factor = 3 if key.endswith("/gap") else 1
        assert scaled[key][0] == pytest.approx(factor * p)
        assert np.allclose(scaled[key][1], factor * d, rtol=0, atol=1e-14)
    for readout in ("refit", "fixed"):
        for weighting in ("macro", "micro"):
            prefix = f"{readout}/{weighting}"
            assert first[prefix + "/w"][0] - 1 == pytest.approx(
                first[prefix + "/gain"][0] - first[prefix + "/loss"][0]
            )


def test_values_with_bad_ids_shapes_or_nonfinite_entries_fail():
    pairs, plan, _ = _data()
    with pytest.raises(ValueError, match="identities"):
        ed.pair_statistic(pairs.iloc[::-1], np.ones(len(pairs)), plan, "micro")
    with pytest.raises(ValueError, match="non-finite"):
        ed.pair_statistic(pairs, np.full(len(pairs), np.nan), plan, "macro")
    with pytest.raises(ValueError, match="unknown"):
        ed.pair_statistic(pairs, np.ones(len(pairs)), plan, "arbitrary")


def test_arm_contrast_retains_shared_item_covariance_and_independent_seed_terms():
    jitter = np.array([-0.02, 0.02, -0.01, 0.01])
    panel = {
        cid: {"m": (p, jitter + p)}
        for cid, p in [("base", 0.5), ("a0", 0.4), ("a1", 0.44), ("b0", 0.3), ("b1", 0.34)]
    }
    result = ed.summarise_panel(
        panel, {"base": ["base"], "free": ["a0", "a1"], "bench": ["b0", "b1"]}, 0.05
    )
    contrast = result["contrasts"]["m"]["bench-minus-free"]
    assert contrast["point"] == pytest.approx(-0.1)
    assert contrast["se"] == pytest.approx(np.sqrt(0.0004 + 0.0004))
    assert contrast["df"] == pytest.approx(2.0)
    assert result["arm_means"]["m"]["free"]["point"] == pytest.approx(0.42)


@pytest.mark.parametrize(
    "change",
    [
        dict(gap_readout="refit"),
        dict(weightings=["micro"]),
        dict(max_cpu_seconds=float("nan")),
        dict(output_subdir="../outside"),
    ],
)
def test_config_refuses_unfrozen_panel_or_unsafe_resource_settings(change):
    with pytest.raises(ValueError):
        _cfg(**change)


def _runner_setup(tmp_path, monkeypatch):
    experiment = tmp_path / "experiment"
    experiment.mkdir()
    (tmp_path / "cfg.yaml").write_text(yaml.safe_dump(asdict(_cfg())))
    (experiment / "config.yaml").write_text(
        yaml.safe_dump(
            dict(
                experiment="test",
                stage=3,
                kind="exploratory-endpoint-diagnostics",
                diagnostics_config="cfg.yaml",
            )
        )
    )
    monkeypatch.setattr(ed, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(ed, "experiment_dir", lambda _: experiment)
    monkeypatch.setattr(
        ed.subprocess, "check_output", lambda args, **kw: "" if "status" in args else "a" * 40
    )
    return experiment


def test_failed_reproduction_stops_before_any_new_panel_and_preserves_failure(
    tmp_path, monkeypatch
):
    experiment = _runner_setup(tmp_path, monkeypatch)

    def corrupt(_):
        raise ValueError("source summary differs")

    def forbidden(*args, **kwargs):
        pytest.fail("new metric executed after failed reproduction")

    monkeypatch.setattr(ed, "reproduce_score_inputs", corrupt)
    monkeypatch.setattr(ed, "checkpoint_panel", forbidden)
    with pytest.raises(ValueError, match="source summary"):
        ed.run_endpoint_diagnostics("test")
    out = experiment / "results/panel"
    assert json.loads((out / "reproduction.json").read_text())["passed"] is False
    assert (out / "started.json").exists() and not (out / "summary.json").exists()
    with pytest.raises(FileExistsError):
        ed.run_endpoint_diagnostics("test")


def test_dirty_tree_refuses_to_even_read_source_scores(tmp_path, monkeypatch):
    experiment = _runner_setup(tmp_path, monkeypatch)
    monkeypatch.setattr(ed.subprocess, "check_output", lambda *a, **kw: " M changed")
    monkeypatch.setattr(
        ed, "reproduce_score_inputs", lambda _: pytest.fail("source read on dirty tree")
    )
    with pytest.raises(ValueError, match="commit"):
        ed.run_endpoint_diagnostics("test")
    assert not (experiment / "results/panel").exists()
