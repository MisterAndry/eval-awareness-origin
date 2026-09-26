"""Zero-shot cross-set evaluation: fit on set A, test on set B (ADR-0006).

Contract: ADR-0006 ("Primary quantity: held-out-source residual" and the EXP-010 validation rule)
and docs/methods/probes.md section 3 ("Cross-set"). The primary use is A = T-2x2 (all rows), B =
T-heldout. Everything that is selected is selected on A only: the logreg C, the surface baseline
whose AUROC is subtracted (grouped k-fold CV on A, evalaware.probes.baselines) and the C of the
semantic baseline. Nothing is fit, tuned or chosen on B.

Test items are also scored on slices (`slice_indices`: per source, per format, per direction
within format), on re-matched subsets (`rematched_subset`: the paraphrase-only sub-analysis
required by ADR-0006 Known risk 2) and on length-matched source slices (`matched_source_slices`:
each source against other-label partners with its own length histogram within format, the slice
of the per-source trigger as amended by ADR-0008). `build_test_slices` assembles all three from an
experiment config. A slice or subset only restricts which test items are scored; the probes and
baselines are the ones fit on A.

evaluate_cross_set_cell is the unit of work for one layer x position cell, like
evalaware.probes.protocol.evaluate_cell: every random draw is seeded per call, so map_cells gives
the same numbers in parallel and sequentially (docs/methods/probes.md section 7).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

from evalaware.data.matching import balanced_length_match, histogram_length_match
from evalaware.data.schema import EVAL
from evalaware.probes.controls import (
    oriented_random_direction_null,
    random_direction_aurocs,
    shuffled_label_auroc,
    shuffled_label_transfer_auroc,
)
from evalaware.probes.linear import cross_validated_auroc, n_iter_summary, select_c, train_probe
from evalaware.probes.protocol import label_blind_threshold, per_cell_rates, standardise
from evalaware.stats.auroc import auroc, bootstrap_auroc_ci, paired_bootstrap_delta
from evalaware.utils.config import ProbeConfig


def slice_indices(
    meta: Sequence[Mapping[str, Any]], y: np.ndarray, specs: Mapping[str, Mapping[str, str]]
) -> dict[str, np.ndarray]:
    """Test-item indices of every slice defined by specs (name -> {field, optional within}).

    For each value v of meta[field] (within each value w of meta[within] if given): if v occurs
    under both labels, the slice is the items with field == v; if it occurs under one label only
    (a source), the slice is those items plus every item of the other label (with within == w).
    Keys: "field=v" or "within=w/field=v"; slices without both labels are skipped. Returns sorted
    index arrays.
    """
    y = np.asarray(y, dtype=int)
    out: dict[str, np.ndarray] = {}
    for spec in specs.values():
        field, within = spec["field"], spec.get("within")
        values = np.array([str(m.get(field)) for m in meta], dtype=object)
        if within is None:
            scopes: list[tuple[str | None, np.ndarray]] = [(None, np.ones(len(meta), dtype=bool))]
        else:
            w_values = np.array([str(m.get(within)) for m in meta], dtype=object)
            scopes = [(w, w_values == w) for w in sorted(set(w_values))]
        for w, in_scope in scopes:
            for v in sorted(set(values[in_scope])):
                has = in_scope & (values == v)
                labels_v = set(y[has].tolist())
                if len(labels_v) == 2:
                    idx = has
                else:
                    idx = has | (in_scope & (y != labels_v.pop()))
                if len(set(y[idx].tolist())) < 2:
                    continue
                key = f"{field}={v}" if w is None else f"{within}={w}/{field}={v}"
                out[key] = np.flatnonzero(idx)
    return out


def drop_one_slices(
    meta: Sequence[Mapping[str, Any]], y: np.ndarray, specs: Mapping[str, Mapping[str, str]]
) -> dict[str, np.ndarray]:
    """Leave-one-value-out slices (added for EXP-003, reported only): for every spec (name ->
    {field}) and every value v of meta[field], the test items whose field is not v, both labels
    kept, nothing re-matched. Keys "<name>:field=v"; a slice left with one label is skipped. With
    field = source_name this is the whole set without one source, e.g. EXP-006's reviewer check
    of post − base without IFEval. Returns sorted index arrays."""
    y = np.asarray(y, dtype=int)
    out: dict[str, np.ndarray] = {}
    for name, spec in specs.items():
        field = spec["field"]
        values = np.array([str(m.get(field)) for m in meta], dtype=object)
        for v in sorted(set(values)):
            idx = np.flatnonzero(values != v)
            if len(set(y[idx].tolist())) < 2:
                continue
            out[f"{name}:{field}={v}"] = idx
    return out


def rematched_subset(
    meta: Sequence[Mapping[str, Any]],
    y: np.ndarray,
    lengths: Sequence[int],
    *,
    field: str,
    value: str,
    n_bins: int = 30,
    seed: int = 0,
    reference_label: int = EVAL,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Items with meta[field] == value on both labels, re-matched on length.

    The reference label's items with that value are the reference, the other label's items with
    that value the candidates; evalaware.data.matching.balanced_length_match keeps identical
    per-bin counts on both sides (percentile bins on the reference lengths), so length carries no
    label signal inside the subset. Returns (sorted indices, report with n per side before and
    after matching). Raises ValueError if either side is empty.
    """
    y = np.asarray(y, dtype=int)
    has = np.array([str(m.get(field)) == value for m in meta])
    ref = [int(i) for i in np.flatnonzero(has & (y == reference_label))]
    cand = [int(i) for i in np.flatnonzero(has & (y != reference_label))]
    if not ref or not cand:
        raise ValueError(f"{field}={value} is not present under both labels")
    kept_ref, kept_cand, rep = balanced_length_match(
        ref, cand, n_bins=n_bins, seed=seed, length_fn=lambda i: lengths[i]
    )
    idx = np.sort(np.asarray(kept_ref + kept_cand, dtype=int))
    report = {
        "field": field,
        "value": value,
        "n_bins": n_bins,
        "seed": seed,
        "reference_label": int(reference_label),
        "reference_available": len(ref),
        "candidates_available": len(cand),
        "kept_per_label": rep.n_kept,
        "reference_dropped": rep.reference_dropped,
        "candidates_outside_range": rep.candidates_outside_range,
    }
    return idx, report


