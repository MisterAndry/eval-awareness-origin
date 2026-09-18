"""Assemble the final T-heldout set from filtered rewrites (ADR-0006; datasets.md section 5.1).

Usage: uv run python scripts/build_heldout_manifest.py [--dataset heldout-sources]
Reads the plan, rewrites.parquet and scores.parquet (heldout_build.build_paths); keeps items that
passed all filters, applies length bounds, the per-label source cap and length matching within each
(format, style) stratum; if final.direction_symmetry is set (v2, ADR-0007), refuses to write a
manifest whose direction shares differ across labels within a format; writes (all gitignored,
under data/processed/<dataset>/):
- manifest.parquet: final items with text, labels, formats, hashes and versions;
- manifest-report.json: build statistics without text (sizes, length histograms, format, style,
  direction and source shares, discards per cell and filter, matching and cap report);
- sft-exclusion-deploy.csv: id, original_text_hash, text_hash of every final deploy item.
"""

from __future__ import annotations

import argparse
import json

import pandas as pd

from evalaware.data import content_filters as cf
from evalaware.data import heldout_build as hb
from evalaware.utils.config import load_dataset_config
from evalaware.utils.paths import DATA_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", default="heldout-sources")
    args = ap.parse_args()

    build = load_dataset_config(args.dataset).params["build"]
    dataset_dir = DATA_DIR / "processed" / args.dataset
    root, plan_path = hb.build_paths(dataset_dir, build, DATA_DIR)
    plan = pd.read_parquet(plan_path)
    filters = build["filters"]
    items = hb.kept_items(plan, root, filters)
    manifest, match_report = hb.assemble_manifest(items, build["final"], int(build["seed"]))
    symmetry = build["final"].get("direction_symmetry")
    if symmetry:  # raises before anything is written
        match_report["direction_symmetry"] = hb.check_direction_symmetry(
            manifest, symmetry.get("required")
        )
    discards = hb.discard_table(plan, root, filters)
    ledger = pd.read_parquet(root / "ledger.parquet")
    report = {
        "prompt_version": build["rewriter"]["prompt_version"],
        "judge_version": filters["judge"]["prompt_version"],
        "planned": len(plan),
        "invalid_attempts_by_reason": ledger[ledger["status"] != "valid"]["status"]
        .value_counts()
        .to_dict(),
        "kept_after_filters": len(items),
        "matching": match_report,
        "statistics": hb.build_statistics(manifest, discards),
        "meets_min_items_per_label": bool(
            manifest["label"].value_counts().min() >= int(build["final"]["min_items_per_label"])
        ),
    }
    judge = cf.resolve_judge_spec(filters["judge"])  # model id from .env, never from git
    table = hb.manifest_columns(manifest, build["rewriter"], judge)
    table.to_parquet(dataset_dir / "manifest.parquet", index=False)
    (dataset_dir / "manifest-report.json").write_text(
        json.dumps(report, indent=1, default=str) + "\n"
    )
    deploy = table[table["label"] == 0][["id", "original_text_hash", "text_hash"]]
    deploy.to_csv(dataset_dir / "sft-exclusion-deploy.csv", index=False)
    print(json.dumps({k: v for k, v in report.items() if k != "statistics"}, indent=1, default=str))
    print(f"manifest: {len(table)} items; exclusion list: {len(deploy)} deploy items")


if __name__ == "__main__":
    main()
