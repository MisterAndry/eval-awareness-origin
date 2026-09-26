"""Seeded spot re-extraction of the legacy caches an experiment reuses (ADR-0012 R5).

Usage:
  uv run python scripts/check_cache_spot.py --experiment EXP-003-s1-qwen3-base-vs-post
      # every cache of the config's `spot_check.caches` -> results/spot-check/report.json
  uv run python scripts/check_cache_spot.py --experiment EXP-003-s1-qwen3-base-vs-post \
      --model olmo3-7b-base --dataset heldout-sources-v2 --out <file> --label "descriptive ..."
      # the same check on another cache, with the config's settings (descriptive numbers)
Reads the `template`, `probe_config` and `spot_check` blocks of experiments/<id>/config.yaml
({n_batches, seed, device, tolerance: {rel_l2_max, cosine_min}, caches: [{model, dataset}]}).
Each cache is validated against its pinned set, model config and the probe config's max length
(activations.cache.validate_store), then evalaware.activations.spot_check.spot_check_cache
re-extracts the items of n_batches seeded extraction batches with the recorded batch size and
layers and compares every stored array. With --compare-model the fresh arrays of --model are
compared with the cache of --compare-model instead (a different checkpoint on the same items: the
descriptive size of a wrong-cache difference). Exits non-zero if any cache fails its tolerance;
the run session then stops without a branch. Nothing here reads a label or a score.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import time
from pathlib import Path

import numpy as np

from evalaware.activations.cache import activation_path
from evalaware.activations.extract import extract_residual
from evalaware.activations.spot_check import spot_check_cache
from evalaware.data.loaders import load
from evalaware.utils.config import load_model_config, load_probe_config, load_yaml
from evalaware.utils.paths import experiment_dir, results_dir


def _round(obj):  # noqa: ANN001, ANN202
    if isinstance(obj, float):
        return float(f"{obj:.6g}")
    if isinstance(obj, dict):
        return {str(k): _round(v) for k, v in obj.items()}
    if isinstance(obj, list | tuple):
        return [_round(v) for v in obj]
    return obj


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--model", default=None, help="one cache instead of spot_check.caches")
    ap.add_argument("--dataset", default=None)
    ap.add_argument("--compare-model", default=None, help="compare with this model's cache")
    ap.add_argument("--out", type=Path, default=None, help="report file outside results/")
    ap.add_argument("--label", default=None, help="what the --out report is")
    args = ap.parse_args()
    if bool(args.model) != bool(args.dataset):
        raise SystemExit("pass --model with --dataset")
    if (args.model or args.compare_model) and args.out is None:
        raise SystemExit("a check outside spot_check.caches writes only with --out")

    cfg = load_yaml(experiment_dir(args.experiment) / "config.yaml")
    spec = cfg["spot_check"]
    probe = load_probe_config(cfg.get("probe_config", "default"))
    template = cfg.get("template", "raw")
    tol = spec["tolerance"]
    caches = (
        [{"model": args.model, "dataset": args.dataset}] if args.model else list(spec["caches"])
    )

    loaded: dict[str, list] = {}
    reports = []
    for c in caches:
        dataset = c["dataset"]
        loaded.setdefault(dataset, load(dataset))
        items = loaded[dataset]
        model_cfg = load_model_config(c["model"])
        cache_model = args.compare_model or c["model"]
        path = activation_path(cache_model, dataset, template)
        t0 = time.time()
        extract = extract_residual
        if args.compare_model:
            # validate the other cache as its own, then compare its rows with the fresh arrays
            other = load_model_config(args.compare_model)

            def extract(_cfg, texts, _model_cfg=model_cfg, **kw):  # noqa: ANN001, ANN202
                return extract_residual(_model_cfg, texts, **kw)

            model_cfg = other
        report = spot_check_cache(
            path,
            items=items,
            model_cfg=model_cfg,
            template=template,
            max_length=probe.max_length,
            positions=probe.positions,
            n_batches=spec["n_batches"],
            seed=spec["seed"],
            rel_l2_max=tol["rel_l2_max"],
            cosine_min=tol["cosine_min"],
            device=spec.get("device"),
            extract=extract,
        )
        report["model"] = c["model"]
        report["dataset"] = dataset
        if args.compare_model:
            report["compared_with"] = args.compare_model
        report["seconds"] = round(time.time() - t0, 1)
        rel = [r["rel_l2_max"] for r in report["per_key"].values()]
        report["rel_l2_max_quantiles"] = dict(
            zip(("p50", "p90", "max"), np.quantile(rel, [0.5, 0.9, 1.0]).tolist(), strict=True)
        )
        v = report["verdict"]
        state = "pass" if v["passes"] else "FAIL"
        print(
            f"{state} {c['model']}/{dataset} vs {cache_model} cache: worst rel L2 "
            f"{v['worst_rel_l2']['value']:.3g} ({v['worst_rel_l2']['key']}), worst cosine "
            f"{v['worst_cosine']['value']:.6f}, {report['n_rows']} rows"
        )
        reports.append(report)

    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    out = {
        "experiment": args.experiment,
        "label": args.label,
        "commit": commit,
        "spot_check": spec,
        "caches": reports,
        "passes": all(r["verdict"]["passes"] for r in reports),
    }
    if args.out is not None:
        target = args.out
        target.parent.mkdir(parents=True, exist_ok=True)
    else:
        target = results_dir(args.experiment, "spot-check") / "report.json"
    if target.exists():
        raise SystemExit(f"{target} exists: results are immutable")
    target.write_text(json.dumps(_round(out), indent=1) + "\n")
    print(f"wrote {target}")
    if not out["passes"]:
        raise SystemExit("spot re-extraction outside tolerance: stop, no branch")


if __name__ == "__main__":
    main()
