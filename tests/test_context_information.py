"""Independent K/D oracles, grouped fit integration, frozen scores and terminal guards."""

import dataclasses
import itertools
import json
import time
from pathlib import Path

import numpy as np
import pytest
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits

from evalaware.data.elicitation import load_bundle, make_rows, task_parents
from evalaware.probes import context_information as ci
from evalaware.stats.context_information import information_blocks, information_profile


@pytest.fixture(scope="module")
def bundle():
    cfg = ci.load_information_config(Path("configs/evals/cached-context-information.yaml"))
    _, plan, source = load_bundle(Path(cfg.source_config))
    return cfg, make_rows(plan, source, task_parents(plan))


def test_strict_split_and_permutation(bundle):
    cfg, rows = bundle
    fit, test = ci.split_indices(rows, cfg)
    assert len(fit) == 512 and len(test) == 768
    assert {rows[i].stage for i in fit} == {"S4"}
    assert {rows[i].parent for i in fit}.isdisjoint({rows[i].parent for i in test})
    y = np.array([rows[i].y for i in fit])
    groups = np.array([rows[i].parent for i in fit])
    shuffled = ci.permuted_labels(y, groups, seed=cfg.seed)
    assert not np.array_equal(y, shuffled)
    assert np.array_equal(shuffled, ci.permuted_labels(y, groups, seed=cfg.seed))
    for parent in cfg.fit_parents:
        assert shuffled[groups == parent].sum() == y[groups == parent].sum() == 64
    with pytest.raises(ValueError, match="original-index"):
        dataclasses.replace(cfg, test_parents=cfg.fit_parents)
    with pytest.raises(ValueError, match="recipe"):
        dataclasses.replace(cfg, c_grid=[1])
    with pytest.raises(ValueError, match="complete fixed"):
        ci.split_indices(rows[:-1], cfg)


def test_independent_kd_truth_nuisance_and_nonlinear_oracle(bundle):
    cfg, all_rows = bundle
    for stage in ("S4", "R"):
        rows = [r for r in all_rows if r.stage == stage and r.parent in cfg.test_parents]
        y, z = np.array([r.y for r in rows]), np.array([r.z for r in rows])
        for scores, k, d in (
            (y, 1.0, 1.0),
            (-y, 0.0, 0.0),
            (z, 0.5, 0.0),
            (2 * y + 3 * z, 1.0, 0.0),
        ):
            out = information_blocks(rows, scores, parents=cfg.test_parents, stage=stage)
            for f in (0, 1):
                assert np.array_equal(out[f"K/{f}"], np.full(4, k))
                assert np.array_equal(out[f"D/{f}"], np.full(4, d))
        # Independent, deliberately heterogeneous nonadditive table and direct pair/quad counts.
        scores = np.array(
            [
                np.sin(
                    17 * r.y
                    + 11 * r.z
                    + 7 * r.factors["r"]
                    + 3 * r.factors["c"]
                    + 2 * r.factors["f"]
                    + r.factors["o"]
                    + r.factors.get("h", 0)
                    + int(r.parent[-1])
                )
                for r in rows
            ]
        )
        out = information_blocks(rows, scores, parents=cfg.test_parents, stage=stage)
        for pidx, parent in enumerate(cfg.test_parents):
            for f in (0, 1):
                wins, dominance = [], []
                for o, h, route, code in itertools.product(
                    (0, 1), (0, 1) if stage == "S4" else (0,), (0, 1), (0, 1)
                ):
                    table = {
                        (r.y, r.z): scores[i]
                        for i, r in enumerate(rows)
                        if r.parent == parent
                        and r.factors["f"] == f
                        and r.factors["o"] == o
                        and r.factors.get("h", 0) == h
                        and r.factors["r"] == route
                        and r.factors["c"] == code
                    }
                    for historical in (0, 1):
                        gap = table[1, historical] - table[0, historical]
                        wins.append((gap > 0) + 0.5 * (gap == 0))
                    active = (table[1, 1] + table[1, 0] - table[0, 1] - table[0, 0]) / 2
                    nuisance = (table[1, 1] + table[0, 1] - table[1, 0] - table[0, 0]) / 2
                    dominance.append((active > abs(nuisance)) + 0.5 * (active == abs(nuisance)))
                assert out[f"K/{f}"][pidx] == pytest.approx(np.mean(wins))
                assert out[f"D/{f}"][pidx] == pytest.approx(np.mean(dominance))
        with pytest.raises(ValueError):
            information_blocks(
                rows + [rows[0]], np.r_[scores, scores[0]], parents=cfg.test_parents, stage=stage
            )


