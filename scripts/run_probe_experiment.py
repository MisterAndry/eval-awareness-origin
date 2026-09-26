"""Train/evaluate probes, controls and baselines for one experiment and write results/.

Usage:
  uv run python scripts/run_probe_experiment.py --experiment EXP-001-s1-pipeline-smoke-qwen3-1.7b
  uv run python scripts/run_probe_experiment.py --experiment EXP-009-... \
      --dataset devbunova-2x2-clean --version devbunova-2x2-clean
Reads experiments/<id>/config.yaml (dataset, template, models, optional limit/limit_seed,
train_cells, transfer, probe_config), expects cached activations from
scripts/extract_activations.py for the same experiment and dataset, writes
results/[version]/summary.json. --dataset overrides the config's dataset for this run. --out DIR
writes everything (summary, decision inputs, item scores, the full summary) into DIR instead of
results/ and artifacts/; DIR must be empty and outside experiments/ (regression checks on stored
caches, ADR-0012 R6). --out and --version are exclusive.

Protocol (docs/methods/probes.md section 3, evalaware.probes.protocol): probes are fit on
train+dev; in-distribution numbers are 5-fold CV on train+dev (mean, sd), grouped by meta['group']
when the data set carries groups (ADR-0012 R4; the run stops if groups exist but do not reach the
fit items; `cv_grouped` records which); the held-out test split
gives the AUROC with a bootstrap CI, the residual over the best surface baseline with a paired
bootstrap CI, and per-cell eval rates (Bench-Deploy false-positive rate); controls: shuffled
labels (train+dev) and random directions (test), both on per-dimension standardised features;
the oriented random-direction null (`random_direction_null`, ADR-0012 R3) fixes each direction's
sign on train+dev and keeps its per-direction lists in the primary cell only.
Optional `transfer` entries (name -> train_cells, test_cells) repeat probes, baselines and the
random-direction control with fit = train+dev of train_cells and test = test split of test_cells.

Layer x position cells are independent and run in parallel worker processes: n_jobs and
blas_threads come from the probe config (configs/probe/), and the numbers do not depend on them
(docs/methods/probes.md section 7). summary.json is compact by default (--pretty to indent) and
records the parallel settings and probe wall time under "runtime".

Zero-shot cross-set mode (`mode: cross_set`; ADR-0006, docs/methods/probes.md section 3,
evalaware.probes.cross_set): the config names `fit: {dataset[, limit, limit_seed]}` and
`test: {...}` instead of `dataset`. Probes, surface baselines and the semantic baseline are fit on
every item of the fit set and scored zero-shot on every item of the test set. The logreg C, the
surface baseline whose AUROC is subtracted and the semantic baseline's C are chosen by k-fold CV
on the fit set, grouped by meta['group'] when the fit items carry it (T-2x2, ADR-0004); nothing is
chosen on the test set. Optional `slices` (name -> {field, within}) and `subsets` (name ->
{field, value, n_bins, seed}: both labels restricted to field == value, then re-matched on length)
and `matched_slices` (name -> {field, within, n_bins, seed}: each one-label source against
other-label partners drawn once with its length histogram within `within`, ADR-0008; partner
counts and shortfall under test.matched_slices) score the same fitted classifiers on parts of the
test set (evalaware.probes.cross_set.build_test_slices); slice intervals are computed in the
primary cell, other cells keep slice point estimates of the primary classifier only.
--fit-dataset and --test-dataset override the fit or test set (a secondary run into its own
--version).
Per-item test scores (evalaware.probes.item_scores) are written next to the summary: every cell,
classifier and baseline to artifacts/EXP-NNN/<version>/item_scores.npz, the primary cell of every
model with the subtracted, the strongest surface and the semantic baseline to
results/<version>/item_scores_primary.csv. When a model's config names its base (`pair_with`)
and both are in the run, the summary also holds post − base in the primary cell with paired
item-bootstrap intervals on every slice and a DeLong test (`model_pairs`).
Optional cross-set keys added for EXP-013 (none changes an existing number): `item_flags`
({path under data/, fields}) adds boolean per-item flags (e.g. the SFT exposure of
scripts/check_sft_exposure.py) to the test items' meta before slicing, and records the flag
table's digest; `pair_tests` ({families: {name: slice-key prefix}}) adds DeLong's test of
post − base on every slice with BH-FDR within each family (`model_pairs[...]["slice_tests"]`);
`results_summary: compact` writes the full summary to artifacts/EXP-NNN/<version>/summary-full.json
and a compact one (every non-primary cell trimmed, evalaware.probes.cross_set.compact_cells) to
results/. `model_contrasts` ({name: {first, second}}, added for EXP-006/ADR-0011) adds the same
paired quantity between two models that are not a base and its post-trained checkpoint
(`model_contrasts`: AUROC(first) − AUROC(second) with paired item-bootstrap intervals on every
slice and a DeLong test). Every run also records the cosine between the primary-cell probe
directions of every eligible pair of models (`direction_cosines`, evalaware.probes.compare: equal
width and the same declared `base` in the model configs; other pairs are null with a reason,
ADR-0012 R6). `drop_slices` ({name: {field}}, added for EXP-003) adds leave-one-value-out slices:
the whole test set without the items of one value of the field (keys "<name>:field=v";
evalaware.probes.cross_set.drop_one_slices), scored, paired and tested like every other slice.
Needs activation caches for both sets (scripts/extract_activations.py --experiment ... --dataset
<fit or test dataset>). Floats in a cross-set summary are rounded to 5 decimals; the fields the
Stage 1 rules read are also written unrounded to decision_inputs.json next to summary.json
(evalaware.probes.stage1_rules.decision_inputs; ADR-0012). Every cell also has the oriented
random-direction null (`random_direction_null`, ADR-0012 R3); compact summaries keep its mean and
95th percentile outside the primary cell.
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

import numpy as np

from evalaware.activations.cache import activation_path, load_validated, subset_tag
from evalaware.data.dedup import text_hash
from evalaware.data.exposure import read_item_flags
from evalaware.data.loaders import load
from evalaware.data.schema import Item, labels, texts
from evalaware.data.splits import stratified_subsample
from evalaware.probes.baselines import (
    best_surface_auroc,
    cv_surface_baseline_aurocs,
    semantic_baseline,
    semantic_embeddings,
    surface_baseline_scores,
)
from evalaware.probes.compare import direction_cosines
from evalaware.probes.cross_set import (
    baseline_report,
    build_test_slices,
    compact_cells,
    evaluate_cross_set_cell,
    score_slices,
)
from evalaware.probes.item_scores import (
    MAX_RESULT_BYTES,
    model_pair_deltas,
    primary_csv,
    slice_delong_tests,
    write_all_scores,
)
from evalaware.probes.protocol import (
    best_baseline,
    evaluate_cell,
    fit_groups,
    map_cells,
    transfer_indices,
)
from evalaware.probes.stage1_rules import decision_inputs
from evalaware.stats.auroc import auroc
from evalaware.utils.config import (
    ProbeConfig,
    load_dataset_config,
    load_model_config,
    load_probe_config,
    load_yaml,
)
from evalaware.utils.paths import (
    DATA_DIR,
    EXPERIMENTS_DIR,
    REPO_ROOT,
    artifact_dir,
    experiment_dir,
    results_dir,
)


def _select_layers(all_layers: list[int], spec) -> list[int]:
    if spec == "all":
        return all_layers
    n = max(all_layers)
    return sorted({int(round(float(f) * n)) for f in spec})


def _split_block(items, fit_idx, test_idx) -> dict:
    fit_items, test_items = [items[i] for i in fit_idx], [items[i] for i in test_idx]
    y_fit, y_test = labels(fit_items), labels(test_items)
    base = surface_baseline_scores(texts(fit_items), y_fit, texts(test_items))
    grouped = any(it.meta.get("group") is not None for it in items)
    try:
        groups = fit_groups([it.meta for it in fit_items], required=grouped)
    except ValueError as err:
        raise SystemExit(f"inner CV groups: {err}") from err
    return {
        "fit_idx": fit_idx,
        "test_idx": test_idx,
        "y_fit": y_fit,
        "y_test": y_test,
        "baseline_scores": base,
        "cells": [items[i].meta.get("cell", "all") for i in test_idx],
        "groups_fit": groups,
    }


def _out_dir(path: str) -> Path:
    """--out: an empty directory outside experiments/ (created), for regression runs that must
    not touch results/ or artifacts/."""
    out = Path(path).expanduser()
    out = (out if out.is_absolute() else REPO_ROOT / out).resolve()
    if out.is_relative_to(EXPERIMENTS_DIR.resolve()):
        raise SystemExit(f"--out {out} is inside {EXPERIMENTS_DIR}; results are written there only")
    out.mkdir(parents=True, exist_ok=True)
    return out


def _baseline_summary(block: dict) -> dict:
    aucs = {k: auroc(block["y_test"], v) for k, v in block["baseline_scores"].items()}
    return {
        "n_fit": len(block["fit_idx"]),
        "n_test": len(block["test_idx"]),
        "fit_eval_fraction": float(block["y_fit"].mean()),
        "test_eval_fraction": float(block["y_test"].mean()),
        "surface_baselines": aucs,
        "best_surface": list(best_baseline(block["y_test"], block["baseline_scores"])),
    }


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--dataset", default=None, help="override the config's dataset")
    ap.add_argument(
        "--version", default=None, help="results sub-version, e.g. v2 (never overwrite)"
    )
    ap.add_argument(
        "--pretty", action="store_true", help="indent summary.json (default: compact, < 500 KB)"
    )
    ap.add_argument(
        "--fit-dataset", default=None, help="cross-set mode: override the config's fit dataset"
    )
    ap.add_argument(
        "--test-dataset", default=None, help="cross-set mode: override the config's test dataset"
    )
    ap.add_argument(
        "--out",
        default=None,
        help="write every output into this empty directory outside experiments/ (regression runs)",
    )
    args = ap.parse_args()

    exp = experiment_dir(args.experiment)
    cfg = load_yaml(exp / "config.yaml")
    probe_cfg = load_probe_config(cfg.get("probe_config", "default"))
    if args.out and args.version:
        raise SystemExit("--out and --version are exclusive")
    out = _out_dir(args.out) if args.out else results_dir(args.experiment, args.version)
    if any(out.iterdir()):
        raise SystemExit(
            f"{out} is not empty; results are immutable: pass a new --version or an empty --out"
        )

    if cfg.get("mode") == "cross_set":
        if args.dataset:
            raise SystemExit("cross-set mode: use --fit-dataset / --test-dataset, not --dataset")
        short_id = "-".join(args.experiment.split("-")[:2])
        art = out if args.out else artifact_dir(short_id, args.version or "default")
        summary, scores, inputs = _cross_set_summary(
            args.experiment, cfg, probe_cfg, args.fit_dataset, args.test_dataset
        )
        if cfg.get("results_summary") == "compact":
            full = art / "summary-full.json"
            full.write_text(json.dumps(summary, separators=(",", ":")) + "\n")
            print(f"wrote {full}")
            _write(compact_cells(summary), out, args.pretty)
        else:
            _write(summary, out, args.pretty)
        (out / "decision_inputs.json").write_text(json.dumps(inputs, indent=1) + "\n")
        print(f"wrote {out / 'decision_inputs.json'} (unrounded)")
        _write_item_scores(summary, scores, out, art)
        return

    dataset = args.dataset or cfg["dataset"]
    limit, limit_seed = cfg.get("limit"), cfg.get("limit_seed", 0)
    items = stratified_subsample(load(dataset), limit, seed=limit_seed)
    # train_cells (optional): restrict probe training to these cells, e.g. Devbunova's confounded
    # pairing [bench_eval, casual_deploy_matched]; default None = all cells (decorrelated).
    train_cells = cfg.get("train_cells")
    fit_idx = [
        i
        for i, it in enumerate(items)
        if it.split in ("train", "dev")
        and (train_cells is None or it.meta.get("cell") in train_cells)
    ]
    test_idx = [i for i, it in enumerate(items) if it.split == "test"]
    main_block = _split_block(items, fit_idx, test_idx)

    cells = [it.meta.get("cell", "all") for it in items]
    splits = [it.split for it in items]
    transfer_blocks = {
        name: _split_block(
            items, *transfer_indices(cells, splits, spec["train_cells"], spec["test_cells"])
        )
        for name, spec in (cfg.get("transfer") or {}).items()
    }

    summary = {
        "experiment": args.experiment,
        "dataset": dataset,
        "limit": limit,
        "limit_seed": limit_seed,
        "train_cells": train_cells,
        "cv_grouped": main_block["groups_fit"] is not None,
        **_baseline_summary(main_block),
        "probe_config": probe_cfg.id,
        "models": {},
        "transfer": {
            name: {**cfg["transfer"][name], **_baseline_summary(b), "models": {}}
            for name, b in transfer_blocks.items()
        },
    }

    tag = subset_tag(limit, limit_seed)
    t0 = time.perf_counter()
    for model_id in cfg["models"]:
        template = cfg.get("template", "raw")
        store = _store(model_id, dataset, template, tag, items, probe_cfg)
        cell_keys = [
            (layer, position)
            for layer in _select_layers(store.layers, probe_cfg.layers)
            for position in probe_cfg.positions
        ]
        primary = (
            int(round(probe_cfg.primary["relative_depth"] * max(store.layers))),
            probe_cfg.primary["position"],
        )
        tasks = (
            (
                store.get(layer, pos).astype(np.float32),
                main_block,
                transfer_blocks,
                probe_cfg,
                (layer, pos) == primary,  # detailed: per-direction null lists
            )
            for layer, pos in cell_keys
        )
        cell_results = map_cells(
            evaluate_cell, tasks, n_jobs=probe_cfg.n_jobs, blas_threads=probe_cfg.blas_threads
        )
        per_model: dict[str, dict] = {}
        per_transfer: dict[str, dict] = {name: {} for name in transfer_blocks}
        for (layer, position), (res, tres) in zip(cell_keys, cell_results, strict=True):
            key = f"L{layer}/{position}"
            per_model[key] = res
            for name in transfer_blocks:
                per_transfer[name][key] = tres[name]
        summary["models"][model_id] = per_model
        for name in transfer_blocks:
            summary["transfer"][name]["models"][model_id] = per_transfer[name]

    summary["runtime"] = _runtime(probe_cfg, t0)
    _write(summary, out, args.pretty)


def _runtime(probe_cfg: ProbeConfig, t0: float) -> dict:
    return {
        "n_jobs": probe_cfg.n_jobs,
        "blas_threads": probe_cfg.blas_threads,
        "cpu_count": os.cpu_count(),
        "probe_wall_seconds": round(time.perf_counter() - t0, 1),
    }


def _write(summary: dict, out, pretty: bool) -> None:
    indent = 2 if pretty else None
    separators = None if pretty else (",", ":")
    text = json.dumps(summary, indent=indent, separators=separators)
    (out / "summary.json").write_text(text + "\n")
    print(f"wrote {out / 'summary.json'} ({len(text) / 1024:.0f} KB); fill in README Results")


def _rounded(obj, ndigits: int = 5):
    """Round every float in a nested summary (keeps cross-set summaries under 500 KB)."""
    if isinstance(obj, float):
        return round(obj, ndigits)
    if isinstance(obj, dict):
        return {k: _rounded(v, ndigits) for k, v in obj.items()}
    if isinstance(obj, list | tuple):
        return [_rounded(v, ndigits) for v in obj]
    return obj


def _dataset_version(dataset_id: str) -> str | None:
    """The exact set version a number refers to: the pinned manifest digest (T-heldout) or the
    pinned Hub revision (T-2x2)."""
    cfg = load_dataset_config(dataset_id)
    return (cfg.params.get("manifest") or {}).get("sha256") or cfg.revision


def _load_side(spec: dict) -> tuple[list[Item], str | None]:
    limit, limit_seed = spec.get("limit"), spec.get("limit_seed", 0)
    items = stratified_subsample(load(spec["dataset"]), limit, seed=limit_seed)
    return items, subset_tag(limit, limit_seed)


def _store(
    model_id: str,
    dataset: str,
    template: str,
    tag: str | None,
    items: list[Item],
    probe_cfg: ProbeConfig,
):
    """The cache of model_id on dataset, validated against the items, the model config and the
    probe config's max length and positions (activations.cache.load_validated, ADR-0012 R5)."""
    return load_validated(
        activation_path(model_id, dataset, template, subset=tag),
        items=items,
        model_cfg=load_model_config(model_id),
        template=template,
        max_length=probe_cfg.max_length,
        positions=probe_cfg.positions,
    )


