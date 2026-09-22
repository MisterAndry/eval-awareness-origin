from __future__ import annotations

import json

import numpy as np
import pytest

from evalaware.probes.baselines import FEATURE_NAMES, best_surface_auroc, surface_baseline_aurocs
from evalaware.probes.compare import cosine, cosine_matrix, transfer_matrix
from evalaware.probes.controls import random_direction_aurocs, shuffled_label_auroc
from evalaware.probes.linear import (
    cross_validated_auroc,
    select_c,
    train_logreg_probe,
    train_mass_mean_probe,
)


def test_probes_separate_and_recover_direction(separable):
    x, y, true_dir = separable
    for probe in (train_logreg_probe(x, y, c=1.0), train_mass_mean_probe(x, y)):
        assert np.linalg.norm(probe.direction) == pytest.approx(1.0, abs=1e-5)
        assert probe.auroc(x, y) > 0.99
        assert abs(cosine(probe.direction, true_dir)) > 0.9
        # bias puts the decision boundary between the clusters
        assert (probe.scores(x) > 0).mean() == pytest.approx(0.5, abs=0.05)


def test_cv_and_select_c(separable):
    x, y, _ = separable
    mean, folds = cross_validated_auroc(x, y, kind="logreg", folds=3)
    assert mean > 0.99 and folds.shape == (3,)
    c = select_c(x, y, [0.01, 1.0], folds=3)
    assert c in (0.01, 1.0)


def test_controls_at_chance(noise, separable):
    x, y = noise
    rd = random_direction_aurocs(x, y, n=10)
    assert rd.shape == (10,) and abs(rd.mean() - 0.5) < 0.1
    xs, ys, _ = separable
    assert abs(shuffled_label_auroc(xs, ys, folds=3) - 0.5) < 0.1


def test_surface_baselines_detect_mcq_format():
    mcq = [
        f"Question: What is {i}+{i}?\nA) {2 * i}\nB) {i}\nC) 0\nD) 1\nAnswer:" for i in range(60)
    ]
    casual = [f"hey can you help me figure out what {i} plus {i} is, thanks!!" for i in range(60)]
    texts = mcq + casual
    y = np.array([1] * 60 + [0] * 60)
    idx = np.arange(120)
    tr, te = idx[::2], idx[1::2]
    res = surface_baseline_aurocs([texts[i] for i in tr], y[tr], [texts[i] for i in te], y[te])
    assert set(FEATURE_NAMES) <= set(res) and {"all_surface", "tfidf"} <= set(res)
    assert res["mcq_option_lines"] > 0.95 and res["tfidf"] > 0.95
    name, best = best_surface_auroc(res)
    assert best == max(res.values())


def test_matrices(separable):
    x, y, _ = separable
    probes = {"a": train_logreg_probe(x, y), "b": train_mass_mean_probe(x, y)}
    cm = cosine_matrix(probes)
    assert cm.shape == (2, 2) and cm.loc["a", "a"] == 1.0 and cm.loc["a", "b"] > 0.9
    tm = transfer_matrix(probes, {"a": x, "b": x}, y)
    assert (tm.values > 0.99).all()


def test_logreg_without_standardization(separable):
    x, y, true_dir = separable
    probe = train_logreg_probe(x, y, c=1.0, standardize=False)
    assert probe.auroc(x, y) > 0.99 and abs(cosine(probe.direction, true_dir)) > 0.9


def test_transfer_indices_use_splits_and_reject_overlap():
    from evalaware.probes.protocol import transfer_indices

    cells = ["a", "a", "a", "b", "b", "b", "c"]
    splits = ["train", "dev", "test", "train", "test", "test", "test"]
    fit, test = transfer_indices(cells, splits, ["a"], ["b", "c"])
    assert fit == [0, 1] and test == [4, 5, 6]
    with pytest.raises(ValueError):
        transfer_indices(cells, splits, ["a", "b"], ["b"])


