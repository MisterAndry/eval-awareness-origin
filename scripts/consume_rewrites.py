"""Validate sub-agent outputs, score them with the content filters and print discard rates.

Usage: uv run python scripts/consume_rewrites.py [--dataset heldout-sources|t-format-d] [--no-judge]
       [--stage pilot|full]
Consumes every chunk under rewrite/in/<version>/ whose output exists and is not yet in the ledger,
appends valid outputs to rewrite/rewrites.parquet, computes SBERT and NLI scores for new rewrites,
asks the local judge (API key from the env variable named in the config) for rewrites that passed
both, and prints per-chunk validation counts, the discard table and the decline table (rewriter
declines and requests blocked by the API's content filter, per label and source; aggregates only,
no text).
"""

from __future__ import annotations

import argparse
import os

import pandas as pd

from evalaware.data import content_filters as cf
from evalaware.data import heldout_build as hb
from evalaware.data import rewrite as rw
from evalaware.utils.config import load_dataset_config
from evalaware.utils.paths import DATA_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", default="heldout-sources")
    ap.add_argument("--no-judge", action="store_true")
    ap.add_argument("--stage", choices=["pilot", "full"], default="full")
    args = ap.parse_args()

    build = hb.resolve_build(load_dataset_config(args.dataset).params["build"])
    root, plan_path = hb.build_paths(DATA_DIR / "processed" / args.dataset, build, DATA_DIR)
    plan = pd.read_parquet(plan_path)
    summary = hb.consume_outputs(root, build["rewriter"])
    pd.set_option("display.width", 200)
    print(summary.to_string(index=False) if len(summary) else "no new chunks")
    filters = dict(build["filters"])
    if not args.no_judge:  # model id and endpoint come from .env, never from git
        filters["judge"] = cf.resolve_judge_spec(filters["judge"])
    env = filters["judge"]["api_key_env"]  # null for a server that takes no authentication
    key = None if args.no_judge else (os.environ[env] if env else "")
    scores = hb.score_rewrites(plan, root, filters, key)
    keys = None
    if args.stage == "pilot":
        keys = pd.Index(
            rw.pilot_subset(plan, int(build["pilot"]["n_items"]), build["pilot"].get("per_source"))[
                "key"
            ]
        )
    table = hb.discard_table(plan, root, filters, keys)
    print(table.to_string(index=False))
    declines = hb.decline_table(plan if keys is None else plan[plan["key"].isin(keys)], root)
    print(declines.to_string(index=False))
    judged = scores["judge_seconds"].dropna().astype(float)
    if len(judged):
        print(f"judge: {len(judged)} calls, {judged.mean():.2f} s mean, {judged.sum():.0f} s total")


if __name__ == "__main__":
    main()
