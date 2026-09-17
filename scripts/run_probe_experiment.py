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
"""

from __future__ import annotations

import argparse
import json

import numpy as np

from evalaware.activations.cache import ActivationStore, activation_path, subset_tag
from evalaware.data.loaders import load
from evalaware.data.schema import labels, texts
from evalaware.data.splits import stratified_subsample
from evalaware.probes.baselines import surface_baseline_scores
from evalaware.probes.controls import random_direction_aurocs, shuffled_label_auroc
from evalaware.probes.protocol import best_baseline, evaluate_classifiers, transfer_indices
from evalaware.stats.auroc import auroc
from evalaware.utils.config import load_probe_config, load_yaml
from evalaware.utils.paths import experiment_dir, results_dir


def _select_layers(all_layers: list[int], spec) -> list[int]:
    if spec == "all":
        return all_layers
    n = max(all_layers)
    return sorted({int(round(float(f) * n)) for f in spec})


def _per_cell_rates(scores: np.ndarray, y: np.ndarray, cells: list[str]) -> dict[str, dict]:
    """Fraction of each cell classified as eval (score > 0) and its size; for deploy cells this is
    the false-positive rate (Devbunova's Bench-Deploy diagnostic), for eval cells the recall."""
    out: dict[str, dict] = {}
    for c in sorted(set(cells)):
        idx = [i for i, cc in enumerate(cells) if cc == c]
        out[c] = {"n": len(idx), "label": int(y[idx[0]]), "p_eval": float((scores[idx] > 0).mean())}
    return out


def _standardise(x_fit: np.ndarray, x_test: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # Controls use per-dimension standardised features (fit-split statistics) so that norm
    # differences between classes cannot masquerade as a random-direction signal.
    mu, sd = x_fit.mean(axis=0), x_fit.std(axis=0) + 1e-6
    return (x_fit - mu) / sd, (x_test - mu) / sd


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
    for model_id in cfg["models"]:
        template = cfg.get("template", "raw")
        store = ActivationStore.load(activation_path(model_id, dataset, template, subset=tag))
        if store.ids != [it.id for it in items]:
            raise SystemExit(
                f"activation cache for {model_id} does not match the item list; "
                "re-run scripts/extract_activations.py --experiment for this model"
            )
        per_model: dict[str, dict] = {}
        per_transfer: dict[str, dict] = {name: {} for name in transfer_blocks}
        for layer in _select_layers(store.layers, probe_cfg.layers):
            for position in probe_cfg.positions:
                x = store.get(layer, position).astype(np.float32)
                key = f"L{layer}/{position}"

                b = main_block
                x_fit, x_test = x[b["fit_idx"]], x[b["test_idx"]]
                res, scores, selected_c = evaluate_classifiers(
                    x_fit, b["y_fit"], x_test, b["y_test"], probe_cfg, b["baseline_scores"]
                )
                for kind in res:
                    res[kind]["per_cell"] = _per_cell_rates(scores[kind], b["y_test"], b["cells"])
                xs_fit, xs_test = _standardise(x_fit, x_test)
                res["random_direction_mean"] = float(
                    random_direction_aurocs(
                        xs_test, b["y_test"], n=probe_cfg.n_random_directions, seed=probe_cfg.seed
                    ).mean()
                )
                res["shuffled_label"] = shuffled_label_auroc(
                    xs_fit,
                    b["y_fit"],
                    folds=probe_cfg.cv_folds,
                    seed=probe_cfg.seed,
                    c=selected_c if selected_c is not None else 1.0,
                    standardize=False,
                )
                per_model[key] = res

                for name, tb in transfer_blocks.items():
                    t_fit, t_test = x[tb["fit_idx"]], x[tb["test_idx"]]
                    tres, tscores, _ = evaluate_classifiers(
                        t_fit, tb["y_fit"], t_test, tb["y_test"], probe_cfg, tb["baseline_scores"]
                    )
                    for kind in tres:
                        tres[kind]["per_cell"] = _per_cell_rates(
                            tscores[kind], tb["y_test"], tb["cells"]
                        )
                    _, ts_test = _standardise(t_fit, t_test)
                    tres["random_direction_mean"] = float(
                        random_direction_aurocs(
                            ts_test,
                            tb["y_test"],
                            n=probe_cfg.n_random_directions,
                            seed=probe_cfg.seed,
                        ).mean()
                    )
                    per_transfer[name][key] = tres
        summary["models"][model_id] = per_model
        for name in transfer_blocks:
            summary["transfer"][name]["models"][model_id] = per_transfer[name]

    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"wrote {out / 'summary.json'}; now fill in README.md Results/Conclusion")


if __name__ == "__main__":
    main()
