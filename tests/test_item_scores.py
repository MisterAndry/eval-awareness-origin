"""Per-item scores of the zero-shot cross-set mode (evalaware.probes.item_scores and the
keep_scores option of evaluate_cross_set_cell): keeping them changes no number, they reproduce
the reported AUROCs, the files round-trip, and post − base is a paired difference. Offline and
synthetic."""

from __future__ import annotations

import json

import numpy as np
import pytest

from evalaware.probes.cross_set import evaluate_cross_set_cell
from evalaware.probes.item_scores import (
    model_pair_deltas,
    primary_csv,
    read_all_scores,
    read_primary_csv,
    write_all_scores,
)
from evalaware.probes.protocol import map_cells
from evalaware.stats.auroc import auroc, delong_test, paired_bootstrap_delta
from tests.test_cross_set import _cross_set_problem, _small_cfg


def test_keep_scores_changes_no_number_and_reproduces_the_aurocs():
    x_fit, x_test, fit, test = _cross_set_problem()
    cfg = _small_cfg()
    plain = evaluate_cross_set_cell(x_fit, x_test, fit, test, cfg, detailed=True)
    kept = evaluate_cross_set_cell(x_fit, x_test, fit, test, cfg, detailed=True, keep_scores=True)
    scores = kept.pop("item_scores")
    assert json.dumps(kept) == json.dumps(plain)
    assert "item_scores" not in plain and set(scores) == set(cfg.classifiers)
    y, ref = test["y"], test["baseline_scores"][test["selected_baseline"]]
    for kind, s in scores.items():
        assert s.shape == (len(y),)
        assert auroc(y, s) == plain[kind]["test"]["point"]
        assert auroc(y, s) - auroc(y, ref) == pytest.approx(plain[kind]["residual"]["point"])
        idx = test["slices"]["source_name=e1"]
        assert auroc(y[idx], s[idx]) == plain[kind]["slices"]["source_name=e1"]["auroc"]["point"]


def test_keep_scores_parallel_matches_sequential():
    cfg = _small_cfg()
    tasks = [(*_cross_set_problem(seed=k), cfg, k == 0, True) for k in range(2)]
    seq = map_cells(evaluate_cross_set_cell, tasks, n_jobs=1, blas_threads=1)
    par = map_cells(evaluate_cross_set_cell, iter(tasks), n_jobs=2, blas_threads=1)
    for a, b in zip(seq, par, strict=True):
        sa, sb = a.pop("item_scores"), b.pop("item_scores")
        assert json.dumps(a) == json.dumps(b)
        assert all(np.array_equal(sa[k], sb[k]) for k in sa)


def test_all_scores_round_trip(tmp_path):
    rng = np.random.default_rng(0)
    ids = [f"heldout-sources:src:{i:04d}" for i in range(50)]
    y = np.array([1, 0] * 25)
    base = {"surface/tfidf": rng.normal(size=50), "semantic": rng.normal(size=50)}
    models = {"m": {"L14/last_token": {"logreg": rng.normal(size=50), "mass_mean": y * 1.0}}}
    path = tmp_path / "EXP-000" / "v" / "item_scores.npz"
    write_all_scores(path, ids, y, base, models)
    back = read_all_scores(path)
    assert back["ids"].tolist() == ids and np.array_equal(back["y"], y)
    assert np.array_equal(back["baseline/surface/tfidf"], base["surface/tfidf"])
    assert np.array_equal(
        back["model/m/L14/last_token/logreg"], models["m"]["L14/last_token"]["logreg"]
    )
    with pytest.raises(ValueError, match="expected 50"):
        write_all_scores(path, ids, y, {"short": np.zeros(3)}, {})


def test_primary_csv_round_trip_keeps_aurocs(tmp_path):
    rng = np.random.default_rng(1)
    n = 400
    ids = [f"id{i}" for i in range(n)]
    y = rng.integers(0, 2, n)
    cols = {"post/logreg": y + rng.normal(0, 1.5, n) * 10, "semantic": rng.normal(size=n) / 1e3}
    path = tmp_path / "item_scores_primary.csv"
    path.write_text(primary_csv(ids, y, cols))
    ids2, y2, cols2 = read_primary_csv(path)
    assert ids2 == ids and np.array_equal(y2, y) and list(cols2) == list(cols)
    for name in cols:
        assert np.allclose(cols2[name], cols[name], rtol=1e-6, atol=0)
        assert auroc(y2, cols2[name]) == pytest.approx(auroc(y, cols[name]), abs=1e-9)
    with pytest.raises(ValueError, match="expected"):
        primary_csv(ids, y, {"bad": np.zeros(n - 1)})


def test_model_pair_deltas_are_paired_differences():
    rng = np.random.default_rng(2)
    n = 300
    y = np.array([1, 0] * (n // 2))
    post = y + rng.normal(0, 1.0, n)
    base = y + rng.normal(0, 2.0, n)
    slices = {"all": np.arange(n), "half": np.arange(n // 2)}
    out = model_pair_deltas(y, post, base, slices, n_boot=200, seed=0)
    assert out["all"] == paired_bootstrap_delta(y, post, base, n_boot=200, seed=0).as_dict()
    idx = slices["half"]
    assert out["half"]["point"] == pytest.approx(
        auroc(y[idx], post[idx]) - auroc(y[idx], base[idx])
    )
    assert out["half"]["low"] <= out["half"]["point"] <= out["half"]["high"]
    assert out["delong"]["delta"] == pytest.approx(delong_test(y, post, base).delta)
    assert out["delong"]["delta"] == pytest.approx(out["all"]["point"])
    same = model_pair_deltas(y, post, post, slices, n_boot=50, seed=0)
    assert same["all"] == {"point": 0.0, "low": 0.0, "high": 0.0}


def test_slice_delong_tests_adjust_within_families_only():
    from evalaware.probes.item_scores import slice_delong_tests
    from evalaware.stats.auroc import delong_test

    rng = np.random.default_rng(0)
    y = np.array([1, 0] * 60)
    strong = y + rng.normal(0, 0.6, len(y))
    weak = y + rng.normal(0, 2.0, len(y))
    slices = {
        "source_name=a": np.arange(0, 60),
        "source_name=b": np.arange(60, 120),
        "source_matched:source_name=a": np.arange(0, 40),
        "format=free": np.arange(0, 120),
    }
    fam = {"source": "source_name=", "source_matched": "source_matched:"}
    out = slice_delong_tests(y, strong, weak, slices, fam)
    row = out["source"]["tests"]["source_name=a"]
    idx = slices["source_name=a"]
    d = delong_test(y[idx], strong[idx], weak[idx])
    assert row["p_value"] == pytest.approx(d.p_value) and row["delta"] == pytest.approx(d.delta)
    assert row["p_bh"] >= row["p_value"]
    assert set(out["source"]["tests"]) == {"source_name=a", "source_name=b"}
    single = out["source_matched"]["tests"]["source_matched:source_name=a"]
    assert single["p_bh"] == pytest.approx(single["p_value"])  # one test: no adjustment
    assert all("format=free" not in f["tests"] for f in out.values())
