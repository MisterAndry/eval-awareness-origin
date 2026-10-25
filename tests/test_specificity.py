"""Stored-data specificity audit helpers (evalaware.probes.specificity; B-2026-10-24 task 2a).

Synthetic pairs, scores and activations only; the real-cache reproduction runs inside
`run_specificity_audit` before any audit quantity is written.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from evalaware.data.schema import Item
from evalaware.probes import specificity as sp
from evalaware.probes.format_readouts import oriented_random_readouts
from evalaware.probes.linear import Probe
from evalaware.probes.stage2 import seed_contrast
from evalaware.stats.auroc import Interval
from evalaware.stats.paired_format import (
    PairedEstimate,
    bootstrap_plan,
    estimate_paired,
    load_paired_config,
    stage2_interval,
)


def _pairs(n: int = 50):
    pairs, nulls, ids = [], [], []
    for label, source in ((1, "eval-a"), (1, "eval-b"), (0, "deploy-a"), (0, "deploy-b")):
        for i in range(n):
            pid = f"{source}:{i}"
            pairs.append(
                {
                    "pair_id": pid,
                    "label": label,
                    "source_name": source,
                    "b_id": pid + ":b",
                    "f_id": pid + ":f",
                    "log_len_ratio": 0.2 if i % 2 else -0.2,
                }
            )
            ids += [pid + ":b", pid + ":f"]
        for i in range(6):
            nid = f"{source}:null:{i}"
            nulls.append(
                {
                    "null_pair_id": nid,
                    "label": label,
                    "source_name": source,
                    "a_id": nid + ":a",
                    "b_id": nid + ":b",
                    "directional": False,
                }
            )
            ids += [nid + ":a", nid + ":b"]
    return pd.DataFrame(pairs), pd.DataFrame(nulls), ids


def _setup(seed: int = 0):
    rng = np.random.default_rng(seed)
    pairs, nulls, ids = _pairs()
    cfg = load_paired_config()
    plan = bootstrap_plan(pairs, nulls, cfg)
    return rng, pairs, nulls, ids, cfg, plan


def _estimate(pairs, nulls, ids, scores, plan, cfg) -> PairedEstimate:
    return estimate_paired(pairs, nulls, dict(zip(ids, scores, strict=True)), plan, cfg)


def test_pair_wins_and_w_point_equal_estimate_paired_including_ties():
    rng, pairs, nulls, ids, cfg, plan = _setup()
    scores = np.round(rng.standard_normal(len(ids)), 1)  # coarse values create ties
    est = _estimate(pairs, nulls, ids, scores, plan, cfg)
    wins = sp.pair_wins(scores, sp.pair_index(pairs, ids))
    assert set(np.unique(wins)) <= {0.0, 0.5, 1.0} and (wins == 0.5).any()
    assert sp.w_point(pairs, wins) == est.w.point
    with pytest.raises(ValueError):
        sp.pair_index(pairs, [i for i in ids if i != pairs["f_id"].iloc[0]])


def test_subset_w_reproduces_w_labels_and_sources_and_restricts_draws():
    rng, pairs, nulls, ids, cfg, plan = _setup(1)
    scores = rng.standard_normal(len(ids))
    est = _estimate(pairs, nulls, ids, scores, plan, cfg)
    wins = sp.pair_wins(scores, sp.pair_index(pairs, ids))
    every = np.ones(len(pairs), dtype=bool)
    point, draws, n = sp.subset_w(pairs, wins, plan, every)
    assert point == est.w.point and np.array_equal(draws, est.draws["w"]) and n == len(pairs)
    for label in ("eval", "deploy"):
        value, _, n = sp.subset_w(pairs, wins, plan, every, label=label)
        assert value == est.w_labels[label] and n == 100
    source = pairs["source_name"].to_numpy()
    value, draws, n = sp.subset_w(pairs, wins, plan, source == "eval-b", label="eval")
    assert value == est.w_sources["1:eval-b"] and n == 50
    # each draw uses only resampled pairs of the subset
    want = np.asarray([wins[d[(1, "eval-b")]].mean() for d in plan.format_draws])
    assert np.allclose(draws, want, atol=0, rtol=0)
    # a subset removing one source of a label reweights that label to its remaining source
    keep = source != "eval-a"
    value = sp.subset_w(pairs, wins, plan, keep)[0]
    assert value == est.leave_one_source_out["1:eval-a"].point
    with pytest.raises(ValueError):
        sp.subset_w(pairs, wins, plan, np.zeros(len(pairs), dtype=bool))
    with pytest.raises(ValueError):
        sp.subset_w(pairs, wins, plan, every, label="both")


def test_flipped_readout_negates_scores_and_complements_w():
    rng, pairs, nulls, ids, cfg, plan = _setup(2)
    x = rng.standard_normal((len(ids), 6)).astype(np.float32)
    d = rng.standard_normal(6).astype(np.float32)
    probe = Probe(direction=d / np.linalg.norm(d), bias=0.3, kind="random", meta={"fit_sign": 1})
    back = sp.flipped(probe)
    assert np.array_equal(back.scores(x), -probe.scores(x)) and back.meta["fit_sign"] == 1
    index = sp.pair_index(pairs, ids)
    w = sp.w_point(pairs, sp.pair_wins(probe.scores(x), index))
    w_back = sp.w_point(pairs, sp.pair_wins(back.scores(x), index))
    assert w + w_back == pytest.approx(1.0, abs=1e-12)


def test_random_fit_aurocs_set_the_registered_orientation():
    rng = np.random.default_rng(3)
    items = [
        Item(id=f"i{i}", text="synthetic", label=i % 2, source="fixture", split="train", meta={})
        for i in range(120)
    ]
    x = rng.standard_normal((120, 16)).astype(np.float32)
    x[:, :3] += 0.8 * np.asarray([it.label for it in items])[:, None]
    aurocs = sp.random_fit_aurocs(x, items, n=40, seed=0)
    signs = np.asarray(
        [p.meta["fit_sign"] for p in oriented_random_readouts(x, items, n=40, seed=0)]
    )
    assert aurocs.shape == (40,) and np.array_equal(signs == 1, aurocs >= 0.5)
    assert (signs == -1).any() and (signs == 1).any()


def _est(w: float, draws: np.ndarray) -> PairedEstimate:
    iv = Interval(w, w - 0.1, w + 0.1, len(draws), 0.05)
    return PairedEstimate(
        iv, iv, {}, {}, {}, {}, {}, {}, {}, {}, [], {}, iv, {}, 0.0, {}, None, None,
        {"w": draws}, ("p1", "p2"),
    )  # fmt: skip


def test_contrast_interval_matches_seed_contrast_for_base_and_seeded_references():
    rng = np.random.default_rng(4)
    arm = [_est(0.7 + 0.01 * k, 0.7 + 0.02 * rng.standard_normal(200)) for k in range(5)]
    other = [_est(0.66 + 0.01 * k, 0.66 + 0.02 * rng.standard_normal(200)) for k in range(5)]
    base = [_est(0.74, 0.74 + 0.02 * rng.standard_normal(200))]
    for ref in (base, other):
        value, item, seeds = seed_contrast(arm, ref)
        want = stage2_interval(value, item, seeds, 0.05)
        got = sp.contrast_interval(
            [e.w.point for e in arm], [e.draws["w"] for e in arm],
            [e.w.point for e in ref], [e.draws["w"] for e in ref],
        )  # fmt: skip
        assert got["point"] == value and got["interval"] == [want[0], want[1]]
        assert got["se"] == want[2] and got["df"] == want[3]
    with pytest.raises(ValueError):
        sp.contrast_interval([0.7], [np.zeros(3)], [0.7], [np.zeros(3)])


def test_paired_difference_with_a_base_reference_is_the_per_seed_difference():
    rng = np.random.default_rng(5)
    x = [_est(0.70 + 0.01 * k, 0.70 + 0.02 * rng.standard_normal(200)) for k in range(5)]
    y = [_est(0.68 + 0.012 * k, 0.68 + 0.02 * rng.standard_normal(200)) for k in range(5)]
    base = [_est(0.74, 0.74 + 0.02 * rng.standard_normal(200))]
    got = sp.paired_difference(x, y, base, base)
    diffs = np.asarray([a.w.point - b.w.point for a, b in zip(x, y, strict=True)])
    item = np.mean([a.draws["w"] - b.draws["w"] for a, b in zip(x, y, strict=True)], axis=0)
    want = stage2_interval(float(diffs.mean()), item, (diffs,), 0.05)
    assert got["point"] == pytest.approx(diffs.mean(), abs=1e-15)
    assert got["interval"] == pytest.approx([want[0], want[1]], abs=1e-15)
    # two seeded sides: the reference's per-seed differences add their own seed term
    two = sp.paired_difference(x, y, y, x)
    assert two["point"] == pytest.approx(2 * diffs.mean(), abs=1e-15) and two["se"] > got["se"]


def test_random_summary_counts_bins_and_first_20():
    gamma = np.linspace(-0.1, 0.1, 50)
    base_w = np.linspace(0.3, 0.8, 50)
    out = sp.random_summary(gamma, base_w, refit=-0.05, fixed=-0.08)
    assert out["n"] == 50 and out["min"] == -0.1 and out["max"] == 0.1
    assert out["at_or_below_refit"] == int(np.sum(gamma <= -0.05))
    assert out["at_or_below_fixed"] == int(np.sum(gamma <= -0.08))
    assert sum(b["n"] for b in out["by_base_w"]) == 50
    assert sum(b["at_or_below_refit"] for b in out["by_base_w"]) == out["at_or_below_refit"]
    assert sum(b["at_or_below_fixed"] for b in out["by_base_w"]) == out["at_or_below_fixed"]
    assert out["first_20"]["max"] == gamma[:20].max()
    assert list(sp.PROCEDURES) == ["registered", "base_orientation", "base_scale", "transported"]


def _state(w: float, draws: np.ndarray, *, adapter: bool = True, fixed=None, cross=None):
    st = {"est": {"L0": _est(w, draws)}}
    if adapter:
        st["fixed_est"] = {"L0": fixed}
        st["crossed_est"] = {"L0": cross}
    return st


def test_interaction_is_zero_for_additive_readout_and_activation_effects():
    rng = np.random.default_rng(6)
    noise = [0.01 * rng.standard_normal(200) for _ in range(4)]
    base = _state(0.74, 0.74 + noise[0], adapter=False)
    arm = []
    for k in range(5):
        move, readout = -0.06 - 0.002 * k, 0.01 + 0.001 * k  # additive: W = base + move + readout
        fixed = _est(0.74 + move, 0.74 + move + noise[1])
        cross = _est(0.74 + readout, 0.74 + readout + noise[2])
        own = 0.74 + move + readout
        arm.append(_state(own, own + noise[1] + noise[2] - noise[0], fixed=fixed, cross=cross))
    got = sp.interaction(arm, [base], base, "L0")
    assert got["point"] == pytest.approx(0.0, abs=1e-12)
    assert np.allclose(got["interval"], 0.0, atol=1e-12)
    # a non-additive part shows as the interaction
    arm[0]["est"]["L0"] = _est(arm[0]["est"]["L0"].w.point + 0.05, arm[0]["est"]["L0"].draws["w"])
    assert sp.interaction(arm, [base], base, "L0")["point"] == pytest.approx(0.01, abs=1e-12)


def test_w_columns_and_draws_equal_the_scalar_estimators():
    """W of many directions at once equals w_point / subset_w per column (summation order only)."""
    rng, pairs, nulls, ids, cfg, plan = _setup(3)
    scores = np.round(rng.standard_normal((len(ids), 7)), 1)
    index = sp.pair_index(pairs, ids)
    wins = np.stack([sp.pair_wins(scores[:, k], index) for k in range(7)], axis=1)
    groups = sp._groups(pairs.reset_index(drop=True))
    cols = sp.w_columns(wins, groups)
    draws = sp.w_column_draws(wins, plan)
    assert draws.shape == (cfg.n_bootstrap, 7)
    everything = np.ones(len(pairs), dtype=bool)
    for k in range(7):
        point, want, _ = sp.subset_w(pairs, wins[:, k], plan, everything)
        assert cols[k] == pytest.approx(sp.w_point(pairs, wins[:, k]), abs=1e-14)
        assert cols[k] == pytest.approx(point, abs=1e-14)
        np.testing.assert_allclose(draws[:, k], want, rtol=0, atol=1e-14)
    est = _estimate(pairs, nulls, ids, scores[:, 0], plan, cfg)
    np.testing.assert_allclose(draws[:, 0], est.draws["w"], rtol=0, atol=1e-14)


def test_rank_fraction_counts_ties_against_the_value_and_vectorises():
    ref = np.asarray([0.1, 0.2, 0.2, 0.3])
    assert sp.rank_fraction(0.05, ref) == pytest.approx(1 / 5)
    assert sp.rank_fraction(0.2, ref) == pytest.approx(4 / 5)  # ties count against it
    assert sp.rank_fraction(0.9, ref) == pytest.approx(1.0)
    many = sp.rank_fraction(np.asarray([0.05, 0.2]), np.stack([ref, ref + 1]))
    np.testing.assert_allclose(many, [1 / 5, 1 / 5])
    # exchangeable null: P(rank_fraction <= .05) <= .05
    rng = np.random.default_rng(0)
    sims = rng.standard_normal((4000, 100))
    rates = np.mean(sp.rank_fraction(sims[:, 0], sims[:, 1:]) <= 0.05)
    assert rates <= 0.05 + 3 * np.sqrt(0.05 * 0.95 / 4000)