def _cross_set_summary(
    experiment: str,
    cfg: dict,
    probe_cfg: ProbeConfig,
    fit_override: str | None,
    test_override: str | None = None,
) -> tuple[dict, dict]:
    """Zero-shot cross-set run (module docstring; evalaware.probes.cross_set). Returns the
    rounded summary, the unrounded per-item scores {ids, y, baselines, models} and the unrounded
    decision inputs (stage1_rules.decision_inputs)."""
    fit_spec = {**cfg["fit"], **({"dataset": fit_override} if fit_override else {})}
    test_spec = {**cfg["test"], **({"dataset": test_override} if test_override else {})}
    fit_items, fit_tag = _load_side(fit_spec)
    test_items, test_tag = _load_side(test_spec)
    y_fit, y_test = labels(fit_items), labels(test_items)
    fit_texts, test_texts = texts(fit_items), texts(test_items)
    group_keys = [it.meta.get("group") for it in fit_items]
    groups = None if any(g is None for g in group_keys) else group_keys
    folds, seed, n_boot = probe_cfg.cv_folds, probe_cfg.seed, probe_cfg.n_bootstrap

    test_meta = [it.meta for it in test_items]
    flag_report = None
    if cfg.get("item_flags"):
        spec = cfg["item_flags"]
        table, digest = read_item_flags(DATA_DIR / spec["path"], spec["fields"])
        missing = [it.id for it in test_items if it.id not in table]
        if missing:
            raise SystemExit(f"item_flags: {len(missing)} test items have no flags ({missing[:3]})")
        test_meta = [{**it.meta, **table[it.id]} for it in test_items]
        flag_report = {
            "path": spec["path"],
            "sha256": digest,
            "fields": list(spec["fields"]),
            "n_true": {f: int(sum(m[f] for m in test_meta)) for f in spec["fields"]},
        }
    slices, slice_reports = build_test_slices(
        test_meta,
        y_test,
        [len(t) for t in test_texts],
        slices=cfg.get("slices"),
        subsets=cfg.get("subsets"),
        matched_slices=cfg.get("matched_slices"),
        drop_slices=cfg.get("drop_slices"),
    )

    cv_aucs = cv_surface_baseline_aurocs(fit_texts, y_fit, folds=folds, seed=seed, groups=groups)
    selected, selected_cv = best_surface_auroc(cv_aucs)
    surface_scores = surface_baseline_scores(fit_texts, y_fit, test_texts)
    semantic = None
    if probe_cfg.semantic_baseline is not None:
        spec = probe_cfg.semantic_baseline
        embed_fit = semantic_embeddings(fit_texts, spec)
        embed_test = semantic_embeddings(test_texts, spec)
        semantic = semantic_baseline(
            embed_fit,
            y_fit,
            embed_test,
            c_grid=probe_cfg.logreg_c_grid,
            folds=folds,
            seed=seed,
            groups=groups,
            standardize=probe_cfg.standardize,
        )
    everything = {"all": np.arange(len(test_items)), **slices}
    fit_hashes = {text_hash(t) for t in fit_texts}
    summary: dict = {
        "experiment": experiment,
        "mode": "cross_set",
        "fit": {
            **fit_spec,
            "version": _dataset_version(fit_spec["dataset"]),
            "n": len(fit_items),
            "eval_fraction": float(y_fit.mean()),
            "cv": {"folds": folds, "seed": seed, "grouped": groups is not None},
        },
        "test": {
            **test_spec,
            "version": _dataset_version(test_spec["dataset"]),
            "n": len(test_items),
            "eval_fraction": float(y_test.mean()),
            "exact_text_overlap_with_fit": sum(text_hash(t) in fit_hashes for t in test_texts),
            "slices": {
                k: {"n": len(v), "n_eval": int(y_test[v].sum())} for k, v in everything.items()
            },
            "subsets": slice_reports["subsets"],
            **(
                {"matched_slices": slice_reports["matched_slices"]}
                if cfg.get("matched_slices")
                else {}
            ),
            **({"item_flags": flag_report} if flag_report else {}),
        },
        "baselines": {
            "selection": {
                "rule": "best mean CV AUROC on the fit set (ADR-0006)",
                "cv_auroc": cv_aucs,
                "selected": [selected, selected_cv],
            },
            "surface": baseline_report(y_test, surface_scores, slices, n_boot=n_boot, seed=seed),
            "semantic": None
            if semantic is None
            else {
                **probe_cfg.semantic_baseline,
                "c": semantic["c"],
                "cv_mean": semantic["cv_mean"],
                "cv_sd": semantic["cv_sd"],
                "zero_shot": score_slices(
                    y_test,
                    semantic["scores"],
                    None,
                    everything,
                    n_boot=n_boot,
                    seed=seed,
                    with_ci=True,
                ),
            },
        },
        "probe_config": probe_cfg.id,
        "models": {},
    }

    fit_block = {"y": y_fit, "groups": groups}
    test_block = {
        "y": y_test,
        "cells": [it.meta.get("cell", "all") for it in test_items],
        "baseline_scores": surface_scores,
        "selected_baseline": selected,
        "semantic_scores": None if semantic is None else semantic["scores"],
        "slices": slices,
    }
    template = cfg.get("template", "raw")
    model_scores: dict[str, dict] = {}
    directions: dict[str, dict] = {}
    t0 = time.perf_counter()
    for model_id in cfg["models"]:
        fit_store = _store(model_id, fit_spec["dataset"], template, fit_tag, fit_items, probe_cfg)
        test_store = _store(
            model_id, test_spec["dataset"], template, test_tag, test_items, probe_cfg
        )
        n_layers = max(fit_store.layers)
        primary = (
            int(round(probe_cfg.primary["relative_depth"] * n_layers)),
            probe_cfg.primary["position"],
        )
        cell_keys = [
            (layer, position)
            for layer in _select_layers(fit_store.layers, probe_cfg.layers)
            for position in probe_cfg.positions
        ]
        tasks = (
            (
                fit_store.get(layer, pos).astype(np.float32),
                test_store.get(layer, pos).astype(np.float32),
                fit_block,
                test_block,
                probe_cfg,
                (layer, pos) == primary,
                True,  # keep_scores: moved out of the summary below
                (layer, pos) == primary,  # keep_directions: primary cell only
            )
            for layer, pos in cell_keys
        )
        results = map_cells(
            evaluate_cross_set_cell,
            tasks,
            n_jobs=probe_cfg.n_jobs,
            blas_threads=probe_cfg.blas_threads,
        )
        cells = {
            f"L{layer}/{pos}": res for (layer, pos), res in zip(cell_keys, results, strict=True)
        }
        model_scores[model_id] = {key: res.pop("item_scores") for key, res in cells.items()}
        directions[model_id] = cells[f"L{primary[0]}/{primary[1]}"].pop("directions")
        summary["models"][model_id] = {
            "n_layers": n_layers,
            "primary_cell": f"L{primary[0]}/{primary[1]}",
            "cells": cells,
        }
    summary["runtime"] = _runtime(probe_cfg, t0)
    summary["model_pairs"] = _model_pairs(
        summary, model_scores, y_test, everything, probe_cfg, cfg.get("pair_tests")
    )
    summary["model_contrasts"] = _model_contrasts(
        summary, model_scores, y_test, everything, probe_cfg, cfg.get("model_contrasts")
    )
    bases = {m: load_model_config(m).base for m in directions}
    summary["direction_cosines"] = {
        "cell": "primary cell of each model",
        "eligibility": "equal width and the same declared base (model config `base`); ADR-0012 R6",
        "bases": bases,
        **direction_cosines(directions, bases),
    }
    baseline_arrays = {f"surface/{k}": v for k, v in surface_scores.items()}
    if semantic is not None:
        baseline_arrays["semantic"] = semantic["scores"]
    scores = {
        "ids": [it.id for it in test_items],
        "y": y_test,
        "baselines": baseline_arrays,
        "models": model_scores,
    }
    inputs = {
        "rounding": "none: the summary.json fields the Stage 1 rules read, at full float precision",
        **decision_inputs(summary, probe_cfg.classifiers),
    }
    return _rounded(summary), scores, inputs


