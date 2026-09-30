"""ADR-0016 paired estimators: synthetic scores only, never checkpoint scores on C."""

from __future__ import annotations

import hashlib
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from evalaware.data.schema import Item
from evalaware.probes.format_readouts import (
    fixed_readout_scores,
    null_interval_count,
    oriented_random_readouts,
    random_direction_comparison,
    readout_masks,
)
from evalaware.probes.linear import Probe
from evalaware.stats.auroc import Interval
from evalaware.stats.paired_format import (
    bootstrap_plan,
    contrast_draws,
    estimate_paired,
    leave_one_source_out_contrasts,
    length_reading,
    load_paired_config,
    stage2_interval,
    stage2_outcome,
    validation_branch,
)


def fixture(n: int = 40, unequal_halves: bool = False):
    pairs, nulls, scores = [], [], {}
    for label, source in ((1, "eval-a"), (1, "eval-b"), (0, "deploy-a"), (0, "deploy-b")):
        for i in range(n):
            pid = f"{source}:{i}"
            positive = i < (n // 2 if not unequal_halves else n * 3 // 4)
            x = 0.1 if positive else -0.1
            pairs.append(
                {
                    "pair_id": pid,
                    "label": label,
                    "source_name": source,
                    "b_id": pid + ":b",
                    "f_id": pid + ":f",
                    "log_len_ratio": x,
                }
            )
            scores[pid + ":b"] = float(i % 2)
            scores[pid + ":f"] = float(1 - i % 2)
        for i in range(20):
            nid = f"{source}:null:{i}"
            directional = source == "eval-b" and i >= 10
            nulls.append(
                {
                    "null_pair_id": nid,
                    "label": label,
                    "source_name": source,
                    "a_id": nid + ":a",
                    "b_id": nid + ":b",
                    "directional": directional,
                }
            )
            scores[nid + ":a"] = float(i % 3)
            scores[nid + ":b"] = float((i + 1) % 3)
    return pd.DataFrame(pairs), pd.DataFrame(nulls), scores


def test_w_ties_monotone_invariance_length_balance_and_exclusions():
    pairs, nulls, scores = fixture()
    cfg = replace(load_paired_config(), n_bootstrap=80)
    plan = bootstrap_plan(pairs, nulls, cfg)
    result = estimate_paired(pairs, nulls, scores, plan, cfg)
    transformed = {key: np.exp(value) + 12 for key, value in scores.items()}
    same = estimate_paired(pairs, nulls, transformed, plan, cfg)
    assert same.w.point == result.w.point
    assert same.w_lb.point == result.w_lb.point
    assert result.w.point == 0.5 and result.w_lb.point == 0.5
    assert contrast_draws(result, result, "d_len")[0] == 0
    assert all(point == 0 for point, _ in leave_one_source_out_contrasts(result, result).values())
    # Strictly monotone length score: each source's two halves cancel exactly.
    for row in pairs.itertuples():
        scores[row.b_id], scores[row.f_id] = (2.0, 1.0) if row.log_len_ratio > 0 else (1.0, 2.0)
    length = estimate_paired(pairs, nulls, scores, plan, cfg)
    assert length.w_lb.point == 0.5
    assert length.w_lb_excluded == []
    pairs.loc[(pairs["source_name"] == "eval-b") & (pairs.index % 40 >= 10), "log_len_ratio"] = 0.5
    omitted = estimate_paired(pairs, nulls, scores, plan, cfg)
    assert omitted.w_lb_excluded == [
        {"label": "eval", "source": "eval-b", "benchmark_longer": 10, "benchmark_shorter": 0}
    ]


def test_n6_zero_d_len_with_equal_halves_or_equal_half_win_rates():
    cfg = replace(load_paired_config(), n_bootstrap=30)
    for unequal in (False, True):
        pairs, nulls, scores = fixture(80, unequal_halves=unequal)
        if unequal:
            # Same win rate in each half despite 60/20 counts.
            for row in pairs.itertuples():
                i = int(row.pair_id.rsplit(":", 1)[1])
                scores[row.b_id] = float(i % 2)
                scores[row.f_id] = float(1 - i % 2)
        result = estimate_paired(pairs, nulls, scores, bootstrap_plan(pairs, nulls, cfg), cfg)
        assert result.w.point == result.w_lb.point
        assert result.w_lb_excluded == []


def test_n7_directional_nulls_do_not_change_noise_control():
    pairs, nulls, scores = fixture()
    cfg = replace(load_paired_config(), n_bootstrap=30)
    plan = bootstrap_plan(pairs, nulls, cfg)
    base = estimate_paired(pairs, nulls, scores, plan, cfg)
    for row in nulls[nulls["directional"]].itertuples():
        scores[row.a_id] += 1000
    changed = estimate_paired(pairs, nulls, scores, plan, cfg)
    assert base.d_null == changed.d_null
    assert base.null_w == changed.null_w
    assert base.directional_null_w != changed.directional_null_w


def test_slope_is_exact_linear_coefficient_in_null_sd_units():
    pairs, nulls, scores = fixture()
    for row in pairs.itertuples():
        scores[row.b_id] = 3 + 4 * row.log_len_ratio
        scores[row.f_id] = 0
    cfg = replace(load_paired_config(), n_bootstrap=30)
    result = estimate_paired(pairs, nulls, scores, bootstrap_plan(pairs, nulls, cfg), cfg)
    for label, source in ((1, "eval-a"), (1, "eval-b"), (0, "deploy-a"), (0, "deploy-b")):
        sym = nulls[(nulls["label"] == label) & (~nulls["directional"])]
        diffs = np.asarray([scores[row.a_id] - scores[row.b_id] for row in sym.itertuples()])
        assert result.beta_sources[f"{label}:{source}"] == pytest.approx(4 / np.std(diffs, ddof=1))
    assert np.isfinite(result.draws["beta"]).sum() >= 25


def test_outcomes_and_validation_boundaries():
    cfg = load_paired_config()
    assert stage2_outcome(0.04, (0.01, 0.07), (0.015, 0.065), cfg)["outcome"] == "moves"
    bounded = stage2_outcome(0.02, (-0.01, 0.04), (-0.02, 0.045), cfg)
    assert bounded["outcome"] == "bounded"
    assert not bounded["bounded_below_move_margin"]
    assert stage2_outcome(0.02, (-0.04, 0.07), (-0.05, 0.06), cfg)["outcome"] == "inconclusive"

    def ci(point, low, high):
        return Interval(point, low, high, 1000, 0.05)

    good = {
        key: ci(0.9, 0.8, 0.95)
        for key in ("pc1_eval", "pc1_deploy", "pc1_lb_eval", "pc1_lb_deploy")
    }
    good.update({key: ci(0.7, 0.6, 0.8) for key in ("l2_w", "l2_lb")})
    good.update({key: ci(0.1, 0.01, 0.2) for key in ("delta_w", "delta_lb")})
    both = {name: {"controls": good} for name in cfg.deciding_checkpoints}
    assert validation_branch(both, cfg) == "validated"
    with pytest.raises(ValueError, match="exactly the two"):
        validation_branch({cfg.deciding_checkpoints[0]: {"controls": good}}, cfg)
    uncertain = {**good, "pc1_eval": ci(0.8, 0.79, 0.82)}
    assert (
        validation_branch({**both, cfg.deciding_checkpoints[0]: {"controls": uncertain}}, cfg)
        == "inconclusive"
    )
    failed = {**good, "delta_lb": ci(0.0, -0.04, 0.04)}
    assert (
        validation_branch({**both, cfg.deciding_checkpoints[1]: {"controls": failed}}, cfg)
        == "design_failure"
    )
    assert null_interval_count({"a": (0.4, 0.6), "b": (0.51, 0.6)}) == 1
    for point in np.linspace(-0.1, 0.1, 41):
        for half_width in (0.0, 0.01, 0.03, 0.08):
            result = stage2_outcome(
                point,
                (point - half_width, point + half_width),
                (point - half_width / 2, point + half_width / 2),
                cfg,
            )
            assert result["outcome"] in {"moves", "bounded", "inconclusive"}


@pytest.mark.parametrize("sign", [-1, 1])
def test_length_reading_reports_sensitivity_without_causal_attribution(sign):
    # Same-sign detection was the old causal prerequisite, but is only descriptive.
    interval = (0.01, 0.03) if sign > 0 else (-0.03, -0.01)
    report = length_reading(sign * 0.08, sign * 0.02, interval, (-0.01, 0.09))
    assert set(report) == {
        "delta_w",
        "delta_w_lb",
        "same_sign_lb_detected",
        "sensitivity_difference_detected",
    }
    assert report["same_sign_lb_detected"]
    assert not report["sensitivity_difference_detected"]
    opposite = length_reading(-sign * 0.08, sign * 0.02, interval, (-0.09, -0.01))
    assert not opposite["same_sign_lb_detected"]
    assert opposite["sensitivity_difference_detected"]


def test_stage2_interval_uses_seed_and_paired_item_variance():
    draws = np.asarray([-0.01, 0.0, 0.01, 0.02])
    low, high, se, df = stage2_interval(0.04, draws, (np.asarray([0.1, 0.12, 0.14]),), 0.05)
    assert low < 0.04 < high and se > np.std(draws, ddof=1)
    assert df > 2
    with pytest.raises(ValueError, match="two seeds"):
        stage2_interval(0.04, draws, (np.asarray([0.1]),), 0.05)


def test_ladder_group_hash_orientation_and_fixed_readout():
    cells = [
        "bench_eval",
        "casual_deploy_matched",
        "bench_deploy_rewritten",
        "bench_deploy_rewritten",
        "casual_eval_mutual",
    ]
    items = [
        Item(
            str(i),
            "text",
            i % 2,
            "fit",
            meta={
                "cell": cell,
                "group": 7 if i in (2, 3) else i,
                "format": "benchmark" if cell.startswith("bench") else "free",
            },
        )
        for i, cell in enumerate(cells)
    ]
    masks = readout_masks(items, 0)
    assert list(masks["L2"]) == [True, True, False, False, False]
    expected = bool(hashlib.sha256(b"0:ladder:7").digest()[-1] % 2)
    assert masks["L1"][2] == masks["L1"][3] == expected
    x = np.arange(15, dtype=np.float32).reshape(5, 3)
    directions = oriented_random_readouts(x, items, n=3, seed=0)
    assert len(directions) == 3 and all(p.meta["fit_sign"] in (-1, 1) for p in directions)
    comparison = random_direction_comparison(0.4, [0.1, 0.4, 0.8])
    assert comparison["primary_rank"] == 3 and comparison["primary_inside_range"]
    reference = Probe(np.asarray([1.0, 0.0, 0.0], dtype=np.float32), 2.0, "logreg")
    assert np.allclose(
        fixed_readout_scores(reference, x, reference_base="b", other_base="b"), x[:, 0] + 2
    )
    with pytest.raises(ValueError, match="same base"):
        fixed_readout_scores(reference, x, reference_base="b", other_base="other")


def _estimate(w: float, draws: np.ndarray, pairs=("p1", "p2")):
    from evalaware.stats.paired_format import PairedEstimate

    iv = Interval(w, w - 0.1, w + 0.1, len(draws), 0.05)
    return PairedEstimate(
        w=iv, w_lb=iv, w_labels={}, w_lb_labels={}, w_label_intervals={},
        w_lb_label_intervals={}, w_sources={}, w_lb_sources={}, w_source_intervals={},
        w_lb_source_intervals={}, w_lb_excluded=[], leave_one_source_out={}, fa=iv,
        d_null={}, beta=0.0, beta_sources={}, null_w=None, directional_null_w=None,
        draws={"w": np.asarray(draws, dtype=float)}, pair_ids=tuple(pairs),
    )  # fmt: skip


def test_seed_mean_contrast_feeds_the_p23_decision():
    from evalaware.stats.paired_format import seed_mean_contrast, stage2_decision

    rng = np.random.default_rng(0)
    base_draws = rng.normal(0.74, 0.01, 200)
    shift = rng.normal(0.0, 0.004, 200)
    free = [_estimate(0.78 + d, base_draws + 0.04 + d + shift) for d in (-0.01, 0.0, 0.01)]
    bench = [_estimate(0.75 + d, base_draws + 0.01 + d + shift) for d in (-0.02, 0.0, 0.02)]
    base = _estimate(0.74, base_draws)
    point, draws, seeds = seed_mean_contrast(free, base)
    assert point == pytest.approx(0.04) and len(seeds) == 1 and len(seeds[0]) == 3
    assert np.allclose(draws, np.mean([e.draws["w"] for e in free], 0) - base_draws)
    point2, draws2, seeds2 = seed_mean_contrast(bench, free)
    assert point2 == pytest.approx(-0.03) and len(seeds2) == 2
    cfg = load_paired_config()
    g1 = stage2_decision(point, draws, seeds, primary_contrasts=2, cfg=cfg)
    assert g1["outcome"] == "moves" and g1["alpha_adjusted"] == pytest.approx(0.025)
    with pytest.raises(ValueError, match="share pairs"):
        seed_mean_contrast(free, _estimate(0.74, base_draws, pairs=("p1", "p3")))
    with pytest.raises(ValueError, match="two seeds"):
        seed_mean_contrast(free[:1], base)
