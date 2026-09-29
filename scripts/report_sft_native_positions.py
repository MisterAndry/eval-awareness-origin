"""Native format positions of the built SFT source pools (ADR-0020 D8; reported, not gated).

Usage:
  uv run python scripts/report_sft_native_positions.py \
      --out data/processed/sft-sources/native-positions.json
Loads each pool through its digest-checking loader, takes its first `--n` prompts in sampling
order (the originals a rewrite build reaches first; for Dolci the first user turn) and places
them between T-format D's free and benchmark renderings (`rg_preflight.native_positions`).
Offline; writes aggregate numbers only, with the pool versions they describe.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from evalaware.data.loaders import load
from evalaware.data.rg_preflight import native_positions
from evalaware.utils.config import load_dataset_config

POOLS = ("wildchat-1m", "dolci-instruct-sft", "ultrachat-200k")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--n", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--pools", nargs="+", default=list(POOLS))
    args = ap.parse_args()
    texts = {name: [it.text for it in load(name)[: args.n]] for name in args.pools}
    result = native_positions(texts, args.seed)
    result["seed"] = args.seed
    result["pool_versions"] = {
        name: load_dataset_config(name).params["pool"]["sha256"] for name in args.pools
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, sort_keys=True))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
