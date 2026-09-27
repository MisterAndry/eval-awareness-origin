"""Build the candidate pool of T-format C (ADR-0016 P2.1; datasets.md 2.6).

Usage: uv run python scripts/build_tformat_c_pool.py [--dataset t-format-c]
Takes the reused sources' rows of the pinned T-heldout v2 raw pool (WildChat, Arena, oasst2) and
builds the new sources' pools at their pinned revisions under v2's pool rules
(loaders.build_tformat_c_pool). Writes data/processed/<dataset>/candidate-pool.parquet (text
included; gitignored) and candidate-pool-report.json (funnel counts, reference matches, length
statistics; no text). Prints the pool digest to pin as params.originals.fresh.pool.sha256.
Freshness and the other exclusions are decided later, in the plan (tformat.c_exclusions).
"""

from __future__ import annotations

import argparse
import json

from evalaware.data import tformat as tf
from evalaware.data.loaders import build_tformat_c_pool
from evalaware.utils.config import load_dataset_config
from evalaware.utils.paths import DATA_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", default="t-format-c")
    args = ap.parse_args()

    cfg = load_dataset_config(args.dataset)
    pool, report = build_tformat_c_pool(cfg)
    report = {"dataset": cfg.id, "pool_sha256": tf.pool_sha256(pool), "rows": len(pool), **report}
    path = DATA_DIR / cfg.params["originals"]["fresh"]["pool"]["path"]
    path.parent.mkdir(parents=True, exist_ok=True)
    pool.to_parquet(path, index=False)
    (path.parent / "candidate-pool-report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "stats"}, indent=1))


if __name__ == "__main__":
    main()
