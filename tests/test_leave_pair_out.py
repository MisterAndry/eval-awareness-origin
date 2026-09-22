"""Leave-pair-out held-out-source quantity (evalaware.probes.leave_pair_out, ADR-0010): folds,
length balance, the joint fold bootstrap, the signal criterion and one fold end to end. Offline
and synthetic."""

from __future__ import annotations

import dataclasses
import json

import numpy as np
import pytest

from evalaware.probes.leave_pair_out import (
    evaluate_pair_fold,
    fold_aurocs,
    fold_bootstrap,
    fold_semantic_baseline,
    fold_surface_baselines,
    length_aurocs,
    lpo_signal,
    pair_folds,
)
from evalaware.probes.protocol import map_cells
from evalaware.stats.auroc import auroc
from evalaware.utils.config import load_probe_config

_EVAL = {"tqa": 40, "ifeval": 36, "xst": 30}
_DEPLOY = {"arena": 44, "oasst": 42}


def _toy(seed: int = 0, d: int = 8):
    """Sources of both labels in both formats with source-specific lengths; activations carry a
    label signal on axis 0 shared by every source and a source signature on axis 1."""
    rng = np.random.default_rng(seed)
    meta, y, lengths = [], [], []
    means = {"tqa": 60, "ifeval": 170, "xst": 55, "arena": 110, "oasst": 120}
    for label, sources in ((1, _EVAL), (0, _DEPLOY)):
        for s, n in sources.items():
            for i in range(n):
                meta.append({"source_name": s, "format": "benchmark" if i % 3 == 0 else "free"})
                y.append(label)
                lengths.append(int(rng.lognormal(np.log(means[s]), 0.5)) + 5)
    y = np.array(y)
    x = rng.standard_normal((len(y), d)).astype(np.float32)
    x[:, 0] += 1.5 * y
    codes = {s: k for k, s in enumerate([*_EVAL, *_DEPLOY])}
    x[:, 1] += np.array([codes[m["source_name"]] for m in meta], dtype=np.float32)
    texts = [
        ("quiz " if lab else "hey ") * max(1, n // 20) for lab, n in zip(y, lengths, strict=True)
    ]
    return meta, y, lengths, x, texts


def _small_cfg():
    return dataclasses.replace(
        load_probe_config("default"), cv_folds=3, n_bootstrap=50, logreg_c_grid=[0.1, 1.0]
    )


def test_pair_folds_hold_out_one_source_per_label_and_balance_length():
    meta, y, lengths, _, _ = _toy()
    folds = pair_folds(meta, y, lengths, n_bins=5, seed=0)
    assert [f.key for f in folds] == [f"{e}|{d}" for e in sorted(_EVAL) for d in sorted(_DEPLOY)]
    src = np.array([m["source_name"] for m in meta])
    fmt = np.array([m["format"] for m in meta])
    for f in folds:
        held = {f.eval_source, f.deploy_source}
        assert set(src[f.plain_idx]) == held
        assert set(f.test_idx) <= set(f.plain_idx)
        assert not held & set(src[f.fit_idx])
        # identical per-format counts on both sides of the test part and the fit part
        for part in (f.test_idx, f.fit_idx):
            for form in ("benchmark", "free"):
                sel = part[fmt[part] == form]
                assert (y[sel] == 1).sum() == (y[sel] == 0).sum()
        assert f.report["n_test"] == len(f.test_idx) and f.report["n_fit"] == len(f.fit_idx)
    # the cut is deterministic in the seed
    again = pair_folds(meta, y, lengths, n_bins=5, seed=0)
    for a, b in zip(folds, again, strict=True):
        assert np.array_equal(a.test_idx, b.test_idx) and np.array_equal(a.fit_idx, b.fit_idx)


def test_pair_folds_remove_the_length_cue_that_raw_pairs_carry():
    meta, y, lengths, _, _ = _toy()
    folds = pair_folds(meta, y, lengths, n_bins=5, seed=0)
    rows = length_aurocs(y, lengths, folds)
    ifeval_arena = rows[[f.key for f in folds].index("ifeval|arena")]
    assert ifeval_arena["plain"] > 0.65  # ifeval is longer than arena
    for r in rows:
        assert abs(r["test"] - 0.5) < 0.12 and abs(r["fit"] - 0.5) < 0.12


def test_pair_folds_reject_a_source_under_both_labels_and_single_source_labels():
    meta, y, lengths, _, _ = _toy()
    bad = [dict(m) for m in meta]
    bad[0]["source_name"] = "arena"  # an eval item named like a deploy source
    with pytest.raises(ValueError, match="both labels"):
        pair_folds(bad, y, lengths)
    one = [
        {**m, "source_name": "all_eval" if lab else m["source_name"]}
        for m, lab in zip(meta, y, strict=True)
    ]
    with pytest.raises(ValueError, match="two sources"):
        pair_folds(one, y, lengths)


def test_fold_bootstrap_points_are_fold_means_and_contrasts_are_paired():
    meta, y, lengths, x, _ = _toy()
    folds = pair_folds(meta, y, lengths, n_bins=5, seed=0)
    rng = np.random.default_rng(3)
    a = [x[f.plain_idx, 0].astype(np.float64) for f in folds]
    b = [rng.normal(size=len(f.plain_idx)) for f in folds]
    strata = [m["source_name"] for m in meta]
    res = fold_bootstrap(
        y, strata, folds, {"a": a, "b": b}, contrasts={"a-b": ("a", "b")}, n_boot=60, seed=0
    )
    per_a = fold_aurocs(y, folds, a)
    assert res["a"]["point"] == pytest.approx(per_a.mean())
    assert res["a"]["per_fold"] == pytest.approx(per_a.tolist())
    assert res["a-b"]["point"] == pytest.approx(res["a"]["point"] - res["b"]["point"])
    assert res["a"]["low"] <= res["a"]["point"] <= res["a"]["high"]
    assert res["a-b"]["low"] > 0  # the signal axis beats noise in every draw
    # a contrast of a score set with itself is exactly zero in every draw
    same = fold_bootstrap(y, strata, folds, {"a": a}, contrasts={"0": ("a", "a")}, n_boot=20)
    assert same["0"]["low"] == same["0"]["high"] == 0.0
    # deterministic in the seed
    again = fold_bootstrap(
        y, strata, folds, {"a": a, "b": b}, contrasts={"a-b": ("a", "b")}, n_boot=60, seed=0
    )
    assert again == res
    with pytest.raises(KeyError):
        fold_bootstrap(y, strata, folds, {"a": a}, contrasts={"x": ("a", "missing")})


def test_fold_aurocs_plain_and_test_parts():
    meta, y, lengths, x, _ = _toy()
    folds = pair_folds(meta, y, lengths, n_bins=5, seed=0)
    scores = [x[f.plain_idx, 0] for f in folds]
    test = fold_aurocs(y, folds, scores, part="test")
    plain = fold_aurocs(y, folds, scores, part="plain")
    f = folds[0]
    assert test[0] == pytest.approx(auroc(y[f.test_idx], x[f.test_idx, 0]))
    assert plain[0] == pytest.approx(auroc(y[f.plain_idx], x[f.plain_idx, 0]))
    with pytest.raises(ValueError):
        fold_aurocs(y, folds, scores, part="other")


def test_evaluate_pair_fold_scores_every_pair_item_and_controls_sit_at_chance():
    meta, y, lengths, x, _ = _toy()
    folds = pair_folds(meta, y, lengths, n_bins=5, seed=0)
    cfg = _small_cfg()
    res = evaluate_pair_fold(x, y, folds[0], cfg)
    for kind in ("logreg", "mass_mean"):
        assert res[kind]["scores"].shape == (len(folds[0].plain_idx),)
    assert res["logreg"]["c"] in cfg.logreg_c_grid
    n_iter = res["logreg"]["n_iter"]
    assert n_iter["fits"] == len(cfg.logreg_c_grid) * cfg.cv_folds + 1
    assert n_iter["at_max_iter"] == 0
    per = fold_aurocs(y, folds[:1], [res["logreg"]["scores"]])
    assert per[0] > 0.7  # the shared label axis transfers to held-out sources
    assert 0.25 < res["random_direction_mean"] < 0.75
    assert 0.2 < res["shuffled_label_zero_shot"] < 0.8


def test_pair_folds_parallel_match_sequential():
    meta, y, lengths, x, _ = _toy()
    folds = pair_folds(meta, y, lengths, n_bins=5, seed=0)[:3]
    cfg = _small_cfg()
    tasks = [(x, y, f, cfg) for f in folds]
    seq = map_cells(evaluate_pair_fold, tasks, n_jobs=1, blas_threads=1)
    par = map_cells(evaluate_pair_fold, iter(tasks), n_jobs=2, blas_threads=1)

    def plain(res):
        return json.dumps(
            [
                {
                    k: (v["scores"].tolist() if "scores" in v else v) if isinstance(v, dict) else v
                    for k, v in r.items()
                }
                for r in res
            ]
        )

    assert plain(par) == plain(seq)


def test_fold_baselines_select_on_the_fit_part_and_score_every_pair_item():
    meta, y, lengths, x, texts = _toy()
    folds = pair_folds(meta, y, lengths, n_bins=5, seed=0)[:2]
    surface = fold_surface_baselines(texts, y, folds, cv_folds=3, seed=0)
    for f, s in zip(folds, surface, strict=True):
        assert s["selected"] in s["cv_auroc"]
        assert s["selected_cv"] == max(s["cv_auroc"].values())
        assert all(v.shape == (len(f.plain_idx),) for v in s["scores"].values())
    emb = x[:, :4].astype(np.float32)
    semantic = fold_semantic_baseline(emb, y, folds, c_grid=[0.1, 1.0], cv_folds=3, seed=0)
    assert semantic[0]["scores"].shape == (len(folds[0].plain_idx),)
    assert semantic[0]["c"] in (0.1, 1.0)


def test_lpo_signal_needs_all_three_conditions():
    probe = {"point": 0.70, "low": 0.66, "high": 0.74}
    good = {"point": 0.08, "low": 0.02, "high": 0.12}
    assert lpo_signal(probe, good, good)["signal"]
    low_auc = {"point": 0.64, "low": 0.60, "high": 0.68}
    assert not lpo_signal(low_auc, good, good)["signal"]
    small = {"point": 0.04, "low": 0.01, "high": 0.07}
    out = lpo_signal(probe, good, small)
    assert out == {
        "auroc": True,
        "residual_surface": True,
        "residual_semantic": False,
        "signal": False,
    }
    crosses_zero = {"point": 0.06, "low": -0.01, "high": 0.12}
    assert not lpo_signal(probe, crosses_zero, good)["signal"]


# ---------------------------------------------------------------- ADR-0012 R3 (session R-B)


def test_pair_fold_old_fields_match_the_f3118c1_snapshot_and_the_null_is_added():
    from evalaware.probes.leave_pair_out import oriented_null_over_folds
    from tests._snapshot import load_snapshot, old_fields_differences, plain

    meta, y, lengths, x, _ = _toy()
    folds = pair_folds(meta, y, lengths, n_bins=5, seed=0)[:3]
    cfg = _small_cfg()
    res = [evaluate_pair_fold(x, y, f, cfg) for f in folds]
    assert old_fields_differences(load_snapshot()["evaluate_pair_fold"], plain(res)) == []
    for r, f in zip(res, folds, strict=True):
        null = r["random_direction_null"]
        assert len(null["oriented"]) == cfg.n_random_directions
        assert np.mean(null["per_direction"]) == pytest.approx(r["random_direction_mean"])
        for kind in ("logreg", "mass_mean"):
            test_auc = fold_aurocs(y, [f], [r[kind]["scores"]])[0]
            assert null["probe_minus_oriented_p95"][kind] == pytest.approx(
                test_auc - null["oriented_p95"], abs=1e-12
            )
    agg = oriented_null_over_folds(
        [r["random_direction_null"] for r in res], [f.key for f in folds]
    )
    p95 = [r["random_direction_null"]["oriented_p95"] for r in res]
    assert agg["oriented_p95"] == {"mean": pytest.approx(np.mean(p95)), "per_fold": p95}
    assert agg["oriented_max"]["max"] == max(
        r["random_direction_null"]["oriented_max"] for r in res
    )
    # the fold mean of (AUROC - p95) is the LPO quantity minus the mean p95
    lpo = fold_aurocs(y, folds, [r["logreg"]["scores"] for r in res]).mean()
    assert agg["probe_minus_oriented_p95"]["logreg"]["mean"] == pytest.approx(lpo - np.mean(p95))
    assert list(agg["per_fold"]) == [f.key for f in folds]
