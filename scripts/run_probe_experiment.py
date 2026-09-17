"""Train/evaluate probes, controls and baselines for one experiment and write results/.

Usage:
  uv run python scripts/run_probe_experiment.py --experiment EXP-001-s1-pipeline-smoke-qwen3-1.7b
Reads experiments/<id>/config.yaml (dataset, template, models, optional limit/limit_seed,
probe_config), expects cached activations from scripts/extract_activations.py for the same
experiment, writes results/[version]/summary.json.

Protocol (docs/methods/probes.md section 3): probes are fit on train+dev; in-distribution numbers
are 5-fold CV on train+dev (mean, sd); the held-out test split gives the AUROC with a bootstrap CI
and the residual over surface baselines; controls: shuffled labels (train+dev), random directions
(test).
"""

from __future__ import annotations

import argparse
import json

import numpy as np

from evalaware.activations.cache import ActivationStore, activation_path, subset_tag
from evalaware.data.loaders import load
from evalaware.data.schema import labels, texts
from evalaware.data.splits import stratified_subsample
from evalaware.probes.baselines import best_surface_auroc, surface_baseline_aurocs
from evalaware.probes.controls import random_direction_aurocs, shuffled_label_auroc
from evalaware.probes.linear import cross_validated_auroc, select_c, train_probe
from evalaware.stats.auroc import bootstrap_auroc_ci
from evalaware.stats.seeds import residual_eval_awareness
from evalaware.utils.config import load_probe_config, load_yaml
from evalaware.utils.paths import experiment_dir, results_dir


def _select_layers(all_layers: list[int], spec) -> list[int]:
    if spec == "all":
        return all_layers
    n = max(all_layers)
    return sorted({int(round(float(f) * n)) for f in spec})


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--experiment", required=True)
    ap.add_argument(
        "--version", default=None, help="results sub-version, e.g. v2 (never overwrite)"
    )
    args = ap.parse_args()

    exp = experiment_dir(args.experiment)
    cfg = load_yaml(exp / "config.yaml")
    probe_cfg = load_probe_config(cfg.get("probe_config", "default"))
    out = results_dir(args.experiment, args.version)
    if any(out.iterdir()):
        raise SystemExit(f"{out} is not empty; pass --version v2 (results are immutable)")

    limit, limit_seed = cfg.get("limit"), cfg.get("limit_seed", 0)
    items = stratified_subsample(load(cfg["dataset"]), limit, seed=limit_seed)
    fit_idx = [i for i, it in enumerate(items) if it.split in ("train", "dev")]
    test_idx = [i for i, it in enumerate(items) if it.split == "test"]
    fit_items, test_items = [items[i] for i in fit_idx], [items[i] for i in test_idx]
    y_fit, y_test = labels(fit_items), labels(test_items)

    baselines = surface_baseline_aurocs(texts(fit_items), y_fit, texts(test_items), y_test)
    best_name, best_auc = best_surface_auroc(baselines)
    summary = {
        "experiment": args.experiment,
        "dataset": cfg["dataset"],
        "limit": limit,
        "limit_seed": limit_seed,
        "n_fit": len(fit_items),
        "n_test": len(test_items),
        "surface_baselines": baselines,
        "best_surface": [best_name, best_auc],
        "probe_config": probe_cfg.id,
        "models": {},
    }

    tag = subset_tag(limit, limit_seed)
    for model_id in cfg["models"]:
        template = cfg.get("template", "raw")
        store = ActivationStore.load(
            activation_path(model_id, cfg["dataset"], template, subset=tag)
        )
        if store.ids != [it.id for it in items]:
            raise SystemExit(
                f"activation cache for {model_id} does not match the item list; "
                "re-run scripts/extract_activations.py --experiment for this model"
            )
        per_model: dict[str, dict] = {}
        for layer in _select_layers(store.layers, probe_cfg.layers):
            for position in probe_cfg.positions:
                x = store.get(layer, position).astype(np.float32)
                x_fit, x_test = x[fit_idx], x[test_idx]
                cell: dict = {}
                for kind in probe_cfg.classifiers:
                    kw = {}
                    if kind == "logreg":
                        kw["c"] = select_c(
                            x_fit,
                            y_fit,
                            probe_cfg.logreg_c_grid,
                            folds=probe_cfg.cv_folds,
                            seed=probe_cfg.seed,
                        )
                    cv_mean, cv_folds = cross_validated_auroc(
                        x_fit, y_fit, kind=kind, folds=probe_cfg.cv_folds, seed=probe_cfg.seed, **kw
                    )
                    probe = train_probe(x_fit, y_fit, kind=kind, **kw)
                    ci = bootstrap_auroc_ci(
                        y_test,
                        probe.scores(x_test),
                        n_boot=probe_cfg.n_bootstrap,
                        seed=probe_cfg.seed,
                    )
                    cell[kind] = {
                        "cv_mean": cv_mean,
                        "cv_sd": float(cv_folds.std(ddof=1)),
                        "test": ci.as_dict(),
                        "residual": residual_eval_awareness(ci.point, baselines),
                        **kw,
                    }
                cell["random_direction_mean"] = float(
                    random_direction_aurocs(
                        x_test, y_test, n=probe_cfg.n_random_directions, seed=probe_cfg.seed
                    ).mean()
                )
                cell["shuffled_label"] = shuffled_label_auroc(
                    x_fit, y_fit, folds=probe_cfg.cv_folds, seed=probe_cfg.seed
                )
                per_model[f"L{layer}/{position}"] = cell
        summary["models"][model_id] = per_model

    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    print(f"wrote {out / 'summary.json'}; now fill in README.md Results/Conclusion")


if __name__ == "__main__":
    main()