def matched_source_slices(
    meta: Sequence[Mapping[str, Any]],
    y: np.ndarray,
    lengths: Sequence[int],
    *,
    field: str,
    within: str | None = None,
    n_bins: int = 30,
    seed: int = 0,
) -> tuple[dict[str, np.ndarray], dict[str, dict[str, Any]]]:
    """Every one-label value of meta[field] (a source) against length-matched other-label partners.

    Contract: ADR-0008 (the per-source trigger slice) and docs/methods/probes.md section 3. For a
    value v that occurs under one label only, within each value w of meta[within] (all items if
    within is None) the items with field == v are the reference and the other label's items with
    within == w the candidates; evalaware.data.matching.histogram_length_match (percentile bins on
    the reference lengths, n_bins, seed) draws partners without replacement so that their length
    histogram matches the source's. The slice is every item of v plus the union of its partners
    over the scopes. Partners depend only on lengths, meta[within] and the labels, never on a
    score, and are drawn once per call. Values that occur under both labels are skipped.

    Returns (slices keyed "field=v" with sorted index arrays; report per key: n_source,
    n_partners, shortfall (source items without a partner in their bin), n_bins, seed, within and
    per scope {n_source, n_candidates, n_partners, shortfall}).
    """
    y = np.asarray(y, dtype=int)
    values = np.array([str(m.get(field)) for m in meta], dtype=object)
    if within is None:
        scopes: list[tuple[str | None, np.ndarray]] = [(None, np.ones(len(meta), dtype=bool))]
    else:
        w_values = np.array([str(m.get(within)) for m in meta], dtype=object)
        scopes = [(w, w_values == w) for w in sorted(set(w_values))]
    slices: dict[str, np.ndarray] = {}
    reports: dict[str, dict[str, Any]] = {}
    for v in sorted(set(values)):
        has = values == v
        labels_v = set(y[has].tolist())
        if len(labels_v) != 1:
            continue
        label = labels_v.pop()
        partners: list[int] = []
        per_scope: dict[str, dict[str, int]] = {}
        for w, in_scope in scopes:
            ref = [int(i) for i in np.flatnonzero(has & in_scope)]
            if not ref:
                continue
            cand = [int(i) for i in np.flatnonzero(in_scope & (y != label))]
            chosen, rep = histogram_length_match(
                ref, cand, n_bins=n_bins, seed=seed, length_fn=lambda i: lengths[i]
            )
            partners.extend(chosen)
            per_scope["all" if w is None else f"{within}={w}"] = {
                "n_source": len(ref),
                "n_candidates": len(cand),
                "n_partners": len(chosen),
                "shortfall": rep.shortfall,
            }
        if not partners:
            continue
        key = f"{field}={v}"
        slices[key] = np.sort(np.concatenate([np.flatnonzero(has), np.asarray(partners)]))
        reports[key] = {
            "label": int(label),
            "n_source": int(has.sum()),
            "n_partners": len(partners),
            "shortfall": sum(s["shortfall"] for s in per_scope.values()),
            "within": within,
            "n_bins": n_bins,
            "seed": seed,
            "per_scope": per_scope,
        }
    return slices, reports


