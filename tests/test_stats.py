from __future__ import annotations

import numpy as np
import pytest
from sklearn.metrics import roc_auc_score

from evalaware.stats.auroc import auroc, bootstrap_auroc_ci, delong_test, paired_bootstrap_delta
from evalaware.stats.multiplicity import bh_fdr
from evalaware.stats.seeds import residual_eval_awareness, summarize_seeds


def test_auroc_matches_sklearn():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 300)
    s = rng.standard_normal(300) + y
    assert auroc(y, s) == pytest.approx(roc_auc_score(y, s))


def test_auroc_ties_and_degenerate():
    assert auroc([1, 0, 1, 0], [1, 1, 1, 1]) == pytest.approx(0.5)
    assert np.isnan(auroc([1, 1], [0.1, 0.2]))


def test_bootstrap_ci_contains_point_and_shrinks_with_n():
    rng = np.random.default_rng(0)
    small_y = rng.integers(0, 2, 60)
    small_s = rng.standard_normal(60) + small_y
    big_y = rng.integers(0, 2, 2000)
    big_s = rng.standard_normal(2000) + big_y
    ci_small = bootstrap_auroc_ci(small_y, small_s, n_boot=300)
    ci_big = bootstrap_auroc_ci(big_y, big_s, n_boot=300)
    assert ci_small.low <= ci_small.point <= ci_small.high
    assert (ci_big.high - ci_big.low) < (ci_small.high - ci_small.low)


def test_paired_delta_zero_for_identical_scores():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 200)
    s = rng.standard_normal(200) + y
    d = paired_bootstrap_delta(y, s, s, n_boot=100)
    assert d.point == 0 and d.low == 0 and d.high == 0


def test_delong_identical_and_different():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 400)
    good = rng.standard_normal(400) + 2 * y
    bad = rng.standard_normal(400)
    same = delong_test(y, good, good)
    assert same.delta == 0 and same.p_value == pytest.approx(1.0)
    diff = delong_test(y, good, bad)
    assert diff.delta > 0.3 and diff.p_value < 1e-6
    assert diff.auc_a == pytest.approx(auroc(y, good))


def test_bh_fdr():
    p = np.array([0.001, 0.01, 0.02, 0.5, 0.9])
    rejected, adjusted = bh_fdr(p, alpha=0.05)
    assert rejected.tolist() == [True, True, True, False, False]
    assert np.all(adjusted >= p) and np.all(np.diff(adjusted[np.argsort(p)]) >= 0)
    r0, a0 = bh_fdr(np.array([]))
    assert r0.size == 0 and a0.size == 0


def test_summarize_seeds():
    s = summarize_seeds([0.70, 0.72, 0.68, 0.71, 0.69])
    assert s.n == 5 and s.mean == pytest.approx(0.70)
    assert s.ci_low < s.mean < s.ci_high
    one = summarize_seeds([0.5])
    assert one.n == 1 and np.isnan(one.sd)
    with pytest.raises(ValueError):
        summarize_seeds([])


def test_residual():
    assert residual_eval_awareness(0.80, {"length": 0.60, "tfidf": 0.70}) == pytest.approx(0.10)
    with pytest.raises(ValueError):
        residual_eval_awareness(0.8, {})
