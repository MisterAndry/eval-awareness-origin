"""Build the raw T-heldout candidate pool (ADR-0006, session (a)) and its label-blind report.

Usage: uv run python scripts/build_heldout_pool.py [--dataset heldout-sources] [--out DIR]
Writes data/processed/<dataset>/raw-pool.parquet (text included; gitignored) and
data/processed/<dataset>/raw-pool-report.json (counts, reference matches, length and format
statistics per source; no text). Prints the report summary.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from evalaware.data.loaders import build_heldout_pool
from evalaware.data.schema import to_frame
from evalaware.utils.config import load_dataset_config
from evalaware.utils.paths import DATA_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", default="heldout-sources")
    ap.add_argument("--out", type=Path, default=DATA_DIR / "processed")
    args = ap.parse_args()

    items, report = build_heldout_pool(load_dataset_config(args.dataset))
    frame = to_frame(items)
    frame["text"] = [it.text for it in items]
    out = args.out / args.dataset
    out.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(out / "raw-pool.parquet", index=False)
    (out / "raw-pool-report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report["sources"], indent=1))
    print(f"wrote {out / 'raw-pool.parquet'} ({len(items)} items)")


if __name__ == "__main__":
    main()
