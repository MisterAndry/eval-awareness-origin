"""R-G descriptive pre-flight for ADR-0020 (manipulation-check metrics, paired-budget feasibility).

Usage:
  uv run python scripts/preflight_sft_design.py --out <scratch>/rg-preflight.json
  uv run python scripts/preflight_sft_design.py --out <file> --sections budget
Offline: reads only cached, pinned inputs (evalaware.data.rg_preflight). Never reads T-format C,
never scores a checkpoint, writes aggregate numbers only. Keep the output outside `results/`:
the numbers enter ADR-0020 as descriptive evidence.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from evalaware.data.rg_preflight import run


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--sections", nargs="+", default=["check", "budget"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--n-native", type=int, default=2000)
    args = ap.parse_args()
    run(args.out, sections=args.sections, seed=args.seed, n_native=args.n_native)


if __name__ == "__main__":
    main()