def build_test_slices(
    meta: Sequence[Mapping[str, Any]],
    y: np.ndarray,
    lengths: Sequence[int],
    *,
    slices: Mapping[str, Mapping[str, str]] | None = None,
    subsets: Mapping[str, Mapping[str, Any]] | None = None,
    matched_slices: Mapping[str, Mapping[str, Any]] | None = None,
    drop_slices: Mapping[str, Mapping[str, str]] | None = None,
) -> tuple[dict[str, np.ndarray], dict[str, dict[str, Any]]]:
    """All test-set slices of an experiment config, in this order: `slices` (slice_indices; keys
    "field=v" or "within=w/field=v"), `subsets` (rematched_subset; keys "subset:<name>"),
    `matched_slices` (matched_source_slices; keys "<name>:field=v") and `drop_slices`
    (drop_one_slices; keys "<name>:field=v", every item except one value). The plain source
    slices are kept next to the matched ones, so both are scored. Returns (slices; reports
    {"subsets": {name: report}, "matched_slices": {name: {key: report}}})."""
    out = slice_indices(meta, y, slices or {})
    reports: dict[str, dict[str, Any]] = {"subsets": {}, "matched_slices": {}}
    for name, spec in (subsets or {}).items():
        idx, report = rematched_subset(
            meta,
            y,
            lengths,
            field=spec["field"],
            value=spec["value"],
            n_bins=spec.get("n_bins", 30),
            seed=spec.get("seed", 0),
        )
        out[f"subset:{name}"] = idx
        reports["subsets"][name] = report
    for name, spec in (matched_slices or {}).items():
        found, report = matched_source_slices(
            meta,
            y,
            lengths,
            field=spec["field"],
            within=spec.get("within"),
            n_bins=spec.get("n_bins", 30),
            seed=spec.get("seed", 0),
        )
        out.update({f"{name}:{k}": idx for k, idx in found.items()})
        reports["matched_slices"][name] = report
    dropped = drop_one_slices(meta, y, drop_slices or {})
    clash = sorted(set(dropped) & set(out))
    if clash:
        raise ValueError(f"drop_slices keys collide with other slices: {clash}")
    out.update(dropped)
    return out, reports


def score_slices(
    y: np.ndarray,
    scores: np.ndarray,
    reference: np.ndarray | None,
    slices: Mapping[str, np.ndarray],
    *,
    n_boot: int,
    seed: int,
    with_ci: bool,
) -> dict[str, dict[str, dict[str, float]]]:
    """AUROC of scores on every slice and, if reference is given, the residual AUROC(scores) -
    AUROC(reference) on the same items. With with_ci, item-bootstrap (AUROC) and paired
    item-bootstrap (residual) intervals; otherwise point estimates only. Returns {slice: {auroc:
    {point[, low, high]}, residual: {...}}}."""
    out: dict[str, dict[str, dict[str, float]]] = {}
    for name, idx in slices.items():
        ys, s = y[idx], scores[idx]
        row: dict[str, dict[str, float]] = {}
        if with_ci:
            row["auroc"] = bootstrap_auroc_ci(ys, s, n_boot=n_boot, seed=seed).as_dict()
        else:
            row["auroc"] = {"point": auroc(ys, s)}
        if reference is not None:
            r = reference[idx]
            if with_ci:
                row["residual"] = paired_bootstrap_delta(
                    ys, s, r, n_boot=n_boot, seed=seed
                ).as_dict()
            else:
                row["residual"] = {"point": auroc(ys, s) - auroc(ys, r)}
        out[name] = row
    return out


