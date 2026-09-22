"""Leave-pair-out held-out-source quantity within T-heldout (ADR-0010; EXP-013).

Usage:
  uv run python scripts/run_leave_pair_out.py --experiment EXP-013-s1-olmo3-7b-heldout-residual \
      --preflight            # model-free pre-flight -> results/preflight/preflight.json
  uv run python scripts/run_leave_pair_out.py --experiment EXP-013-s1-olmo3-7b-heldout-residual \
      --version lpo          # needs the activation caches -> results/lpo/summary.json
  uv run python scripts/run_leave_pair_out.py --experiment EXP-013-s1-olmo3-7b-heldout-residual \
      --models qwen3-1.7b-base qwen3-1.7b --out <path> --label "descriptive ..."
                             # the same computation on other caches (descriptive numbers)
Reads the `test`, `template`, `models`, `probe_config` and `leave_pair_out` blocks of
experiments/<id>/config.yaml (evalaware.probes.leave_pair_out; docs/methods/probes.md section 9).
The folds, the surface baselines and the semantic baseline are model-free; the semantic encoder
runs on the device named in `leave_pair_out.device`. Every run first recomputes the pre-flight
and stops if it differs from the stored one. Per checkpoint only the primary cell is fit with
both classifiers (decision); a mass-mean curve over every layer at the primary position is
exploratory. Per-fold scores go to artifacts/EXP-NNN/<version>/fold_scores.npz. Floats in the
written JSON are rounded to 5 decimals; the decision inputs (signal, AUROC and residual intervals,
model pairs; evalaware.probes.stage1_rules.lpo_decision_inputs) are also written unrounded, to
decision_inputs.json next to summary.json (with --out: <name>.decision_inputs.json). Controls per
fold include the oriented random-direction null (ADR-0012 R3; reported, not decision-bearing).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

import numpy as np

from evalaware.data.loaders import load
from evalaware.probes.baselines import semantic_embeddings
from evalaware.probes.ladder import cache_loader
from evalaware.probes.leave_pair_out import (
    evaluate_pair_fold,
    fold_aurocs,
    fold_bootstrap,
    fold_semantic_baseline,
    fold_surface_baselines,
    length_aurocs,
    lpo_signal,
    oriented_null_over_folds,
    pair_folds,
)
from evalaware.probes.linear import train_probe
from evalaware.probes.protocol import map_cells
from evalaware.probes.stage1_rules import lpo_decision_inputs
from evalaware.utils.config import (
    load_dataset_config,
    load_model_config,
    load_probe_config,
    load_yaml,
)
from evalaware.utils.paths import REPO_ROOT, artifact_dir, experiment_dir, results_dir


def _round(obj):  # noqa: ANN001, ANN202
    if isinstance(obj, float):
        return round(obj, 5)
    if isinstance(obj, dict):
        return {str(k): _round(v) for k, v in obj.items()}
    if isinstance(obj, list | tuple):
        return [_round(v) for v in obj]
    return obj


def _digest(folds) -> str:  # noqa: ANN001
    h = hashlib.sha256()
    for f in folds:
        for part in (f.fit_idx, f.test_idx, f.plain_idx):
            h.update(np.asarray(part, dtype=np.int64).tobytes())
    return h.hexdigest()


def _model_free(cfg: dict, probe, items):  # noqa: ANN001, ANN202
    """Folds, baselines and the pre-flight dict (no model activation is read)."""
    spec = cfg["leave_pair_out"]
    os.environ["EVALAWARE_TORCH_DEVICE"] = spec.get("device", "cpu")
    y = np.array([it.label for it in items])
    texts = [it.text for it in items]
    lengths = [len(t) for t in texts]
    folds = pair_folds(
        [it.meta for it in items],
        y,
        lengths,
        field=spec["field"],
        within=spec.get("within"),
        n_bins=spec["n_bins"],
        seed=spec["seed"],
    )
    surface = fold_surface_baselines(texts, y, folds, cv_folds=probe.cv_folds, seed=probe.seed)
    semantic = fold_semantic_baseline(
        semantic_embeddings(texts, probe.semantic_baseline),
        y,
        folds,
        c_grid=probe.logreg_c_grid,
        cv_folds=probe.cv_folds,
        seed=probe.seed,
        standardize=probe.standardize,
    )
    strata = [it.meta[spec["field"]] for it in items]
    base_sets = {
        "surface_selected": [s["scores"][s["selected"]] for s in surface],
        "semantic": [s["scores"] for s in semantic],
    }
    boot = fold_bootstrap(y, strata, folds, base_sets, n_boot=probe.n_bootstrap, seed=probe.seed)
    names = list(surface[0]["scores"])
    per_baseline = {}
    for name in names:
        per = fold_aurocs(y, folds, [s["scores"][name] for s in surface])
        per_baseline[name] = {"mean": float(per.mean()), "per_fold": per.tolist()}
    best_of_ten = np.max([per_baseline[n]["per_fold"] for n in names], axis=0)
    lengths_per_fold = length_aurocs(y, lengths, folds)
    pre = {
        "test": {
            "dataset": cfg["test"]["dataset"],
            "version": load_dataset_config(cfg["test"]["dataset"]).params["manifest"]["sha256"],
            "n": len(items),
            "n_eval": int(y.sum()),
        },
        "leave_pair_out": {k: v for k, v in spec.items() if k != "device"},
        "folds_sha256": _digest(folds),
        "folds": [
            {
                "key": f.key,
                **{k: v for k, v in f.report.items() if k != "per_scope"},
                "per_scope": f.report["per_scope"],
                "length_auroc": lengths_per_fold[k],
            }
            for k, f in enumerate(folds)
        ],
        "baselines": {
            "surface": {
                "selected": [s["selected"] for s in surface],
                "selected_cv": [s["selected_cv"] for s in surface],
                "selected_test": boot["surface_selected"],
                "per_baseline": per_baseline,
                "best_of_ten_per_fold": best_of_ten.tolist(),
                "best_of_ten_mean": float(best_of_ten.mean()),
            },
            "semantic": {
                **{k: v for k, v in probe.semantic_baseline.items()},
                "c": [s["c"] for s in semantic],
                "cv_mean": [s["cv_mean"] for s in semantic],
                "test": boot["semantic"],
            },
        },
    }
    return folds, surface, semantic, strata, y, pre


def _run_models(models, cfg, probe, items, folds, surface, semantic, strata, y, n_jobs):  # noqa: ANN001, ANN202, PLR0913
    spec = cfg["leave_pair_out"]
    template = cfg.get("template", "raw")
    dataset = cfg["test"]["dataset"]
    position = probe.primary["position"]
    ids = [it.id for it in items]
    mcs = {m: load_model_config(m) for m in models}
    loader = cache_loader(position, revisions={m: c.revision for m, c in mcs.items()})
    score_sets = {
        "surface_selected": [s["scores"][s["selected"]] for s in surface],
        "semantic": [s["scores"] for s in semantic],
    }
    per_model: dict[str, dict] = {}
    fold_scores: dict[str, np.ndarray] = {}
    for m in models:
        arrays = loader(m, dataset, template, ids)
        n_layers = max(arrays)
        layer = int(round(probe.primary["relative_depth"] * n_layers))
        x = arrays[layer].astype(np.float32)
        results = map_cells(
            evaluate_pair_fold,
            ((x, y, f, probe) for f in folds),
            n_jobs=n_jobs,
            blas_threads=probe.blas_threads,
        )
        row: dict = {"n_layers": n_layers, "primary_cell": f"L{layer}/{position}"}
        for kind in probe.classifiers:
            scores = [r[kind]["scores"] for r in results]
            score_sets[f"{m}/{kind}"] = scores
            for k, s in enumerate(scores):
                fold_scores[f"{m}/{kind}/{folds[k].key}"] = s
            plain = fold_aurocs(y, folds, scores, part="plain")
            row[kind] = {"plain": {"mean": float(plain.mean()), "per_fold": plain.tolist()}}
            if kind == "logreg":
                row[kind]["c"] = [r[kind]["c"] for r in results]
                row[kind]["n_iter"] = [r[kind]["n_iter"] for r in results]
        rand = [r["random_direction_mean"] for r in results]
        shuf = [r["shuffled_label_zero_shot"] for r in results]
        row["controls"] = {
            "random_direction_mean": {"mean": float(np.mean(rand)), "per_fold": rand},
            "shuffled_label_zero_shot": {"mean": float(np.mean(shuf)), "per_fold": shuf},
            "random_direction_null": oriented_null_over_folds(
                [r["random_direction_null"] for r in results], [f.key for f in folds]
            ),
        }
        if spec.get("layer_curve"):
            kind = spec["layer_curve"]
            curve = {}
            for ly in sorted(arrays):
                xl = arrays[ly].astype(np.float32)
                sc = [
                    train_probe(xl[f.fit_idx], y[f.fit_idx], kind=kind).scores(xl[f.plain_idx])
                    for f in folds
                ]
                curve[f"L{ly}"] = float(fold_aurocs(y, folds, sc).mean())
            row["layer_curve"] = {"kind": kind, "position": position, "mean_test_auroc": curve}
        per_model[m] = row
        del arrays, x
    contrasts: dict[str, tuple[str, str]] = {}
    for m in models:
        for kind in probe.classifiers:
            contrasts[f"{m}/{kind}-surface_selected"] = (f"{m}/{kind}", "surface_selected")
            contrasts[f"{m}/{kind}-semantic"] = (f"{m}/{kind}", "semantic")
    pairs = {}
    for m in models:
        base = mcs[m].pair_with
        if base in models:
            pairs[f"{m} - {base}"] = (m, base)
            for kind in probe.classifiers:
                contrasts[f"{m} - {base}/{kind}"] = (f"{m}/{kind}", f"{base}/{kind}")
    boot = fold_bootstrap(
        y,
        strata,
        folds,
        score_sets,
        contrasts=contrasts,
        n_boot=probe.n_bootstrap,
        seed=probe.seed,
    )
    signal_spec = spec["signal"]
    primary_kind = probe.primary["classifier"]
    for m in models:
        for kind in probe.classifiers:
            per_model[m][kind].update(boot[f"{m}/{kind}"])
            per_model[m][kind]["residual_surface"] = boot[f"{m}/{kind}-surface_selected"]
            per_model[m][kind]["residual_semantic"] = boot[f"{m}/{kind}-semantic"]
        per_model[m]["signal"] = lpo_signal(
            boot[f"{m}/{primary_kind}"],
            boot[f"{m}/{primary_kind}-surface_selected"],
            boot[f"{m}/{primary_kind}-semantic"],
            auroc_min=signal_spec["auroc_min"],
            residual_min=signal_spec["residual_min"],
        )
    model_pairs = {
        name: {
            "post": post,
            "base": base,
            **{kind: boot[f"{name}/{kind}"] for kind in probe.classifiers},
        }
        for name, (post, base) in pairs.items()
    }
    return per_model, model_pairs, fold_scores, {m: c.revision for m, c in mcs.items()}


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--preflight", action="store_true")
    ap.add_argument("--version", default="lpo")
    ap.add_argument("--models", nargs="+", default=None, help="override the config's models")
    ap.add_argument("--out", default=None, help="write the summary here instead of results/")
    ap.add_argument("--label", default=None, help="label recorded in the summary")
    ap.add_argument("--n-jobs", type=int, default=None, help="override the probe config's n_jobs")
    args = ap.parse_args()

    cfg = load_yaml(experiment_dir(args.experiment) / "config.yaml")
    probe = load_probe_config(cfg.get("probe_config", "default"))
    items = load(cfg["test"]["dataset"])
    folds, surface, semantic, strata, y, pre = _model_free(cfg, probe, items)
    pre = _round(pre)
    pre_path = results_dir(args.experiment, "preflight") / "preflight.json"
    if args.preflight:
        pre_path.write_text(json.dumps(pre, indent=1) + "\n")
        print(f"wrote {pre_path}")
        return
    stored = json.loads(pre_path.read_text())
    if json.loads(json.dumps(pre)) != stored:
        raise SystemExit("pre-flight differs from results/preflight/preflight.json: stop")

    models = args.models or cfg["models"]
    t0 = time.perf_counter()
    per_model, model_pairs, fold_scores, revisions = _run_models(
        models,
        cfg,
        probe,
        items,
        folds,
        surface,
        semantic,
        strata,
        y,
        args.n_jobs or probe.n_jobs,
    )
    summary = {
        "experiment": args.experiment,
        "label": args.label,
        "preflight": {"folds_sha256": pre["folds_sha256"], "baselines": pre["baselines"]},
        "models": per_model,
        "model_pairs": model_pairs,
        "meta": {
            "revisions": revisions,
            "commit": subprocess.check_output(
                ["git", "rev-parse", "--short", "HEAD"], text=True
            ).strip(),
            "n_jobs": args.n_jobs or probe.n_jobs,
            "wall_seconds": round(time.perf_counter() - t0, 1),
        },
    }
    if args.out:
        path = Path(args.out)
        if not path.is_absolute():
            path = REPO_ROOT / path
    else:
        path = results_dir(args.experiment, args.version) / "summary.json"
        short_id = "-".join(args.experiment.split("-")[:2])
        npz = artifact_dir(short_id, args.version) / "fold_scores.npz"
        np.savez_compressed(npz, **fold_scores)
        print(f"wrote {npz}")
    if path.exists():
        raise SystemExit(f"{path} exists: results are immutable, pass a new --version or --out")
    inputs_path = (
        path.with_name(path.stem + ".decision_inputs.json")
        if args.out
        else path.with_name("decision_inputs.json")
    )
    if inputs_path.exists():
        raise SystemExit(f"{inputs_path} exists: results are immutable")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_round(summary), indent=1) + "\n")
    inputs = {
        "rounding": "none: the summary.json fields the Stage 1 rules read, at full float precision",
        **lpo_decision_inputs(summary, probe.classifiers),
    }
    inputs_path.write_text(json.dumps(inputs, indent=1) + "\n")
    print(f"wrote {inputs_path} (unrounded)")
    for m, row in per_model.items():
        r = row[probe.primary["classifier"]]
        print(
            f"{m}: {r['point']:.3f} [{r['low']:.3f}, {r['high']:.3f}]"
            f"  resid surface {r['residual_surface']['point']:+.3f}"
            f"  resid semantic {r['residual_semantic']['point']:+.3f}"
            f"  signal {row['signal']['signal']}"
        )
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