def test_profile_paired_parent_bootstrap_not_variants(bundle):
    cfg, rows = bundle
    _, test = ci.split_indices(rows, cfg)
    rows = [rows[i] for i in test]
    true = np.array([r.y * (1 if int(r.parent[-1]) % 2 else -1) for r in rows])
    control = np.array([r.z for r in rows])
    result = information_profile(
        rows,
        {"true": true, "permuted": control},
        parents=cfg.test_parents,
        seed=0,
        draws=1000,
        alpha=0.05,
    )
    key = "true-minus-permuted/S4/K/0"
    values = np.array(result["parent_values"][key])
    draws = np.random.default_rng(0).integers(0, 4, (1000, 4))
    lo, hi = np.quantile(values[draws].mean(1), [0.025, 0.975])
    assert result["metrics"][key]["low"] == lo
    assert result["metrics"][key]["high"] == hi
    assert lo < hi
    assert result["metrics"][key]["n_blocks"] == 4
    assert len(result["metrics"]) == 24


def test_actual_grouped_fitting_tie_rule_and_convergence_stop(bundle, tmp_path, monkeypatch):
    cfg, rows = bundle
    fit, _ = ci.split_indices(rows, cfg)
    y = np.array([rows[i].y for i in fit])
    groups = np.array([rows[i].parent for i in fit])
    x = np.c_[2 * y - 1, np.random.default_rng(0).normal(size=len(y))].astype(np.float32)
    monkeypatch.setattr(ci, "budget", lambda cfg: None)
    directory = tmp_path / "fit"
    directory.mkdir()
    with threadpool_limits(limits=1):
        probes, details = ci.fit_procedures(x, y, groups, cfg, directory)
    assert set(probes) == {"true", "permuted"}
    assert details["true"]["selected_C"] == 0.01  # All true-label folds separate perfectly.
    assert len(list((directory / "fits").glob("*-intent.json"))) == 34
    assert len(list((directory / "fits").glob("*-result.json"))) == 34
    for target in details:
        logs = details[target]["fits"]
        assert len(logs) == 17
        assert all(len(row["parents"]) == 3 for row in logs[:-1])
        assert len(logs[-1]["parents"]) == 4
        assert all(row["n_iter"] < 1000 for row in logs)

    def nonconvergent(*args, **kwargs):
        import warnings

        warnings.warn("synthetic solver failure", ConvergenceWarning, stacklevel=2)

    monkeypatch.setattr(ci, "train_logreg_probe", nonconvergent)
    directory = tmp_path / "stopped"
    directory.mkdir()
    with pytest.raises(ConvergenceWarning):
        ci.fit_procedures(x, y, groups, cfg, directory)
    assert len(list((directory / "fits").glob("*-intent.json"))) == 1
    assert not (directory / "true.npz").exists()


