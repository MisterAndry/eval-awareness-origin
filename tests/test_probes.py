from __future__ import annotations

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