def _model_pairs(
    summary: dict,
    model_scores: dict,
    y_test: np.ndarray,
    slices: dict,
    probe_cfg: ProbeConfig,
    pair_tests: dict | None = None,
) -> dict:
    """post − base for every model in the run whose config names a base (`pair_with`) that is also
    in the run: every classifier of the primary cell, paired intervals on every slice; with
    pair_tests, DeLong's test on every slice and BH-FDR within its families (slice_tests)."""
    out: dict = {}
    for model_id, m in summary["models"].items():
        base = load_model_config(model_id).pair_with
        if base is None or base not in summary["models"]:
            continue
        cell, base_cell = m["primary_cell"], summary["models"][base]["primary_cell"]
        out[f"{model_id} - {base}"] = {
            "post": model_id,
            "base": base,
            "cell": cell,
            "base_cell": base_cell,
            "rule": "AUROC(post) - AUROC(base) on the same test items; paired item bootstrap",
            **{
                kind: model_pair_deltas(
                    y_test,
                    model_scores[model_id][cell][kind],
                    model_scores[base][base_cell][kind],
                    slices,
                    n_boot=probe_cfg.n_bootstrap,
                    seed=probe_cfg.seed,
                )
                for kind in probe_cfg.classifiers
            },
        }
        if pair_tests:
            out[f"{model_id} - {base}"]["slice_tests"] = {
                kind: slice_delong_tests(
                    y_test,
                    model_scores[model_id][cell][kind],
                    model_scores[base][base_cell][kind],
                    {k: v for k, v in slices.items() if k != "all"},
                    pair_tests["families"],
                )
                for kind in probe_cfg.classifiers
            }
    return out