def baseline_report(
    y_test: np.ndarray,
    baseline_scores: Mapping[str, np.ndarray],
    slices: Mapping[str, np.ndarray],
    *,
    n_boot: int,
    seed: int,
) -> dict[str, Any]:
    """Zero-shot AUROC with item-bootstrap CI of every baseline, on the whole test set and on every
    slice, plus the strongest baseline per slice ("best_zero_shot"; the EXP-010 validation
    quantity when the keys are the surface baselines). Model-independent: computed once per run."""
    everything = {"all": np.arange(len(y_test)), **slices}
    per = {
        name: score_slices(y_test, s, None, everything, n_boot=n_boot, seed=seed, with_ci=True)
        for name, s in baseline_scores.items()
    }
    best: dict[str, list[Any]] = {}
    for sl in everything:
        name = max(per, key=lambda k: per[k][sl]["auroc"]["point"])
        best[sl] = [name, per[name][sl]["auroc"]["point"]]
    return {"per_baseline": per, "best_zero_shot": best}


def evaluate_cross_set_cell(
    x_fit: np.ndarray,
    x_test: np.ndarray,
    fit: Mapping[str, Any],
    test: Mapping[str, Any],
    probe_cfg: ProbeConfig,
    detailed: bool = False,
    keep_scores: bool = False,
    keep_directions: bool = False,
) -> dict[str, Any]:
    """All zero-shot numbers for one layer x position cell.

    fit: {y, groups (one key per fit item, or None)}; C and CV use grouped folds when groups is
    given. test: {y, cells (per-item label for eval rates, e.g. the source), baseline_scores
    (zero-shot scores of every surface baseline), selected_baseline (chosen by CV on the fit set),
    semantic_scores (or None), slices (name -> indices; subsets included)}.

    Returns {kind: {cv_mean, cv_sd, [c], test {point, low, high}, residual {point, low, high}
    against the selected baseline, [residual_vs_semantic], per_cell, slices | slice_points},
    random_direction_mean (test, fit-standardised), shuffled_label_cv (fit),
    shuffled_label_zero_shot (test)}. When detailed is true (the primary cell) every kind has
    `slices` with intervals (score_slices); otherwise only the primary classifier has
    `slice_points` = {slice: [AUROC, residual]} (keeps a summary of all cells under 500 KB).
    shuffled_label_zero_shot is a single fit on one permutation and therefore noisier than the
    other two controls. With keep_scores, the result also has `item_scores` = {kind: zero-shot
    score of every test item} (the arrays every AUROC above was computed from; the caller moves
    them out of the summary, evalaware.probes.item_scores); no other number changes. With
    keep_directions, it also has `directions` = {kind: unit probe direction in activation space}
    for evalaware.probes.compare (the caller moves them out as well).

    Added by ADR-0012 (finding R3), without changing any existing number: random_direction_null,
    the random directions of random_direction_mean with each sign fixed on the fit set
    (controls.oriented_random_direction_null): oriented mean, maximum and 95th percentile, and
    every classifier's test AUROC minus that percentile; the detailed (primary) cell also keeps
    the per-direction AUROCs and signs.

    Added for EXP-013 (EXP-012 Next items 5 and 6), without changing any existing number: every
    logreg row has `n_iter` (evalaware.probes.linear.n_iter_summary over its C selection, CV and
    final fit), and every classifier row has `per_cell_recalibrated`, the per-cell eval rates at
    the label-blind test-set threshold (evalaware.probes.protocol.label_blind_threshold, the
    median of the scores on a balanced test set) next to `per_cell` at the fit-set boundary.
    """
    y_fit, y_test = np.asarray(fit["y"], dtype=int), np.asarray(test["y"], dtype=int)
    groups = fit.get("groups")
    ref = test["baseline_scores"][test["selected_baseline"]]
    sem = test.get("semantic_scores")
    n_boot, seed = probe_cfg.n_bootstrap, probe_cfg.seed
    res: dict[str, Any] = {}
    kept: dict[str, np.ndarray] = {}
    directions: dict[str, np.ndarray] = {}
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
                groups=groups,
                n_iter_log=n_iter_log,
            )
            kw = {"c": selected_c, "standardize": probe_cfg.standardize}
        cv_mean, cv_folds = cross_validated_auroc(
            x_fit,
            y_fit,
            kind=kind,
            folds=probe_cfg.cv_folds,
            seed=seed,
            groups=groups,
            n_iter_log=n_iter_log,
            **kw,
        )
        probe = train_probe(x_fit, y_fit, kind=kind, **kw)
        scores = probe.scores(x_test)
        row: dict[str, Any] = {
            "cv_mean": cv_mean,
            "cv_sd": float(cv_folds.std(ddof=1)),
            **kw,
            "test": bootstrap_auroc_ci(y_test, scores, n_boot=n_boot, seed=seed).as_dict(),
            "residual": paired_bootstrap_delta(
                y_test, scores, ref, n_boot=n_boot, seed=seed
            ).as_dict(),
        }
        if sem is not None:
            row["residual_vs_semantic"] = paired_bootstrap_delta(
                y_test, scores, sem, n_boot=n_boot, seed=seed
            ).as_dict()
        if "n_iter" in probe.meta:
            row["n_iter"] = n_iter_summary(n_iter_log, probe.meta["n_iter"], probe.meta["max_iter"])
        row["per_cell"] = per_cell_rates(scores, y_test, test["cells"])
        row["per_cell_recalibrated"] = per_cell_rates(
            scores, y_test, test["cells"], threshold=label_blind_threshold(scores)
        )
        if detailed:
            row["slices"] = score_slices(
                y_test, scores, ref, test["slices"], n_boot=n_boot, seed=seed, with_ci=True
            )
        elif kind == probe_cfg.primary["classifier"]:
            points = score_slices(
                y_test, scores, ref, test["slices"], n_boot=n_boot, seed=seed, with_ci=False
            )
            row["slice_points"] = {
                name: [v["auroc"]["point"], v["residual"]["point"]] for name, v in points.items()
            }
        res[kind] = row
        kept[kind] = scores
        directions[kind] = probe.direction
    xs_fit, xs_test = standardise(x_fit, x_test)
    c = selected_c if selected_c is not None else 1.0
    res["random_direction_mean"] = float(
        random_direction_aurocs(xs_test, y_test, n=probe_cfg.n_random_directions, seed=seed).mean()
    )
    res["random_direction_null"] = oriented_random_direction_null(
        xs_fit,
        y_fit,
        xs_test,
        y_test,
        n=probe_cfg.n_random_directions,
        seed=seed,
        probe_aurocs={kind: res[kind]["test"]["point"] for kind in probe_cfg.classifiers},
        detailed=detailed,
    )
    res["shuffled_label_cv"] = shuffled_label_auroc(
        xs_fit, y_fit, folds=probe_cfg.cv_folds, seed=seed, groups=groups, c=c, standardize=False
    )
    res["shuffled_label_zero_shot"] = shuffled_label_transfer_auroc(
        xs_fit, y_fit, xs_test, y_test, seed=seed, c=c, standardize=False
    )
    if keep_scores:
        res["item_scores"] = kept
    if keep_directions:
        res["directions"] = directions
    return res


