"""Write T-format rewrite chunks for Haiku sub-agents (ADR-0016; datasets.md 5.3; CLAUDE.md).

Usage: uv run python scripts/prepare_tformat_chunks.py --dataset t-format-d [--limit N]
Reads data/processed/<dataset>/plan.parquet, refuses it unless its digest equals the pinned
params.build.plan.sha256, selects the requests that still need a rewrite (no valid output,
not declined, not pending, attempts left; heldout_build.keys_to_send), optionally the first N of
them in key order, and writes chunks in which no two requests share an original
(tformat.separated_chunks) to <rewrite_root>/in/<prompt version>/<chunk_prefix>full-NNN.jsonl.
Only for a build session after the builders and tests exist (CLAUDE.md exception); writing chunks
sends nothing. Prints one line per chunk: input path, output path the sub-agent must write.
"""

from __future__ import annotations

import argparse
from collections import Counter

import pandas as pd

from evalaware.data import heldout_build as hb
from evalaware.data import tformat as tf
from evalaware.utils.config import load_dataset_config
from evalaware.utils.paths import DATA_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", default="t-format-d")
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    cfg = load_dataset_config(args.dataset)
    build = hb.resolve_build(cfg.params["build"])
    plan = pd.read_parquet(DATA_DIR / build["plan"]["path"])
    found, pinned = tf.plan_sha256(plan), build["plan"]["sha256"]
    if found != pinned:
        raise SystemExit(f"plan digest {found} is not the pinned {pinned} ({cfg.id}.yaml)")
    root = DATA_DIR / build["rewrite_root"]
    rows = hb.keys_to_send(plan, root, int(build["rewriter"]["max_attempts"]))
    if args.limit is not None:
        rows = rows.head(args.limit)
    counts = Counter(zip(rows["label"], rows["meta_source_name"], rows["slot"], strict=True))
    print(f"plan: {len(plan)} requests; {len(rows)} to send")
    for (label, source, slot), n in sorted(counts.items()):
        print(f"  label={label} {source:15s} {slot:3s} {n}")
    chunks = tf.separated_chunks(rows, int(build["rewriter"]["chunk_size"]))
    stage = hb.chunk_stage(build, "full")
    for in_path, out_path in hb.write_chunk_files(chunks, root, build["rewriter"], stage):
        print(f"{in_path}\t{out_path}")


if __name__ == "__main__":
    main()