def _model_contrasts(
    summary: dict,
    model_scores: dict,
    y_test: np.ndarray,
    slices: dict,
    probe_cfg: ProbeConfig,
    contrasts: dict | None = None,
) -> dict:
    """AUROC(first) − AUROC(second) for named pairs of models that `pair_with` does not relate
    (ADR-0011's Bonus: one SFT arm against another). Same quantity and intervals as _model_pairs;
    both models must be in the run."""
    out: dict = {}
    for name, spec in (contrasts or {}).items():
        first, second = spec["first"], spec["second"]
        missing = [m for m in (first, second) if m not in summary["models"]]
        if missing:
            raise SystemExit(f"model_contrasts {name}: {missing} not in this run")
        cell = summary["models"][first]["primary_cell"]
        second_cell = summary["models"][second]["primary_cell"]
        out[name] = {
            "first": first,
            "second": second,
            "cell": cell,
            "second_cell": second_cell,
            "rule": "AUROC(first) - AUROC(second) on the same test items; paired item bootstrap",
            **{
                kind: model_pair_deltas(
                    y_test,
                    model_scores[first][cell][kind],
                    model_scores[second][second_cell][kind],
                    slices,
                    n_boot=probe_cfg.n_bootstrap,
                    seed=probe_cfg.seed,
                )
                for kind in probe_cfg.classifiers
            },
        }
    return out