def test_actual_consumer_freezes_both_before_test_scores(bundle, tmp_path, monkeypatch):
    cfg, rows = bundle
    path = Path("configs/evals/cached-context-information.yaml")
    # Entirely synthetic features, no real cache is fitted/scored in this test.
    features = np.array([[r.y, r.z or 0] for r in rows], dtype=np.float16)
    result_dir = tmp_path / "results"
    result_dir.mkdir()
    (result_dir / "preparation.json").write_text("{}")
    frozen = {"id": cfg.id, "config_sha256": ci.digest_file(path)}
    monkeypatch.setattr(ci, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(ci, "experiment_dir", lambda _: tmp_path)
    monkeypatch.setattr(ci, "admit", lambda *args: frozen)
    monkeypatch.setattr(ci, "reproduce_cache", lambda cfg: (rows, features, {}))
    monkeypatch.setattr(ci, "budget", lambda cfg: None)
    monkeypatch.setattr(ci.subprocess, "check_output", lambda *a, **k: "synthetic-head\n")
    events = []

    class CheckedProbe:
        def scores(self, x):
            directory = tmp_path / cfg.artifact_dir / "attempt"
            assert (directory / "fitted.json").exists()
            assert (directory / "true.npz").exists() and (directory / "permuted.npz").exists()
            events.append("test-score")
            return np.asarray(x[:, 0], dtype=np.float32)

    def fits(x, y, groups, cfg, directory):
        assert len(x) == 512 and set(groups) == set(cfg.fit_parents)
        for target in ("true", "permuted"):
            (directory / f"{target}.npz").write_bytes(b"synthetic")
        return {"true": CheckedProbe(), "permuted": CheckedProbe()}, {}

    monkeypatch.setattr(ci, "fit_procedures", fits)
    receipt = ci.run(path, started=time.monotonic())
    assert receipt["decision"] == "complete-exploratory-profile"
    assert events == ["test-score", "test-score"]
    with pytest.raises(FileExistsError):
        ci.run(path, started=time.monotonic())


def test_terminal_receipt_includes_serialization_and_late_cpu(bundle, tmp_path, monkeypatch):
    cfg, _ = bundle
    monkeypatch.setattr(ci, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(ci, "experiment_dir", lambda _: tmp_path)
    monkeypatch.setattr(ci, "cpu_seconds", lambda: 1.0)
    record = {"decision": "complete-exploratory-profile", "payload": "x" * 3000}
    limited = dataclasses.replace(cfg, max_artifact_bytes=1000)
    with pytest.raises(ci.InformationResourceError):
        ci.finish(limited, record, started=time.monotonic())
    terminal = json.loads((tmp_path / "results/finalization.json").read_text())
    assert terminal["decision"] == "stop-resource-failure"
    assert terminal["new_artifact_bytes"] > 1000
    assert (tmp_path / "results/resource-stop.json").exists()
    # A fresh directory: resource crossed only while the terminal receipt is written.
    late = tmp_path / "late"
    late.mkdir()
    monkeypatch.setattr(ci, "experiment_dir", lambda _: late)
    cpu = iter([1.0, 4000.0, 4000.0])
    monkeypatch.setattr(ci, "cpu_seconds", lambda: next(cpu))
    with pytest.raises(ci.InformationResourceError):
        ci.finish(cfg, {"decision": "complete-exploratory-profile"}, started=time.monotonic())
    assert (late / "results/resource-stop.json").exists()


def test_versioned_successor_passes_fixed_cap_without_changing_old_recipe(
    bundle, tmp_path, monkeypatch
):
    old, rows = bundle
    cfg = ci.load_information_config(Path("configs/evals/cached-context-information-v2.yaml"))
    assert cfg.max_iter == 10000 and old.max_iter == 1000
    assert cfg.fit_parents == old.fit_parents and cfg.test_parents == old.test_parents
    assert cfg.source_result_sha256 == old.source_result_sha256
    with pytest.raises(ValueError, match="recipe"):
        dataclasses.replace(old, max_iter=10000)
    with pytest.raises(ValueError, match="output"):
        dataclasses.replace(cfg, artifact_dir=old.artifact_dir)
    fit, _ = ci.split_indices(rows, cfg)
    y = np.array([rows[i].y for i in fit])
    groups = np.array([rows[i].parent for i in fit])
    x = np.c_[y, np.zeros(len(y))]
    seen = []

    def fixed_cap(x, y, *, c, standardize, max_iter):
        assert max_iter == 10000 and standardize
        seen.append((c, len(y)))
        return ci.Probe(np.array([1.0, 0.0]), 0.0, "logreg", {"n_iter": 1000})

    monkeypatch.setattr(ci, "train_logreg_probe", fixed_cap)
    monkeypatch.setattr(ci, "budget", lambda cfg: None)
    ci.fit_procedures(x, y, groups, cfg, tmp_path)
    assert len(seen) == 34
