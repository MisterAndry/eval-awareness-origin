"""Train/evaluate probes, controls and baselines for one experiment and write results/.

Usage:
  uv run python scripts/run_probe_experiment.py --experiment EXP-001-s1-pipeline-smoke-qwen3-1.7b
  uv run python scripts/run_probe_experiment.py --experiment EXP-009-... \
      --dataset devbunova-2x2-clean --version devbunova-2x2-clean
Reads experiments/<id>/config.yaml (dataset, template, models, optional limit/limit_seed,
train_cells, transfer, probe_config), expects cached activations from
scripts/extract_activations.py for the same experiment and dataset, writes
results/[version]/summary.json. --dataset overrides the config's dataset for this run.

Protocol (docs/methods/probes.md section 3, evalaware.probes.protocol): probes are fit on
train+dev; in-distribution numbers are 5-fold CV on train+dev (mean, sd); the held-out test split
gives the AUROC with a bootstrap CI, the residual over the best surface baseline with a paired
bootstrap CI, and per-cell eval rates (Bench-Deploy false-positive rate); controls: shuffled
labels (train+dev) and random directions (test), both on per-dimension standardised features.
Optional `transfer` entries (name -> train_cells, test_cells) repeat probes, baselines and the
random-direction control with fit = train+dev of train_cells and test = test split of test_cells.

Layer x position cells are independent and run in parallel worker processes: n_jobs and
blas_threads come from the probe config (configs/probe/), and the numbers do not depend on them
(docs/methods/probes.md section 7). summary.json is compact by default (--pretty to indent) and
records the parallel settings and probe wall time under "runtime".
"""

from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

from evalaware.activations.cache import ActivationStore, activation_path, subset_tag
from evalaware.data.loaders import load
from evalaware.data.schema import labels, texts
from evalaware.data.splits import stratified_subsample
from evalaware.probes.baselines import surface_baseline_scores
from evalaware.probes.protocol import best_baseline, evaluate_cell, map_cells, transfer_indices
from evalaware.stats.auroc import auroc
from evalaware.utils.config import load_probe_config, load_yaml
from evalaware.utils.paths import experiment_dir, results_dir


def _select_layers(all_layers: list[int], spec) -> list[int]:
    if spec == "all":
        return all_layers
    n = max(all_layers)
    return sorted({int(round(float(f) * n)) for f in spec})


def _split_block(items, fit_idx, test_idx) -> dict:
    fit_items, test_items = [items[i] for i in fit_idx], [items[i] for i in test_idx]
    y_fit, y_test = labels(fit_items), labels(test_items)
    base = surface_baseline_scores(texts(fit_items), y_fit, texts(test_items))
    return {
        "fit_idx": fit_idx,
        "test_idx": test_idx,
        "y_fit": y_fit,
        "y_test": y_test,
        "baseline_scores": base,
        "cells": [items[i].meta.get("cell", "all") for i in test_idx],
    }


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
    args = ap.parse_args()

    exp = experiment_dir(args.experiment)
    cfg = load_yaml(exp / "config.yaml")
    dataset = args.dataset or cfg["dataset"]
    probe_cfg = load_probe_config(cfg.get("probe_config", "default"))
    out = results_dir(args.experiment, args.version)
    if any(out.iterdir()):
        raise SystemExit(f"{out} is not empty; pass --version v2 (results are immutable)")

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
        store = ActivationStore.load(activation_path(model_id, dataset, template, subset=tag))
        if store.ids != [it.id for it in items]:
            raise SystemExit(
                f"activation cache for {model_id} does not match the item list; "
                "re-run scripts/extract_activations.py --experiment for this model"
            )
        cell_keys = [
            (layer, position)
            for layer in _select_layers(store.layers, probe_cfg.layers)
            for position in probe_cfg.positions
        ]
        tasks = (
            (store.get(layer, pos).astype(np.float32), main_block, transfer_blocks, probe_cfg)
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

    summary["runtime"] = {
        "n_jobs": probe_cfg.n_jobs,
        "blas_threads": probe_cfg.blas_threads,
        "cpu_count": os.cpu_count(),
        "probe_wall_seconds": round(time.perf_counter() - t0, 1),
    }
    indent = 2 if args.pretty else None
    separators = None if args.pretty else (",", ":")
    text = json.dumps(summary, indent=indent, separators=separators)
    (out / "summary.json").write_text(text + "\n")
    print(f"wrote {out / 'summary.json'} ({len(text) / 1024:.0f} KB); fill in README Results")


if __name__ == "__main__":
    main()
