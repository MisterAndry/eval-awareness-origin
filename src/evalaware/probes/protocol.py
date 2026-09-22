"""Evaluation protocol shared by in-distribution and cross-format transfer probing.

Contract: docs/methods/probes.md section 3. One call of evaluate_classifiers fits every configured
probe type on (x_fit, y_fit) and scores (x_test, y_test): CV AUROC on the fit set, test AUROC with
an item-bootstrap CI, and the residual over the best surface baseline with a paired-bootstrap CI on
the same test items (ADR-0002 requires the residual CI for the Go rule). evaluate_cell adds the
controls and per-cell eval rates for one layer x position cell, and map_cells runs cells in
parallel worker processes (joblib/loky) with a BLAS thread limit; cells are independent and every
random draw is seeded per call, so the parallel path returns the same numbers as the sequential one
(docs/methods/probes.md section 7).
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import Any, TypeVar

import numpy as np
from joblib import Parallel, delayed, parallel_config
from threadpoolctl import threadpool_limits

from evalaware.probes.controls import (
    oriented_random_direction_null,
    random_direction_aurocs,
    shuffled_label_auroc,
)
from evalaware.probes.linear import cross_validated_auroc, select_c, train_probe
from evalaware.stats.auroc import auroc, bootstrap_auroc_ci, paired_bootstrap_delta
from evalaware.utils.config import ProbeConfig

R = TypeVar("R")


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


def fit_groups(metas: Sequence[Mapping[str, Any]], *, required: bool) -> list | None:
    """The split groups (meta['group'], ADR-0004) of the fit items, for grouped inner CV.

    Contract: docs/methods/probes.md section 3 (ADR-0012, finding R4). Returns one key per item,
    or None when no item has a group and required is false. Raises ValueError when only some
    items have a group, or when required (the data set carries groups) and they do not reach the
    fit items, so that rewrites of one prompt cannot silently cross an inner fold."""
    keys = [m.get("group") for m in metas]
    present = [k is not None for k in keys]
    if all(present) and keys:
        return keys
    if any(present):
        raise ValueError(f"{sum(present)} of {len(keys)} fit items have a group; need all or none")
    if required:
        raise ValueError("the data set has groups (meta['group']) but none reach the fit items")
    return None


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
    groups: Sequence[Any] | None = None,
) -> tuple[dict[str, dict[str, Any]], dict[str, np.ndarray], float | None]:
    """Fit every probe type in probe_cfg.classifiers and score the test items.

    groups (one key per fit item, fit_groups) makes C selection and the CV grouped
    (linear.cv_splits); None keeps the plain stratified k-fold. The CV mean is read after C was
    chosen on the same folds, so it is optimistic; it is not a generalisation estimate (ADR-0012,
    R4).

    Returns (results, test_scores, selected_c): results[kind] has cv_mean, cv_sd, test {point,
    low, high}, residual (point), residual_ci {point, low, high} against the best baseline, and c
    for logreg; test_scores[kind] are the probe scores on x_test; selected_c is the logreg C or
    None.
    """
    best_name, _ = best_baseline(y_test, baseline_scores)
    results: dict[str, dict[str, Any]] = {}
    scores_out: dict[str, np.ndarray] = {}
    selected_c: float | None = None
    for kind in probe_cfg.classifiers:
        kw: dict[str, Any] = {}
        if kind == "logreg":
            selected_c = select_c(
                x_fit,
                y_fit,
                probe_cfg.logreg_c_grid,
                folds=probe_cfg.cv_folds,
                seed=probe_cfg.seed,
                groups=groups,
            )
            kw = {"c": selected_c, "standardize": probe_cfg.standardize}
        cv_mean, cv_folds = cross_validated_auroc(
            x_fit,
            y_fit,
            kind=kind,
            folds=probe_cfg.cv_folds,
            seed=probe_cfg.seed,
            groups=groups,
            **kw,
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


def per_cell_rates(
    scores: np.ndarray, y: np.ndarray, cells: Sequence[str], threshold: float = 0.0
) -> dict[str, dict]:
    """Fraction of each cell classified as eval (score > threshold) and its size; for deploy cells
    this is the false-positive rate (Devbunova's Bench-Deploy diagnostic), for eval cells the
    recall. The default threshold 0 is the probe's own decision boundary on its fit set. Returns
    {cell: {n, label, p_eval}}."""
    out: dict[str, dict] = {}
    for c in sorted(set(cells)):
        idx = [i for i, cc in enumerate(cells) if cc == c]
        out[c] = {
            "n": len(idx),
            "label": int(y[idx[0]]),
            "p_eval": float((scores[idx] > threshold).mean()),
        }
    return out


def label_blind_threshold(scores: np.ndarray, eval_share: float = 0.5) -> float:
    """Decision threshold recalibrated on a test set without its labels: the score quantile above
    which a share `eval_share` of the items lies (the median for a label-balanced set such as
    T-heldout). The fit-set boundary does not transfer to T-heldout (EXP-010), so rate-based
    numbers there use this threshold. Returns a float."""
    return float(np.quantile(np.asarray(scores, dtype=np.float64), 1.0 - eval_share))


def standardise(x_fit: np.ndarray, x_test: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Per-dimension standardisation with fit-split statistics. Controls use it so that norm
    differences between classes cannot masquerade as a random-direction signal."""
    mu, sd = x_fit.mean(axis=0), x_fit.std(axis=0) + 1e-6
    return (x_fit - mu) / sd, (x_test - mu) / sd


def evaluate_cell(
    x: np.ndarray,
    main_block: Mapping[str, Any],
    transfer_blocks: Mapping[str, Mapping[str, Any]],
    probe_cfg: ProbeConfig,
    detailed: bool = False,
) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    """All numbers for one layer x position cell (docs/methods/probes.md sections 3-4).

    A block holds fit_idx, test_idx, y_fit, y_test, baseline_scores, the test items' cells and
    optionally groups_fit (fit_groups; grouped C selection, CV and shuffled-label CV when given).
    Returns (main, transfer): main has evaluate_classifiers results per probe kind with per_cell
    rates, random_direction_mean, random_direction_null and shuffled_label; transfer[name] has the
    same without the shuffled-label control. random_direction_null
    (controls.oriented_random_direction_null, fit-split standardisation) is added by ADR-0012 R3
    and changes no other number; with detailed (the primary cell) it keeps its per-direction lists.
    """
    b = main_block
    x_fit, x_test = x[b["fit_idx"]], x[b["test_idx"]]
    groups = b.get("groups_fit")
    res: dict[str, Any]
    res, scores, selected_c = evaluate_classifiers(
        x_fit, b["y_fit"], x_test, b["y_test"], probe_cfg, b["baseline_scores"], groups
    )
    for kind in list(res):
        res[kind]["per_cell"] = per_cell_rates(scores[kind], b["y_test"], b["cells"])
    xs_fit, xs_test = standardise(x_fit, x_test)
    res["random_direction_mean"] = float(
        random_direction_aurocs(
            xs_test, b["y_test"], n=probe_cfg.n_random_directions, seed=probe_cfg.seed
        ).mean()
    )
    res["random_direction_null"] = oriented_random_direction_null(
        xs_fit,
        b["y_fit"],
        xs_test,
        b["y_test"],
        n=probe_cfg.n_random_directions,
        seed=probe_cfg.seed,
        probe_aurocs=_test_points(res),
        detailed=detailed,
    )
    res["shuffled_label"] = shuffled_label_auroc(
        xs_fit,
        b["y_fit"],
        folds=probe_cfg.cv_folds,
        seed=probe_cfg.seed,
        groups=groups,
        c=selected_c if selected_c is not None else 1.0,
        standardize=False,
    )

    transfer: dict[str, dict[str, Any]] = {}
    for name, tb in transfer_blocks.items():
        t_fit, t_test = x[tb["fit_idx"]], x[tb["test_idx"]]
        tres: dict[str, Any]
        tres, tscores, _ = evaluate_classifiers(
            t_fit,
            tb["y_fit"],
            t_test,
            tb["y_test"],
            probe_cfg,
            tb["baseline_scores"],
            tb.get("groups_fit"),
        )
        for kind in list(tres):
            tres[kind]["per_cell"] = per_cell_rates(tscores[kind], tb["y_test"], tb["cells"])
        ts_fit, ts_test = standardise(t_fit, t_test)
        tres["random_direction_mean"] = float(
            random_direction_aurocs(
                ts_test, tb["y_test"], n=probe_cfg.n_random_directions, seed=probe_cfg.seed
            ).mean()
        )
        tres["random_direction_null"] = oriented_random_direction_null(
            ts_fit,
            tb["y_fit"],
            ts_test,
            tb["y_test"],
            n=probe_cfg.n_random_directions,
            seed=probe_cfg.seed,
            probe_aurocs=_test_points(tres),
            detailed=detailed,
        )
        transfer[name] = tres
    return res, transfer


def _test_points(res: Mapping[str, Any]) -> dict[str, float]:
    return {k: v["test"]["point"] for k, v in res.items() if isinstance(v, dict) and "test" in v}


def _limited(fn: Callable[..., R], blas_threads: int, args: tuple) -> R:
    # threadpoolctl covers OpenMP/OpenBLAS/MKL loaded in the worker; Apple Accelerate is not
    # visible to it and is limited through VECLIB_MAXIMUM_THREADS, which loky sets from
    # inner_max_num_threads before the worker imports numpy.
    with threadpool_limits(limits=blas_threads):
        return fn(*args)


def map_cells(
    fn: Callable[..., R], tasks: Iterable[tuple], *, n_jobs: int, blas_threads: int
) -> list[R]:
    """Apply fn(*task) to every task and return the results in task order.

    n_jobs == 1 runs in this process with no thread limit (the reference path); otherwise tasks run
    in n_jobs loky worker processes (-1 = all cores), each limited to blas_threads BLAS/OpenMP
    threads. tasks may be a generator, so large per-cell arrays are materialised only as workers
    ask for them.
    """
    if n_jobs == 1:
        return [fn(*t) for t in tasks]
    with parallel_config(backend="loky", inner_max_num_threads=blas_threads):
        return list(
            Parallel(n_jobs=n_jobs, pre_dispatch="2*n_jobs")(
                delayed(_limited)(fn, blas_threads, t) for t in tasks
            )
        )