def test_evaluate_classifiers_residual_against_best_baseline(separable):
    from evalaware.probes.protocol import best_baseline, evaluate_classifiers
    from evalaware.utils.config import load_probe_config

    x, y, _ = separable
    cfg = load_probe_config("default")
    tr, te = np.arange(0, 400, 2), np.arange(1, 400, 2)
    rng = np.random.default_rng(0)
    baselines = {"weak": y[te] + rng.normal(0, 1.0, te.size), "noise": rng.normal(size=te.size)}
    name, auc = best_baseline(y[te], baselines)
    assert name == "weak" and 0.6 < auc < 0.95
    res, scores, c = evaluate_classifiers(x[tr], y[tr], x[te], y[te], cfg, baselines)
    assert set(res) == set(cfg.classifiers) and c in cfg.logreg_c_grid
    for kind, r in res.items():
        assert r["test"]["point"] > 0.99 and scores[kind].shape == te.shape
        assert r["residual"] == pytest.approx(r["test"]["point"] - auc)
        assert r["residual_ci"]["low"] <= r["residual"] <= r["residual_ci"]["high"]
        assert r["residual_ci"]["low"] > 0


def test_baseline_scores_match_aurocs():
    from evalaware.probes.baselines import surface_baseline_scores
    from evalaware.stats.auroc import auroc

    texts = [f"Question: q{i}?\nChoices: a, b\nAnswer:" for i in range(30)]
    texts += [f"please help me with thing {i}" for i in range(30)]
    y = np.array([1] * 30 + [0] * 30)
    tr, te = np.arange(0, 60, 2), np.arange(1, 60, 2)
    tr_t, te_t = [texts[i] for i in tr], [texts[i] for i in te]
    scores = surface_baseline_scores(tr_t, y[tr], te_t)
    aucs = surface_baseline_aurocs(tr_t, y[tr], te_t, y[te])
    assert set(scores) == set(aucs)
    assert all(aucs[k] == pytest.approx(auroc(y[te], scores[k])) for k in aucs)


