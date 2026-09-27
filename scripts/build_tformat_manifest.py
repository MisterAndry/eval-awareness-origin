"""Assemble a T-format partition from filtered rewrites (ADR-0016; datasets.md 2.6, 5.3).

Usage: uv run python scripts/build_tformat_manifest.py --dataset t-format-d
Reads the pinned plan, rewrites.parquet and scores.parquet of the shared cache; keeps renderings
that passed every filter and exclusion (heldout_build.kept_items); keeps a format pair only if
both b and f passed and a null pair only if f and f1 passed (tformat.accept_pairs); no length
matching. Writes under data/processed/<dataset>/ (gitignored): manifest.parquet,
manifest-report.json (version digest, exact fingerprint, sizes, precision gate, length summary,
discards; no text) and sft-exclusion.csv (originals and renderings, both labels). Pin the printed
digests in the config afterwards.
"""

from __future__ import annotations

import argparse
import json

import pandas as pd

from evalaware.data import content_filters as cf
from evalaware.data import heldout_build as hb
from evalaware.data import tformat as tf
from evalaware.data.schema import exact_items_sha256
from evalaware.utils.config import load_dataset_config
from evalaware.utils.paths import DATA_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", default="t-format-d")
    args = ap.parse_args()

    cfg = load_dataset_config(args.dataset)
    build = hb.resolve_build(cfg.params["build"])
    plan = pd.read_parquet(DATA_DIR / build["plan"]["path"])
    if tf.plan_sha256(plan) != build["plan"]["sha256"]:
        raise SystemExit(f"plan digest differs from the pinned one ({cfg.id}.yaml)")
    root = DATA_DIR / build["rewrite_root"]
    filters = build["filters"]
    kept = hb.kept_items(plan, root, filters)
    accepted = tf.accept_pairs(kept, cfg.id, int(build["seed"]))
    judge = cf.resolve_judge_spec(filters["judge"])  # model id from .env, never from git
    manifest = tf.manifest_frame(accepted, build["rewriter"], judge)
    tf.check_manifest_structure(manifest, cfg.params["labels"])
    report = {
        "dataset": cfg.id,
        "plan_sha256": build["plan"]["sha256"],
        "manifest_sha256": tf.tformat_manifest_sha256(manifest),
        "exact_sha256": exact_items_sha256(tf.manifest_items(manifest, cfg.id)),
        "renderings_kept_after_filters": len(kept),
        "sizes": tf.size_report(manifest, cfg.params["labels"], cfg.params.get("targets")),
        "lengths": tf.length_report(manifest),
        "discards_by_cell": hb.discard_table(plan, root, filters).to_dict("records"),
    }
    out = DATA_DIR / "processed" / cfg.id
    manifest.to_parquet(out / "manifest.parquet", index=False)
    tf.sft_exclusion_frame(manifest).to_csv(out / "sft-exclusion.csv", index=False)
    (out / "manifest-report.json").write_text(json.dumps(report, indent=1, default=str) + "\n")
    keys = ("manifest_sha256", "exact_sha256", "sizes")
    print(json.dumps({k: report[k] for k in keys}, indent=1))


if __name__ == "__main__":
    main()
