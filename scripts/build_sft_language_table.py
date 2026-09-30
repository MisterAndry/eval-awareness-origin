"""Build the response-language table of the WildChat SFT pool (rule `response-language-v1`).

Usage: uv run python scripts/build_sft_language_table.py [--dataset wildchat-1m]
Writes data/processed/sft-sources/<dataset>/response-language.parquet (gitignored) and prints its
digest and tag counts; the digest is pinned in configs/sft/rewrite-wildchat-p1.yaml
(docs/methods/datasets.md section 5.2.2).
"""

from __future__ import annotations

import argparse
import json

import pandas as pd

from evalaware.data import sft_sources as ss
from evalaware.utils.config import load_dataset_config


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dataset", default="wildchat-1m")
    args = parser.parse_args()
    cfg = load_dataset_config(args.dataset)
    pool = pd.read_parquet(ss.pool_path(cfg))
    ss.pool_items(pool, cfg)  # raises unless the pool is the pinned version
    table = ss.response_language_table(cfg, pool)
    out = ss.pool_path(cfg).with_name("response-language.parquet")
    table.to_parquet(out, index=False)
    counts = table["response_language"].fillna("<none>").value_counts().head(12).to_dict()
    digest = ss.language_table_sha256(table)
    print(json.dumps({"rows": len(table), "sha256": digest, "top": counts}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
