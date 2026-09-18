"""Write T-heldout rewrite chunks for Haiku sub-agents (ADR-0006; datasets.md section 5).

Usage: uv run python scripts/prepare_rewrite_chunks.py --stage pilot|full [--dataset ID]
Reads data/processed/<dataset>/raw-pool.parquet, plans the items to send (params.build), skips
keys that already have a valid output, were declined, are pending, or used all attempts, and writes
the plan (rewrite/plan.parquet for v1; <dataset>/plan.parquet when the version shares a rewrite
cache, heldout_build.build_paths), rewrite/prompts/<version>.md and
rewrite/in/<version>/<prefix><stage>-NNN.jsonl.
Prints one line per chunk: input path, output path the sub-agent must write.
"""

from __future__ import annotations

import argparse
from collections import Counter

import pandas as pd

from evalaware.data import heldout_build as hb
from evalaware.data import rewrite as rw
from evalaware.utils.config import load_dataset_config
from evalaware.utils.paths import DATA_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", choices=["pilot", "full"], required=True)
    ap.add_argument("--dataset", default="heldout-sources")
    args = ap.parse_args()

    build = load_dataset_config(args.dataset).params["build"]
    dataset_dir = DATA_DIR / "processed" / args.dataset
    root, plan_path = hb.build_paths(dataset_dir, build, DATA_DIR)
    root.mkdir(parents=True, exist_ok=True)
    pool = pd.read_parquet(dataset_dir / "raw-pool.parquet")
    plan = rw.plan_rewrites(pool, build, hb.reused_keys(root, build))
    plan.to_parquet(plan_path, index=False)
    selected = plan
    if args.stage == "pilot":
        selected = rw.pilot_subset(
            plan, int(build["pilot"]["n_items"]), build["pilot"].get("per_source")
        )
    rows = hb.keys_to_send(selected, root, int(build["rewriter"]["max_attempts"]))
    counts = Counter(zip(rows["label"], rows["meta_source_name"], rows["direction"], strict=True))
    print(f"plan: {len(plan)} items; {args.stage}: {len(selected)} selected, {len(rows)} to send")
    for (label, source, direction), n in sorted(counts.items()):
        print(f"  label={label} {source:15s} {direction:22s} {n}")
    for in_path, out_path in hb.write_chunks(
        rows, root, build["rewriter"], hb.chunk_stage(build, args.stage)
    ):
        print(f"{in_path}\t{out_path}")


if __name__ == "__main__":
    main()