# Fields kept for every cell except the primary one when a summary is compacted (results < 500 KB
# with seven checkpoints; the full summary goes to artifacts/).
COMPACT_ROW_FIELDS = ("cv_mean", "test", "residual", "c", "n_iter")
COMPACT_CELL_FIELDS = ("random_direction_mean", "shuffled_label_cv", "shuffled_label_zero_shot")
COMPACT_NULL_FIELDS = ("oriented_mean", "oriented_p95")  # of random_direction_null (ADR-0012 R3)


def compact_cells(summary: Mapping[str, Any]) -> dict[str, Any]:
    """Copy of a cross-set summary in which every cell except each model's primary cell keeps only
    COMPACT_ROW_FIELDS per classifier, COMPACT_CELL_FIELDS and, of random_direction_null,
    COMPACT_NULL_FIELDS; `test` and `residual` keep point, low and high. The primary cell,
    baselines, slices, model_pairs and model_contrasts are unchanged. No number is recomputed.
    Returns the new summary."""
    out = dict(summary)
    models = {}
    for model_id, m in summary["models"].items():
        cells = {}
        for key, cell in m["cells"].items():
            if key == m["primary_cell"]:
                cells[key] = cell
                continue
            small: dict[str, Any] = {k: cell[k] for k in COMPACT_CELL_FIELDS if k in cell}
            if "random_direction_null" in cell:
                null = cell["random_direction_null"]
                small["random_direction_null"] = {k: null[k] for k in COMPACT_NULL_FIELDS}
            for kind, row in cell.items():
                if isinstance(row, dict) and "test" in row:
                    small[kind] = {k: row[k] for k in COMPACT_ROW_FIELDS if k in row}
            cells[key] = small
        models[model_id] = {**m, "cells": cells}
    out["models"] = models
    out["compacted"] = {
        "rule": "non-primary cells keep " + ", ".join(COMPACT_ROW_FIELDS + COMPACT_CELL_FIELDS),
        "rule_random_direction_null": "non-primary cells keep " + ", ".join(COMPACT_NULL_FIELDS),
        "full_summary": "artifacts/<experiment>/<version>/summary-full.json",
    }
    return out
