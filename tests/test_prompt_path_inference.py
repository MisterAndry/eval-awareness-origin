"""Analytic/counterexample controls for paired EXP-038 inference; no model or cache."""

import numpy as np
import pytest
from scipy.stats import t

from evalaware.stats.prompt_path import WObservation, contrast, decision


def test_w_only_preserves_legacy_orientation_ties_and_macro_source_weights():
    from types import SimpleNamespace

    import pandas as pd

    from evalaware.stats.prompt_path import observation_from_scores

    # Label0: two sources (one tie, three losses); label1: one win.
    # Equal-label/equal-source W is (.25 + 1)/2=.625; pooled wins1.5/5=.3.
    frame = pd.DataFrame(
        {
            "pair_id": list("abcde"),
            "b_id": list("ABCDE"),
            "f_id": list("vwxyz"),
            "label": [0, 0, 0, 0, 1],
            "source_name": ["s1", "s2", "s2", "s2", "s3"],
        }
    )
    groups = {
        (0, "s1"): np.asarray([0]),
        (0, "s2"): np.asarray([1, 2, 3]),
        (1, "s3"): np.asarray([4]),
    }
    plan = SimpleNamespace(format_ids=tuple("abcde"), format_draws=(groups, groups))
    scores = dict(zip("ABCDE", [0, -1, -1, -1, 1], strict=True)) | dict.fromkeys("vwxyz", 0)
    observation = observation_from_scores(frame, scores, plan)
    assert observation.point == 0.625
    assert np.array_equal(observation.draws, [0.625, 0.625])
    inverted = observation_from_scores(frame, {k: -v for k, v in scores.items()}, plan)
    assert inverted.point == 0.375
    with pytest.raises(ValueError):
        observation_from_scores(frame.iloc[::-1], scores, plan)


def _obs(ids, point, draws):
    return WObservation(ids, point, draws, "a" * 64)


def test_pair_covariance_is_retained_and_mapping_order_is_irrelevant():
    seeds = tuple(range(8))
    base = np.linspace(0.2, 0.7, 8)
    a = {k: _obs(("p",), x, np.full(1000, x)) for k, x in enumerate(base)}
    b = {k: _obs(("p",), base[k] + 0.1, np.full(1000, base[k] + 0.1)) for k in reversed(seeds)}
    result = contrast(b, a, seeds=seeds, n_bootstrap=1000, alpha=0.05)
    assert result["point"] == pytest.approx(0.1)
    assert result["seed_mean_variance"] < 1e-30
    assert result["half_width"] < 1e-14
    # An independent-arm calculation would invent large uncertainty in this control.
    assert np.var(base, ddof=1) / 8 > 0.003


def test_interval_matches_analytic_paired_t_when_item_variance_is_zero():
    seeds = tuple(range(8))
    d = np.asarray([-0.04, -0.03, -0.01, 0, 0.01, 0.02, 0.03, 0.04])
    a = {k: _obs(("p",), 0.5, np.full(1000, 0.5)) for k in seeds}
    b = {k: _obs(("p",), 0.5 + d[k], np.full(1000, 0.5 + d[k])) for k in seeds}
    r = contrast(b, a, seeds=seeds, n_bootstrap=1000, alpha=0.05)
    expected = t.ppf(0.975, 7) * np.std(d, ddof=1) / np.sqrt(8)
    assert r["half_width"] == pytest.approx(expected)
    assert r["df"] == pytest.approx(7)


def test_common_item_perturbation_cancels_and_item_only_limit_is_normal():
    from scipy.stats import norm

    seeds = tuple(range(8))
    noise = np.linspace(-0.01, 0.01, 1000)
    a = {k: _obs(("p",), 0.5, 0.5 + noise) for k in seeds}
    b = {k: _obs(("p",), 0.6, 0.6 + 2 * noise) for k in seeds}
    r = contrast(b, a, seeds=seeds, n_bootstrap=1000, alpha=0.05)
    assert r["half_width"] == pytest.approx(norm.ppf(0.975) * np.std(noise, ddof=1))
    assert r["item_variance"] == pytest.approx(np.var(noise, ddof=1))


def test_mismatched_seeds_pairs_or_draws_fail_closed():
    obs = _obs(("p",), 0.5, np.full(1000, 0.5))
    a = dict.fromkeys(range(8), obs)
    for b in (
        {k: obs for k in range(7)},
        {**a, 0: _obs(("q",), 0.5, np.full(1000, 0.5))},
        {**a, 0: _obs(("p",), 0.5, np.full(999, 0.5))},
    ):
        with pytest.raises(ValueError):
            contrast(a, b, seeds=range(8), n_bootstrap=1000, alpha=0.05)


def test_changed_item_draw_plan_and_mutable_inputs_cannot_silently_change_inference():
    values = np.full(1000, 0.5)
    fixed = WObservation(("p",), 0.5, values, "a" * 64)
    values[:] = 1
    assert np.all(fixed.draws == 0.5)
    with pytest.raises(ValueError):
        fixed.draws[0] = 1
    other = WObservation(("p",), 0.5, values, "b" * 64)
    with pytest.raises(ValueError):
        contrast(
            dict.fromkeys(range(8), fixed),
            dict.fromkeys(range(8), other),
            seeds=range(8),
            n_bootstrap=1000,
            alpha=0.05,
        )


def _rule(
    point,
    interval,
    *,
    open_interval=(-0.08, -0.04),
    blocked_interval=(-0.08, -0.04),
    technical=True,
    capability="clear",
):
    return decision(
        {"point": point, "interval": interval},
        {"interval": open_interval},
        {"interval": blocked_interval},
        material=0.03,
        max_half_width=0.025,
        technical_ok=technical,
        capability=capability,
    )["branch"]


def test_all_interpretation_and_stop_branches_are_reachable():
    assert _rule(0.04, (0.02, 0.06)) == "path-contribution"
    assert _rule(0, (-0.02, 0.02)) == "response-sufficiency-at-scale"
    assert _rule(-0.04, (-0.06, -0.02)) == "blocking-strengthens"
    assert _rule(0.02, (0.01, 0.04), blocked_interval=(-0.01, 0.01)) == "inconclusive"
    assert _rule(0.04, (0.001, 0.079)) == "precision-inconclusive"
    assert _rule(0.04, (0.02, 0.06), open_interval=(-0.01, 0.01)) == "inconclusive"
    assert _rule(-0.04, (-0.06, -0.02), open_interval=(0.01, 0.03)) == "inconclusive"
    assert _rule(0.04, (0.02, 0.06), technical=False) == "technical-stop"
    assert _rule(0.04, (0.02, 0.06), capability="held") == "capability-held"
    assert _rule(0.04, (0.02, 0.06), capability="broken") == "procedure-damaged"


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -0.1, 1.1])
def test_nonfinite_or_out_of_range_w_rejected(bad):
    with pytest.raises(ValueError):
        _obs(("p",), bad, np.full(1000, 0.5))