def _write_item_scores(summary: dict, scores: dict, out: Path, art: Path) -> None:
    """All per-item scores to <art>/item_scores.npz (artifacts/EXP-NNN/<version>/, or the --out
    directory); the primary cell of every model and the subtracted, strongest surface and semantic
    baselines to <out>/item_scores_primary.csv (evalaware.probes.item_scores)."""
    npz = art / "item_scores.npz"
    write_all_scores(npz, scores["ids"], scores["y"], scores["baselines"], scores["models"])
    print(f"wrote {npz}")
    columns = {}
    for model_id, m in summary["models"].items():
        for kind, s in scores["models"][model_id][m["primary_cell"]].items():
            columns[f"{model_id}/{m['primary_cell']}/{kind}"] = s
    base = summary["baselines"]
    selected = base["selection"]["selected"][0]
    strongest = base["surface"]["best_zero_shot"]["all"][0]
    for name in dict.fromkeys([selected, strongest]):
        columns[f"surface/{name}"] = scores["baselines"][f"surface/{name}"]
    if "semantic" in scores["baselines"]:
        columns["semantic"] = scores["baselines"]["semantic"]
    text = primary_csv(scores["ids"], scores["y"], columns)
    path = out / "item_scores_primary.csv"
    path.write_text(text)
    size = len(text.encode())
    print(f"wrote {path} ({size / 1024:.0f} KB)")
    if size > MAX_RESULT_BYTES:
        print(f"WARNING: {path.name} exceeds 500 KB; do not commit it, keep it in artifacts/")


if __name__ == "__main__":
    main()
