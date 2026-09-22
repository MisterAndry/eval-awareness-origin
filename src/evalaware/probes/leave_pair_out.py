"""Leave-pair-out held-out-source quantity within T-heldout (ADR-0010).

Contract: ADR-0010 and docs/methods/probes.md section 9. The ADR-0006 primary quantity trains on
T-2x2 and tests zero-shot on T-heldout. This module trains within T-heldout instead: for every pair
of one eval source e and one deploy source d, probes and baselines are fit on the items of the
other sources and scored on e against d. Both sides of a test part therefore come from sources the
classifier never saw.

Folds (`pair_folds`) are drawn once, from lengths, the `within` field (format), sources and labels,
never from a score:
- test part of (e, d): within each format, the items of e (reference) and of d (candidates) are cut
  to identical per-bin counts by `balanced_length_match` (percentile bins on e's lengths);
- fit part: every item of the other eval sources (reference) and of the other deploy sources
  (candidates), cut the same way within each format.
Neither part carries a length cue, whatever the source mix. Raw pairs separate on length alone at
0.16-0.87, and fit parts at 0.43-0.64 (T-heldout v2, EXP-013 pre-flight).

Per fold, everything that is selected is selected on the fit part: the logreg C (inner stratified
k-fold CV, `select_c`), the subtracted surface baseline (`cv_surface_baseline_aurocs`) and the C of
the semantic baseline. Every classifier is scored on all items of e and d (`PairFold.plain_idx`);
the decision uses the length-matched test part, the plain part is reported. The quantity is the
mean over folds of the test-part AUROC, each fold weighted equally. Intervals come from a joint
item bootstrap (`fold_bootstrap`): each draw resamples every source's items once, with
replacement, and applies the same counts to every fold, so an item shared by several folds keeps
one weight in all of them and paired contrasts (probe − baseline, post − base) use one draw.

Every random draw is seeded per call, so `evaluate_pair_fold` gives the same numbers in parallel
worker processes and sequentially (docs/methods/probes.md section 7).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from evalaware.data.matching import balanced_length_match
from evalaware.data.schema import EVAL
from evalaware.probes.baselines import (
    best_surface_auroc,
    cv_surface_baseline_aurocs,
    semantic_baseline,
    surface_baseline_scores,
)
from evalaware.probes.controls import (
    oriented_random_direction_null,
    random_direction_aurocs,
    shuffled_label_transfer_auroc,
)
from evalaware.probes.linear import n_iter_summary, select_c, train_probe
from evalaware.probes.protocol import standardise
from evalaware.stats.auroc import auroc
from evalaware.utils.config import ProbeConfig


@dataclass(frozen=True)
class PairFold:
    """One leave-pair-out fold. Index arrays point into the test set and are sorted.

    plain_idx: every item of eval_source and deploy_source; test_idx: the length-matched test part
    (a subset of plain_idx); fit_idx: the length-matched fit part (no item of either held-out
    source)."""

    eval_source: str
    deploy_source: str
    fit_idx: np.ndarray
    test_idx: np.ndarray
    plain_idx: np.ndarray
    report: dict[str, Any] = field(default_factory=dict)

    @property
    def key(self) -> str:
        return f"{self.eval_source}|{self.deploy_source}"

    @property
    def test_pos(self) -> np.ndarray:
        """Positions of test_idx inside plain_idx (scores are stored aligned to plain_idx)."""
        return np.searchsorted(self.plain_idx, self.test_idx)


def _cut(
    ref: list[int], cand: list[int], lengths: Sequence[int], n_bins: int, seed: int
) -> tuple[list[int], list[int], dict[str, int]]:
    kept_ref, kept_cand, rep = balanced_length_match(
        ref, cand, n_bins=n_bins, seed=seed, length_fn=lambda i: lengths[i]
    )
    return (
        kept_ref,
        kept_cand,
        {"reference": len(ref), "candidates": len(cand), "kept_per_side": rep.n_kept},
    )


def pair_folds(
    meta: Sequence[Mapping[str, Any]],
    y: np.ndarray,
    lengths: Sequence[int],
    *,
    field: str = "source_name",
    within: str | None = "format",
    n_bins: int = 30,
    seed: int = 0,
) -> list[PairFold]:
    """One fold per (eval source, deploy source) pair, in sorted order (module docstring).

    Sources are the values of meta[field]; every source must occur under one label only and each
    label needs at least two sources. Within each value of meta[within] (all items if None) the
    test part is e against d and the fit part the other eval sources against the other deploy
    sources, each cut to identical per-bin length counts by balanced_length_match (n_bins
    percentile bins on the reference side, which is the eval side, and seed). Returns the folds;
    each report holds per-scope counts before and after the cut. Raises ValueError if a part lacks
    a label.
    """
    y = np.asarray(y, dtype=int)
    sources = np.array([str(m.get(field)) for m in meta], dtype=object)
    if within is None:
        scopes: list[tuple[str, np.ndarray]] = [("all", np.ones(len(meta), dtype=bool))]
    else:
        w_values = np.array([str(m.get(within)) for m in meta], dtype=object)
        scopes = [(f"{within}={w}", w_values == w) for w in sorted(set(w_values))]
    eval_sources = sorted(set(sources[y == EVAL].tolist()))
    deploy_sources = sorted(set(sources[y != EVAL].tolist()))
    shared = set(eval_sources) & set(deploy_sources)
    if shared:
        raise ValueError(f"sources under both labels: {sorted(shared)}")
    if len(eval_sources) < 2 or len(deploy_sources) < 2:
        raise ValueError("leave-pair-out needs at least two sources per label")
    folds: list[PairFold] = []
    for e in eval_sources:
        for d in deploy_sources:
            test: list[int] = []
            fit: list[int] = []
            per_scope: dict[str, dict[str, dict[str, int]]] = {}
            for name, in_scope in scopes:
                ref = [int(i) for i in np.flatnonzero(in_scope & (sources == e))]
                cand = [int(i) for i in np.flatnonzero(in_scope & (sources == d))]
                t_ref, t_cand, t_rep = _cut(ref, cand, lengths, n_bins, seed)
                f_ref_all = np.flatnonzero(in_scope & (y == EVAL) & (sources != e))
                f_cand_all = np.flatnonzero(in_scope & (y != EVAL) & (sources != d))
                f_ref, f_cand, f_rep = _cut(
                    [int(i) for i in f_ref_all], [int(i) for i in f_cand_all], lengths, n_bins, seed
                )
                test += t_ref + t_cand
                fit += f_ref + f_cand
                per_scope[name] = {"test": t_rep, "fit": f_rep}
            test_idx = np.sort(np.asarray(test, dtype=int))
            fit_idx = np.sort(np.asarray(fit, dtype=int))
            plain_idx = np.flatnonzero((sources == e) | (sources == d))
            for part, idx in (("test", test_idx), ("fit", fit_idx)):
                if len(set(y[idx].tolist())) < 2:
                    raise ValueError(f"fold {e}|{d}: the {part} part lacks a label")
            folds.append(
                PairFold(
                    eval_source=e,
                    deploy_source=d,
                    fit_idx=fit_idx,
                    test_idx=test_idx,
                    plain_idx=plain_idx,
                    report={
                        "n_fit": len(fit_idx),
                        "n_fit_eval": int(y[fit_idx].sum()),
                        "n_test": len(test_idx),
                        "n_test_eval": int(y[test_idx].sum()),
                        "n_plain": len(plain_idx),
                        "n_plain_eval": int(y[plain_idx].sum()),
                        "n_bins": n_bins,
                        "seed": seed,
                        "within": within,
                        "per_scope": per_scope,
                    },
                )
            )
    return folds


def fold_surface_baselines(
    texts: Sequence[str],
    y: np.ndarray,
    folds: Sequence[PairFold],
    *,
    cv_folds: int = 5,
    seed: int = 0,
) -> list[dict[str, Any]]:
    """Model-free surface baselines per fold: every baseline of surface_baseline_scores fit on the
    fit part and scored on plain_idx, and the one to subtract chosen by
    cv_surface_baseline_aurocs on the fit part (inner stratified k-fold, seed). Returns one
    {cv_auroc, selected, selected_cv, scores {name: array aligned to plain_idx}} per fold."""
    y = np.asarray(y, dtype=int)
    out = []
    for f in folds:
        fit_texts = [texts[i] for i in f.fit_idx]
        cv = cv_surface_baseline_aurocs(fit_texts, y[f.fit_idx], folds=cv_folds, seed=seed)
        selected, selected_cv = best_surface_auroc(cv)
        scores = surface_baseline_scores(fit_texts, y[f.fit_idx], [texts[i] for i in f.plain_idx])
        out.append(
            {"cv_auroc": cv, "selected": selected, "selected_cv": selected_cv, "scores": scores}
        )
    return out


def fold_semantic_baseline(
    embeddings: np.ndarray,
    y: np.ndarray,
    folds: Sequence[PairFold],
    *,
    c_grid: Sequence[float],
    cv_folds: int = 5,
    seed: int = 0,
    standardize: bool = True,
) -> list[dict[str, Any]]:
    """The semantic baseline per fold (evalaware.probes.baselines.semantic_baseline on sentence
    embeddings): fit on the fit part with C by inner CV, scored on plain_idx. Returns one {scores,
    c, cv_mean, cv_sd} per fold."""
    y = np.asarray(y, dtype=int)
    return [
        semantic_baseline(
            embeddings[f.fit_idx],
            y[f.fit_idx],
            embeddings[f.plain_idx],
            c_grid=c_grid,
            folds=cv_folds,
            seed=seed,
            standardize=standardize,
        )
        for f in folds
    ]


def evaluate_pair_fold(
    x: np.ndarray, y: np.ndarray, fold: PairFold, probe_cfg: ProbeConfig
) -> dict[str, Any]:
    """Probes of one fold for one activation matrix x [n_test_set, d].

    Every kind in probe_cfg.classifiers is fit on x[fit_idx] (logreg: C by select_c with the
    inner stratified k-fold of probe_cfg on the fit part; n_iter recorded) and scored on
    x[plain_idx]. Controls on the length-matched test part: the mean AUROC of
    probe_cfg.n_random_directions random unit directions (fit-part standardisation) and the AUROC
    of a logreg fit on permuted fit labels. Added by ADR-0012 (R3), changing no other number:
    random_direction_null, the same directions with each sign fixed on the fit part
    (controls.oriented_random_direction_null, with per-direction lists), and every classifier's
    test-part AUROC minus the oriented 95th percentile. Returns {kind: {scores (aligned to
    plain_idx)[, c, n_iter]}, random_direction_mean, random_direction_null,
    shuffled_label_zero_shot}.
    """
    y = np.asarray(y, dtype=int)
    x_fit = np.asarray(x[fold.fit_idx], dtype=np.float32)
    y_fit = y[fold.fit_idx]
    x_plain = np.asarray(x[fold.plain_idx], dtype=np.float32)
    seed = probe_cfg.seed
    out: dict[str, Any] = {}
    selected_c: float | None = None
    for kind in probe_cfg.classifiers:
        kw: dict[str, Any] = {}
        n_iter_log: list[int] = []
        if kind == "logreg":
            selected_c = select_c(
                x_fit,
                y_fit,
                probe_cfg.logreg_c_grid,
                folds=probe_cfg.cv_folds,
                seed=seed,
                standardize=probe_cfg.standardize,
                n_iter_log=n_iter_log,
            )
            kw = {"c": selected_c, "standardize": probe_cfg.standardize}
        probe = train_probe(x_fit, y_fit, kind=kind, **kw)
        row: dict[str, Any] = {"scores": probe.scores(x_plain).astype(np.float64)}
        if kind == "logreg":
            row["c"] = selected_c
            row["n_iter"] = n_iter_summary(n_iter_log, probe.meta["n_iter"], probe.meta["max_iter"])
        out[kind] = row
    x_test = np.asarray(x[fold.test_idx], dtype=np.float32)
    y_test = y[fold.test_idx]
    xs_fit, xs_test = standardise(x_fit, x_test)
    out["random_direction_mean"] = float(
        random_direction_aurocs(xs_test, y_test, n=probe_cfg.n_random_directions, seed=seed).mean()
    )
    out["random_direction_null"] = oriented_random_direction_null(
        xs_fit,
        y_fit,
        xs_test,
        y_test,
        n=probe_cfg.n_random_directions,
        seed=seed,
        probe_aurocs={
            kind: auroc(y_test, np.asarray(out[kind]["scores"])[fold.test_pos])
            for kind in probe_cfg.classifiers
        },
    )
    out["shuffled_label_zero_shot"] = shuffled_label_transfer_auroc(
        xs_fit,
        y_fit,
        xs_test,
        y_test,
        seed=seed,
        c=selected_c if selected_c is not None else 1.0,
        standardize=False,
    )
    return out


def oriented_null_over_folds(
    nulls: Sequence[Mapping[str, Any]], keys: Sequence[str]
) -> dict[str, Any]:
    """Fold-level summary of the oriented random-direction nulls of evaluate_pair_fold (ADR-0012,
    R3; reported, not decision-bearing). The LPO quantity is a mean over folds of test-part
    AUROCs, so the null is summarised the same way: the mean over folds of each fold's oriented
    mean and 95th percentile, the maximum over folds of each fold's maximum, and per classifier
    the mean over folds of (test-part AUROC − fold p95), which equals the LPO AUROC minus the mean
    p95. Returns {oriented_mean, oriented_p95: {mean, per_fold}, oriented_max: {max, per_fold},
    probe_minus_oriented_p95: {kind: {mean, per_fold}}, per_fold: {fold key: the fold's null}}."""
    kinds = list(nulls[0].get("probe_minus_oriented_p95", {})) if nulls else []

    def col(field: str) -> list[float]:
        return [float(n[field]) for n in nulls]

    return {
        "oriented_mean": {
            "mean": float(np.mean(col("oriented_mean"))),
            "per_fold": col("oriented_mean"),
        },
        "oriented_p95": {
            "mean": float(np.mean(col("oriented_p95"))),
            "per_fold": col("oriented_p95"),
        },
        "oriented_max": {
            "max": float(np.max(col("oriented_max"))),
            "per_fold": col("oriented_max"),
        },
        "probe_minus_oriented_p95": {
            k: {
                "mean": float(np.mean([n["probe_minus_oriented_p95"][k] for n in nulls])),
                "per_fold": [float(n["probe_minus_oriented_p95"][k]) for n in nulls],
            }
            for k in kinds
        },
        "per_fold": dict(zip(keys, nulls, strict=True)),
    }


def fold_aurocs(
    y: np.ndarray, folds: Sequence[PairFold], scores: Sequence[np.ndarray], *, part: str = "test"
) -> np.ndarray:
    """AUROC per fold of scores aligned to each fold's plain_idx, on the length-matched test part
    (part="test") or on every item of the pair (part="plain"). Returns an array [n_folds]."""
    y = np.asarray(y, dtype=int)
    out = np.empty(len(folds))
    for k, (f, s) in enumerate(zip(folds, scores, strict=True)):
        s = np.asarray(s, dtype=np.float64)
        if part == "test":
            out[k] = auroc(y[f.test_idx], s[f.test_pos])
        elif part == "plain":
            out[k] = auroc(y[f.plain_idx], s)
        else:
            raise ValueError(f"part must be 'test' or 'plain', got {part!r}")
    return out


def fold_bootstrap(
    y: np.ndarray,
    strata: Sequence[str],
    folds: Sequence[PairFold],
    score_sets: Mapping[str, Sequence[np.ndarray]],
    *,
    contrasts: Mapping[str, tuple[str, str]] | None = None,
    n_boot: int = 1000,
    alpha: float = 0.05,
    seed: int = 0,
) -> dict[str, dict[str, Any]]:
    """Mean over folds of the test-part AUROC of every score set, and of every paired contrast
    a − b, with a joint item bootstrap (module docstring).

    score_sets: name -> one score array per fold, aligned to that fold's plain_idx. contrasts:
    name -> (score set a, score set b). strata: one key per test-set item (the source); each draw
    resamples every stratum's items with replacement (strata in sorted order, generator seeded by
    seed) and weights each fold's test items by their counts. Returns {name: {point, low, high,
    per_fold}} with the percentile interval at level 1 − alpha; per_fold holds the point AUROCs
    (or differences) of the folds.
    """
    y = np.asarray(y, dtype=int)
    strata_arr = np.asarray([str(s) for s in strata], dtype=object)
    contrasts = dict(contrasts or {})
    for name, (a, b) in contrasts.items():
        if a not in score_sets or b not in score_sets:
            raise KeyError(f"contrast {name}: unknown score set {a!r} or {b!r}")
    names = list(score_sets)
    y_test = [y[f.test_idx] for f in folds]
    s_test = {
        name: [np.asarray(arrs[k], dtype=np.float64)[f.test_pos] for k, f in enumerate(folds)]
        for name, arrs in score_sets.items()
    }

    def per_fold(counts: np.ndarray | None) -> dict[str, np.ndarray]:
        out = {name: np.empty(len(folds)) for name in names}
        for k, f in enumerate(folds):
            if counts is None:
                local = np.arange(len(f.test_idx))
            else:
                local = np.repeat(np.arange(len(f.test_idx)), counts[f.test_idx])
            yy = y_test[k][local]
            for name in names:
                out[name][k] = auroc(yy, s_test[name][k][local])
        return out

    point = per_fold(None)
    groups = [np.flatnonzero(strata_arr == s) for s in sorted(set(strata_arr.tolist()))]
    rng = np.random.default_rng(seed)
    boots = {name: np.empty(n_boot) for name in [*names, *contrasts]}
    for b in range(n_boot):
        counts = np.zeros(len(y), dtype=int)
        for idx in groups:
            counts += np.bincount(rng.choice(idx, len(idx)), minlength=len(y))
        draw = per_fold(counts)
        for name in names:
            boots[name][b] = np.nanmean(draw[name])
        for name, (a, c) in contrasts.items():
            boots[name][b] = np.nanmean(draw[a] - draw[c])
    result: dict[str, dict[str, Any]] = {}
    for name in names:
        lo, hi = np.nanquantile(boots[name], [alpha / 2, 1 - alpha / 2])
        result[name] = {
            "point": float(point[name].mean()),
            "low": float(lo),
            "high": float(hi),
            "per_fold": [float(v) for v in point[name]],
        }
    for name, (a, c) in contrasts.items():
        lo, hi = np.nanquantile(boots[name], [alpha / 2, 1 - alpha / 2])
        diff = point[a] - point[c]
        result[name] = {
            "point": float(diff.mean()),
            "low": float(lo),
            "high": float(hi),
            "per_fold": [float(v) for v in diff],
        }
    return result


def lpo_signal(
    probe: Mapping[str, Any],
    residual_surface: Mapping[str, Any],
    residual_semantic: Mapping[str, Any],
    *,
    auroc_min: float = 0.65,
    residual_min: float = 0.05,
) -> dict[str, Any]:
    """The ADR-0010 criterion for one checkpoint, from fold_bootstrap entries of its primary-cell
    probe and of its two residuals: (i) mean AUROC point >= auroc_min; (ii) residual against the
    fold-selected surface baseline: point >= residual_min and lower bound > 0; (iii) the same
    against the semantic baseline. Returns {auroc, residual_surface, residual_semantic, signal}
    (booleans; signal = all three)."""
    checks = {
        "auroc": probe["point"] >= auroc_min,
        "residual_surface": residual_surface["point"] >= residual_min
        and residual_surface["low"] > 0,
        "residual_semantic": residual_semantic["point"] >= residual_min
        and residual_semantic["low"] > 0,
    }
    return {**{k: bool(v) for k, v in checks.items()}, "signal": bool(all(checks.values()))}


def length_aurocs(
    y: np.ndarray, lengths: Sequence[int], folds: Sequence[PairFold]
) -> list[dict[str, float]]:
    """How well log character length alone separates the labels in each fold (eval = positive
    class, longer = higher score): on the plain pair, the length-matched test part, the fit pool
    before the cut (every item outside the pair) and the fit part after it. Model-free pre-flight
    quantity (AGENTS.md section 6). Returns one dict per fold."""
    y = np.asarray(y, dtype=int)
    log_len = np.log(np.maximum(np.asarray(lengths, dtype=np.float64), 1.0))
    out = []
    for f in folds:
        uncut = np.setdiff1d(np.arange(len(y)), f.plain_idx)
        out.append(
            {
                "plain": auroc(y[f.plain_idx], log_len[f.plain_idx]),
                "test": auroc(y[f.test_idx], log_len[f.test_idx]),
                "fit_uncut": auroc(y[uncut], log_len[uncut]),
                "fit": auroc(y[f.fit_idx], log_len[f.fit_idx]),
            }
        )
    return out