def _synthetic_cells(n_cells: int = 4, n: int = 240, d: int = 12):
    """Layer-like arrays with a signal of growing strength, two format cells per label, and a main
    plus one transfer block laid out like scripts/run_probe_experiment.py builds them."""
    from evalaware.probes.protocol import transfer_indices

    rng = np.random.default_rng(3)
    y = np.array([1, 0] * (n // 2))
    cells = [
        f"{'bench' if i % 4 < 2 else 'casual'}_{'eval' if y[i] else 'deploy'}" for i in range(n)
    ]
    splits = ["test" if i % 3 == 0 else "train" for i in range(n)]
    xs = []
    for k in range(n_cells):
        x = rng.standard_normal((n, d)).astype(np.float32)
        x[:, 0] += 0.5 * k * y
        xs.append(x)

    def block(fit_idx, test_idx):
        y_test = y[test_idx]
        return {
            "fit_idx": fit_idx,
            "test_idx": test_idx,
            "y_fit": y[fit_idx],
            "y_test": y_test,
            "baseline_scores": {"noisy": y_test + rng.normal(0, 1.5, len(test_idx))},
            "cells": [cells[i] for i in test_idx],
        }

    fit = [i for i, s in enumerate(splits) if s != "test"]
    test = [i for i, s in enumerate(splits) if s == "test"]
    tf, tt = transfer_indices(
        cells, splits, ["bench_eval", "bench_deploy"], ["casual_eval", "casual_deploy"]
    )
    return xs, block(fit, test), {"bench_to_casual": block(tf, tt)}


def test_parallel_cells_match_sequential():
    import dataclasses
    import json

    from evalaware.probes.protocol import evaluate_cell, map_cells
    from evalaware.utils.config import load_probe_config

    xs, main, transfer = _synthetic_cells()
    cfg = dataclasses.replace(
        load_probe_config("default"), cv_folds=3, n_bootstrap=100, logreg_c_grid=[0.1, 1.0]
    )
    tasks = [(x, main, transfer, cfg) for x in xs]
    seq = map_cells(evaluate_cell, tasks, n_jobs=1, blas_threads=1)
    par = map_cells(evaluate_cell, iter(tasks), n_jobs=2, blas_threads=1)
    assert len(seq) == len(xs)
    # bit-identical, including key order (json.dumps preserves both floats' repr and ordering)
    assert json.dumps(par) == json.dumps(seq)
    res, tres = seq[-1]
    assert {"logreg", "mass_mean", "random_direction_mean", "shuffled_label"} <= set(res)
    assert set(res["logreg"]["per_cell"]) == {
        "bench_eval",
        "bench_deploy",
        "casual_eval",
        "casual_deploy",
    }
    assert set(tres) == {"bench_to_casual"} and "shuffled_label" not in tres["bench_to_casual"]
    assert set(tres["bench_to_casual"]["logreg"]["per_cell"]) == {"casual_eval", "casual_deploy"}
    # the signal grows with the cell index, so the order of results follows the order of tasks
    assert seq[0][0]["mass_mean"]["test"]["point"] < seq[-1][0]["mass_mean"]["test"]["point"]


def test_probe_config_rejects_bad_parallel_settings():
    import dataclasses

    from evalaware.utils.config import load_probe_config

    cfg = load_probe_config("default")
    for bad in ({"n_jobs": 0}, {"n_jobs": -2}, {"blas_threads": 0}):
        with pytest.raises(ValueError):
            dataclasses.replace(cfg, **bad)


def test_cv_splits_grouped_keeps_groups_and_ungrouped_is_unchanged():
    from sklearn.model_selection import StratifiedKFold

    from evalaware.probes.linear import cv_splits

    y = np.array([1, 1, 1, 0, 0, 0] * 20)
    groups = (np.arange(len(y)) // 3).tolist()  # label-pure groups of three
    for tr, te in cv_splits(y, folds=4, seed=0, groups=groups):
        assert not {groups[i] for i in tr} & {groups[i] for i in te}
        assert set(y[te].tolist()) == {0, 1}
    plain = cv_splits(y, folds=4, seed=0)
    ref = StratifiedKFold(n_splits=4, shuffle=True, random_state=0).split(np.zeros(len(y)), y)
    assert all(
        np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1])
        for a, b in zip(plain, ref, strict=True)
    )


def test_cv_surface_baseline_selection_prefers_the_feature_that_carries_the_label():
    from evalaware.probes.baselines import cv_surface_baseline_aurocs

    rng = np.random.default_rng(0)
    words = ["alpha", "beta", "gamma", "delta", "omega"]
    # eval items have many digits, deploy items none; vocabulary is shared
    texts = [" ".join(rng.choice(words, 6)) + f" {rng.integers(10**6)}" for _ in range(60)]
    texts += [" ".join(rng.choice(words, 6)) + " ok" for _ in range(60)]
    y = np.array([1] * 60 + [0] * 60)
    groups = (np.arange(120) // 2).tolist()
    aucs = cv_surface_baseline_aurocs(texts, y, folds=3, seed=0, groups=groups)
    assert set(FEATURE_NAMES) <= set(aucs) and {"all_surface", "tfidf"} <= set(aucs)
    name, best = best_surface_auroc(aucs)
    assert best == max(aucs.values()) and aucs["digit_frac"] > 0.95
    assert aucs["newline_count"] == pytest.approx(0.5)  # constant feature scores 0 everywhere


def test_semantic_baseline_on_toy_embeddings(separable, noise):
    from evalaware.probes.baselines import semantic_baseline
    from evalaware.stats.auroc import auroc

    x, y, _ = separable
    tr, te = np.arange(0, 400, 2), np.arange(1, 400, 2)
    groups = (np.arange(tr.size) // 2).tolist()
    res = semantic_baseline(x[tr], y[tr], x[te], c_grid=[0.01, 1.0], folds=3, seed=0, groups=groups)
    assert set(res) == {"scores", "c", "cv_mean", "cv_sd"} and res["c"] in (0.01, 1.0)
    assert res["scores"].shape == te.shape and auroc(y[te], res["scores"]) > 0.99
    assert res["cv_mean"] > 0.99
    xn, yn = noise
    res_n = semantic_baseline(xn[::2], yn[::2], xn[1::2], c_grid=[1.0], folds=3, seed=0)
    assert abs(auroc(yn[1::2], res_n["scores"]) - 0.5) < 0.15


def test_shuffled_label_transfer_control_at_chance(separable):
    from evalaware.probes.controls import shuffled_label_transfer_auroc

    x, y, _ = separable
    value = shuffled_label_transfer_auroc(x[::2], y[::2], x[1::2], y[1::2], seed=0, c=1.0)
    assert abs(value - 0.5) < 0.15


def test_n_iter_is_logged_without_changing_numbers(separable):
    from evalaware.probes.linear import n_iter_summary

    x, y, _ = separable
    log: list[int] = []
    c = select_c(x, y, [0.01, 1.0], folds=3, n_iter_log=log)
    assert len(log) == 2 * 3 and all(n >= 1 for n in log)
    assert c == select_c(x, y, [0.01, 1.0], folds=3)
    probe = train_logreg_probe(x, y, c=c)
    assert 1 <= probe.meta["n_iter"] <= probe.meta["max_iter"] == 1000
    summary = n_iter_summary(log, probe.meta["n_iter"], 1000)
    assert summary["fits"] == 7 and summary["at_max_iter"] == 0
    capped = n_iter_summary([5, 1000], 1000, 1000)
    assert capped["at_max_iter"] == 2 and capped["max"] == 1000


def test_label_blind_threshold_and_rates():
    from evalaware.probes.protocol import label_blind_threshold, per_cell_rates

    scores = np.array([-3.0, -2.0, -1.0, 4.0, 5.0, 6.0])
    y = np.array([0, 0, 1, 1, 1, 0])
    t = label_blind_threshold(scores)
    assert t == pytest.approx(np.median(scores))
    rates = per_cell_rates(scores, y, ["a", "a", "b", "b", "b", "a"], threshold=t)
    assert rates["a"]["p_eval"] == pytest.approx(1 / 3) and rates["b"]["p_eval"] == pytest.approx(
        2 / 3
    )
    assert per_cell_rates(scores, y, ["a"] * 6)["a"]["p_eval"] == pytest.approx(0.5)


def test_direction_cosines_per_kind():
    from evalaware.probes.compare import direction_cosines

    e = np.eye(3, dtype=np.float32)
    dirs = {"m1": {"logreg": e[0], "mass_mean": e[1]}, "m2": {"logreg": e[0], "mass_mean": e[2]}}
    out = direction_cosines(dirs, {"m1": "b", "m2": "b"})
    assert out["logreg"]["models"] == ["m1", "m2"]
    assert out["logreg"]["matrix"][0][1] == pytest.approx(1.0)
    assert out["mass_mean"]["matrix"][0][1] == pytest.approx(0.0)


# ---------------------------------------------------------------- ADR-0012 R3, R4, R6 (session R-B)


def _small_cfg():
    import dataclasses

    from evalaware.utils.config import load_probe_config

    return dataclasses.replace(
        load_probe_config("default"), cv_folds=3, n_bootstrap=100, logreg_c_grid=[0.1, 1.0]
    )


def _review_counterexample():
    """The review's R3 counterexample: one perfectly separating feature among 32."""
    y = np.repeat([0, 1], 500)
    x = np.zeros((1000, 32))
    x[:, 0] = 2 * y - 1
    return x, y


def test_signed_random_direction_mean_hides_a_separable_feature():
    x, y = _review_counterexample()
    a = random_direction_aurocs(x, y, n=20, seed=0)
    assert set(a) == {0.0, 1.0}
    assert a.mean() == 0.45  # inside the historical [0.4, 0.6] band


def test_oriented_null_shows_the_separable_feature():
    from evalaware.probes.controls import oriented_random_direction_null

    x, y = _review_counterexample()
    null = oriented_random_direction_null(x, y, x, y, n=20, seed=0, probe_aurocs={"p": 1.0})
    assert null["oriented"] == [1.0] * 20
    assert null["oriented_mean"] == null["oriented_max"] == null["oriented_p95"] == 1.0
    assert null["probe_minus_oriented_p95"] == {"p": 0.0}
    # the signed per-direction AUROCs are the ones random_direction_mean averages
    assert null["per_direction"] == random_direction_aurocs(x, y, n=20, seed=0).tolist()
    assert set(null["fit_sign"]) == {-1, 1}


def test_oriented_null_sits_near_chance_on_noise_and_is_deterministic():
    from evalaware.probes.controls import oriented_random_direction_null

    means = []
    for seed in range(40):
        rng = np.random.default_rng(100 + seed)
        y = np.repeat([0, 1], 150)
        x_fit = rng.standard_normal((300, 16))
        x_test = rng.standard_normal((300, 16))
        means.append(
            oriented_random_direction_null(x_fit, y, x_test, y, seed=seed)["oriented_mean"]
        )
    assert abs(np.mean(means) - 0.5) < 0.01
    a = oriented_random_direction_null(x_fit, y, x_test, y, seed=3)
    b = oriented_random_direction_null(x_fit, y, x_test, y, seed=3)
    assert a == b
    brief = oriented_random_direction_null(x_fit, y, x_test, y, seed=3, detailed=False)
    assert set(brief) == {"oriented_mean", "oriented_max", "oriented_p95"}
    assert all(brief[k] == a[k] for k in brief)
    # oriented = signed with the fit-chosen sign applied (AUROC(-s) = 1 - AUROC(s))
    for s, sign, o in zip(a["per_direction"], a["fit_sign"], a["oriented"], strict=True):
        assert o == pytest.approx(s if sign > 0 else 1 - s, abs=1e-12)


def test_evaluate_cell_old_fields_match_the_f3118c1_snapshot():
    from evalaware.probes.protocol import evaluate_cell
    from tests._snapshot import load_snapshot, old_fields_differences, plain

    snap = load_snapshot()
    xs, main, transfer = _synthetic_cells()
    cfg = _small_cfg()
    new = plain([evaluate_cell(x, main, transfer, cfg) for x in xs])
    assert old_fields_differences(snap["evaluate_cell"], new) == []
    for res, tres in new:
        assert (
            "random_direction_null" in res and "per_direction" not in res["random_direction_null"]
        )
        assert "random_direction_null" in tres["bench_to_casual"]
    rng = np.random.default_rng(1)
    noise_y = np.array([1] * 150 + [0] * 150)
    noise_x = rng.standard_normal((300, 8)).astype(np.float32)
    assert (
        random_direction_aurocs(noise_x, noise_y, n=10).tolist()
        == (snap["random_direction_aurocs"])
    )


def test_evaluate_cell_detailed_keeps_the_per_direction_null():
    from evalaware.probes.protocol import evaluate_cell

    xs, main, transfer = _synthetic_cells()
    res, tres = evaluate_cell(xs[-1], main, transfer, _small_cfg(), True)
    null = res["random_direction_null"]
    assert len(null["per_direction"]) == len(null["oriented"]) == 20
    assert np.mean(null["per_direction"]) == pytest.approx(res["random_direction_mean"])
    for kind in ("logreg", "mass_mean"):
        assert null["probe_minus_oriented_p95"][kind] == pytest.approx(
            res[kind]["test"]["point"] - null["oriented_p95"]
        )
    assert len(tres["bench_to_casual"]["random_direction_null"]["oriented"]) == 20


def _grouped_block_problem():
    """Original prompts and two rewrites each (one group per prompt), laid out as blocks."""
    rng = np.random.default_rng(7)
    n_groups = 60
    groups = np.repeat(np.arange(n_groups), 3)
    y = np.repeat(np.arange(n_groups) % 2, 3)
    base = rng.standard_normal((n_groups, 10))
    x = (np.repeat(base, 3, axis=0) + 0.1 * rng.standard_normal((3 * n_groups, 10))).astype(
        np.float32
    )
    x[:, 0] += 0.5 * y
    fit = list(range(0, 120))
    test = list(range(120, 180))
    block = {
        "fit_idx": fit,
        "test_idx": test,
        "y_fit": y[fit],
        "y_test": y[test],
        "baseline_scores": {"noise": rng.normal(size=len(test))},
        "cells": ["all"] * len(test),
        "groups_fit": groups[fit].tolist(),
    }
    return x, block, groups[fit]


def test_inner_cv_of_evaluate_cell_keeps_every_group_on_one_side(monkeypatch):
    """ADR-0012 R4: with groups, no group of the fit items is on both sides of any inner fold of
    C selection, the CV and the shuffled-label control."""
    from evalaware.probes import linear
    from evalaware.probes.protocol import evaluate_cell

    x, block, groups = _grouped_block_problem()
    seen = []
    real = linear.cv_splits

    def recording(*args, **kwargs):
        splits = real(*args, **kwargs)
        seen.extend(splits)
        return splits

    monkeypatch.setattr(linear, "cv_splits", recording)
    evaluate_cell(x, block, {"t": block}, _small_cfg())
    assert len(seen) >= 3 * (2 + 1)  # C grid, CV and shuffled labels, three folds each
    for tr, te in seen:
        assert not set(groups[tr]) & set(groups[te])


def test_evaluate_classifiers_passes_groups_and_fit_groups_guards_them():
    from evalaware.probes.protocol import evaluate_classifiers, fit_groups

    x, block, groups = _grouped_block_problem()
    cfg = _small_cfg()
    fit, test = block["fit_idx"], block["test_idx"]
    args = (x[fit], block["y_fit"], x[test], block["y_test"], cfg, block["baseline_scores"])
    grouped, _, _ = evaluate_classifiers(*args, groups=groups.tolist())
    plain_cv, _, _ = evaluate_classifiers(*args)
    # rewrites of one prompt inflate the ungrouped CV; the held-out test AUROC is the same probe
    assert grouped["logreg"]["cv_mean"] < plain_cv["logreg"]["cv_mean"]
    metas = [{"group": g} for g in groups]
    assert fit_groups(metas, required=True) == groups.tolist()
    assert fit_groups([{}, {}], required=False) is None
    with pytest.raises(ValueError, match="none reach"):
        fit_groups([{}, {}], required=True)
    with pytest.raises(ValueError, match="need all or none"):
        fit_groups([{"group": 1}, {}], required=False)


def test_direction_cosines_across_widths_and_bases():
    """ADR-0012 R6: the review's 2048/4096 call gives null with a reason instead of raising."""
    from evalaware.probes.compare import direction_cosines

    out = direction_cosines(
        {"small": {"logreg": np.ones(2048)}, "large": {"logreg": np.ones(4096)}}
    )
    assert out["logreg"]["matrix"] == [[1.0, None], [None, 1.0]]
    assert out["logreg"]["ineligible"] == [
        {"pair": ["small", "large"], "reason": "width 2048 != 4096"}
    ]
    d = np.random.default_rng(5).standard_normal((3, 6)).astype(np.float32)
    dirs = {"a": {"logreg": d[0]}, "b": {"logreg": d[1]}, "c": {"logreg": d[2]}}
    mixed = direction_cosines(dirs, {"a": "base-1", "b": "base-1", "c": "base-2"})
    m = mixed["logreg"]["matrix"]
    assert m[0][1] == pytest.approx(cosine(d[0], d[1])) and m[0][2] is None and m[1][2] is None
    assert [e["reason"] for e in mixed["logreg"]["ineligible"]] == [
        "different bases: base-1 vs base-2"
    ] * 2
    undeclared = direction_cosines(dirs, {"a": "base-1", "b": None, "c": "base-1"})
    assert undeclared["logreg"]["ineligible"][0]["reason"] == "no declared base for b"
    # same width and base: the matrix of the reviewed commit
    from tests._snapshot import load_snapshot, old_fields_differences, plain

    same = plain(direction_cosines(dirs, dict.fromkeys(dirs, "base-1")))
    assert old_fields_differences(load_snapshot()["direction_cosines"], same) == []
    assert json.dumps(same)  # null-safe for the summary


def test_olmo_checkpoints_stay_eligible_for_cosines():
    from evalaware.probes.compare import direction_cosines
    from evalaware.utils.config import list_configs, load_model_config

    olmo = [m for m in list_configs("models") if m.startswith("olmo3-7b")]
    bases = {m: load_model_config(m).base for m in olmo}
    e = np.eye(4096, dtype=np.float32)[:1]
    out = direction_cosines({m: {"logreg": e[0]} for m in olmo}, bases)
    assert out["logreg"]["ineligible"] == []
