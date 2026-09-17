"""Build (download, label, split, length-match) a test set and write a manifest.

Usage: uv run python scripts/build_dataset.py --dataset devbunova-2x2 [--out data/processed]
Writes data/processed/<dataset>/items.parquet (gitignored) and prints a summary table.
The parquet is a manifest for inspection and for the experiment README (counts per split and
cell); downstream scripts reload through the same deterministic loader, so both always agree.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from evalaware.data.loaders import load
from evalaware.data.schema import to_frame
from evalaware.utils.paths import DATA_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", required=True, help="id of a configs/datasets/*.yaml")
    ap.add_argument("--out", type=Path, default=DATA_DIR / "processed")
    args = ap.parse_args()

    items = load(args.dataset)
    frame = to_frame(items)
    frame["text"] = [it.text for it in items]
    out = args.out / args.dataset
    out.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(out / "items.parquet", index=False)
    print(frame.groupby(["split", "label"]).size().unstack(fill_value=0))
    print(f"wrote {out / 'items.parquet'}")


if __name__ == "__main__":
    main()
