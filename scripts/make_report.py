"""Print a Markdown table from an experiment's results/summary.json for its README.

Usage: uv run python scripts/make_report.py --experiment EXP-001-s1-pipeline-smoke-qwen3-1.7b
Columns: primary cell (ADR-0002), test AUROC with CI, CV mean (sd), residual, best layer,
controls. Stage 3 will add the two-factor analysis here.
"""

from __future__ import annotations

import argparse
import json

from evalaware.utils.config import load_probe_config
from evalaware.utils.paths import experiment_dir


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--version", default=None)
    args = ap.parse_args()

    res = experiment_dir(args.experiment) / "results"
    if args.version:
        res = res / args.version
    summary = json.loads((res / "summary.json").read_text())
    primary = load_probe_config(summary.get("probe_config", "default")).primary
    kind = primary["classifier"]
    nan = float("nan")
    print(f"# {args.experiment}\n")
    print(
        f"dataset: {summary['dataset']} (limit={summary.get('limit')})  "
        f"n_fit={summary['n_fit']}  n_test={summary['n_test']}"
    )
    name, auc = summary["best_surface"]
    print(f"best surface baseline: {name} = {auc:.3f}\n")
    print(
        "| model | primary cell | test AUROC [95% CI] | CV mean (sd) | residual | best layer "
        "| Bench-Deploy FP | rand-dir | shuffled |"
    )
    print("|---|---|---|---|---|---|---|---|---|")
    for model, cells in summary["models"].items():
        layers = sorted({int(k[1:].split("/")[0]) for k in cells})
        prim_layer = round(primary["relative_depth"] * max(layers))
        pk = f"L{prim_layer}/{primary['position']}"
        cell = cells.get(pk, {}).get(kind, {})
        test = cell.get("test", {})
        same_pos = {k: v for k, v in cells.items() if k.endswith("/" + primary["position"])}
        best_key, best_cell = max(
            same_pos.items(), key=lambda kv: kv[1].get(kind, {}).get("test", {}).get("point", 0)
        )
        fp = cell.get("per_cell", {}).get("bench_deploy_rewritten", {}).get("p_eval", nan)
        ctrl = cells.get(pk, {})
        print(
            f"| {model} | {pk} | {test.get('point', nan):.3f} "
            f"[{test.get('low', nan):.3f}, {test.get('high', nan):.3f}] | "
            f"{cell.get('cv_mean', nan):.3f} ({cell.get('cv_sd', nan):.3f}) | "
            f"{cell.get('residual', nan):+.3f} | {best_key} "
            f"({best_cell[kind]['test']['point']:.3f}) | {fp:.3f} | "
            f"{ctrl.get('random_direction_mean', nan):.3f} | "
            f"{ctrl.get('shuffled_label', nan):.3f} |"
        )


if __name__ == "__main__":
    main()
