"""Write the model-free rewrite plan of a T-format partition (ADR-0016; datasets.md 2.6, 5.3).

Usage: uv run python scripts/plan_tformat.py --dataset t-format-d | t-format-c
Plans every rendering request (b, f, and f1 for the paraphrase-null subset) of the partition's
originals (D: the T-heldout v2 originals; C: fresh originals chosen from the pinned candidate pool
after the exclusions, tformat.plan_partition), counts the requests without a valid output in the
shared rewrite cache, checks that the cache still renders every v2 half as its manifest text (D),
and writes under data/processed/<dataset>/ (gitignored): plan.parquet, plan-report.json (digest
and counts; for C also the per-source selection funnel, the digest of the freshness reference,
which leaves out C's own chunks, and the sizing figures; no text) and sft-exclusion.csv (every
planned original, both labels: id and text hash). Sends nothing and scores nothing. Prints the
report; pin its plan_sha256 in the config.
"""

from __future__ import annotations

import argparse
import json

import pandas as pd

from evalaware.data import heldout_build as hb
from evalaware.data import tformat as tf
from evalaware.utils.config import load_dataset_config
from evalaware.utils.paths import DATA_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", default="t-format-d")
    args = ap.parse_args()

    cfg = load_dataset_config(args.dataset)
    build = hb.resolve_build(cfg.params["build"])
    plan, _, selection = tf.plan_partition(cfg.params, build, DATA_DIR)
    root = DATA_DIR / build["rewrite_root"]
    ledger = pd.read_parquet(root / "ledger.parquet")
    new = plan[~plan["v2_half"]] if "v2_half" in plan else plan
    report = {
        "dataset": cfg.id,
        "plan_sha256": tf.plan_sha256(plan),
        "prompt_version": build["rewriter"]["prompt_version"],
        "inherited_from": build.get("inherited"),
        "requests": tf.request_counts(plan, set(ledger.loc[ledger["status"] == "valid", "key"])),
        "ledger_entries_of_new_requests": int(ledger["key"].isin(set(new["key"])).sum()),
    }
    if selection:
        report["selection"] = selection
    sizing = cfg.params["originals"].get("fresh", {}).get("sizing")
    if sizing:
        report["sizing"] = tf.sizing_report(
            plan, sizing, cfg.params["labels"], cfg.params["targets"]
        )
    if "v2_half" in plan:
        manifest_of = load_dataset_config(cfg.params["originals"]["manifest_of"])
        v2_manifest = pd.read_parquet(DATA_DIR / manifest_of.params["manifest"]["path"])
        kept = hb.kept_items(plan[plan["v2_half"]], root, build["filters"])
        report["v2_halves"] = tf.check_v2_halves(plan, kept, v2_manifest)
    out = DATA_DIR / "processed" / cfg.id
    out.mkdir(parents=True, exist_ok=True)
    plan.to_parquet(out / "plan.parquet", index=False)
    tf.sft_exclusion_frame(plan).to_csv(out / "sft-exclusion.csv", index=False)
    (out / "plan-report.json").write_text(json.dumps(report, indent=1, default=str) + "\n")
    summary = {k: v for k, v in report.items() if k != "requests"}
    summary["requests"] = {k: v for k, v in report["requests"].items() if k != "cells"}
    print(json.dumps(summary, indent=1, default=str))


if __name__ == "__main__":
    main()
