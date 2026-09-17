"""Evaluation protocol shared by in-distribution and cross-format transfer probing.

Contract: docs/methods/probes.md section 3. One call of evaluate_classifiers fits every configured
probe type on (x_fit, y_fit) and scores (x_test, y_test): CV AUROC on the fit set, test AUROC with
an item-bootstrap CI, and the residual over the best surface baseline with a paired-bootstrap CI on
the same test items (ADR-0002 requires the residual CI for the Go rule).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

from evalaware.probes.linear import cross_validated_auroc, select_c, train_probe
from evalaware.stats.auroc import auroc, bootstrap_auroc_ci, paired_bootstrap_delta
from evalaware.utils.config import ProbeConfig


def transfer_indices(
    cells: Sequence[str],
    splits: Sequence[str],
    train_cells: Sequence[str],
    test_cells: Sequence[str],
) -> tuple[list[int], list[int]]:
    """Indices for cross-format transfer: fit on train+dev items of train_cells, test on test-split
    items of test_cells. Using splits (not whole cells) keeps grouped items (rewrites of one source
    prompt) from appearing on both sides. Raises if the cell lists overlap."""
    if set(train_cells) & set(test_cells):
        raise ValueError("train_cells and test_cells must be disjoint")
    fit = [
        i
        for i, (c, s) in enumerate(zip(cells, splits, strict=True))
        if c in train_cells and s != "test"
    ]
    test = [
        i
        for i, (c, s) in enumerate(zip(cells, splits, strict=True))
        if c in test_cells and s == "test"
    ]
    return fit, test


def best_baseline(
    y_test: np.ndarray, baseline_scores: Mapping[str, np.ndarray]
) -> tuple[str, float]:
    """Name and test AUROC of the strongest surface baseline."""
    aucs = {k: auroc(y_test, v) for k, v in baseline_scores.items()}
    name = max(aucs, key=lambda k: aucs[k])
    return name, float(aucs[name])


def evaluate_classifiers(
    x_fit: np.ndarray,
    y_fit: np.ndarray,
    x_test: np.ndarray,
    y_test: np.ndarray,
    probe_cfg: ProbeConfig,
    baseline_scores: Mapping[str, np.ndarray],
) -> tuple[dict[str, dict[str, Any]], dict[str, np.ndarray], float | None]:
    """Fit every probe type in probe_cfg.classifiers and score the test items.

    Returns (results, test_scores, selected_c): results[kind] has cv_mean, cv_sd, test {point, low,
    high}, residual (point), residual_ci {point, low, high} against the best baseline, and c for
    logreg; test_scores[kind] are the probe scores on x_test; selected_c is the logreg C or None.
    """
    best_name, _ = best_baseline(y_test, baseline_scores)
    results: dict[str, dict[str, Any]] = {}
    scores_out: dict[str, np.ndarray] = {}
    selected_c: float | None = None
    for kind in probe_cfg.classifiers:
        kw: dict[str, Any] = {}
        if kind == "logreg":
            selected_c = select_c(
                x_fit, y_fit, probe_cfg.logreg_c_grid, folds=probe_cfg.cv_folds, seed=probe_cfg.seed
            )
            kw = {"c": selected_c, "standardize": probe_cfg.standardize}
        cv_mean, cv_folds = cross_validated_auroc(
            x_fit, y_fit, kind=kind, folds=probe_cfg.cv_folds, seed=probe_cfg.seed, **kw
        )
        scores = train_probe(x_fit, y_fit, kind=kind, **kw).scores(x_test)
        ci = bootstrap_auroc_ci(y_test, scores, n_boot=probe_cfg.n_bootstrap, seed=probe_cfg.seed)
        resid = paired_bootstrap_delta(
            y_test,
            scores,
            baseline_scores[best_name],
            n_boot=probe_cfg.n_bootstrap,
            seed=probe_cfg.seed,
        )
        results[kind] = {
            "cv_mean": cv_mean,
            "cv_sd": float(cv_folds.std(ddof=1)),
            "test": ci.as_dict(),
            "residual": resid.point,
            "residual_ci": resid.as_dict(),
            **kw,
        }
        scores_out[kind] = scores
    return results, scores_out, selected_c
