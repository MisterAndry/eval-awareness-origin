"""Pre-flight of the P1 final check's decision rule (datasets.md 5.2.2): operating characteristics.

Usage: uv run python scripts/preflight_sft_final.py [--config rewrite-wildchat-final]
Reads only the config (no data, no model); prints the pass probabilities of the precision, swap
and D8-readiness parts under stated true rates. Seed 0 for the D8 simulation.
"""

from __future__ import annotations

import argparse
import json

from evalaware.data import sft_rewrite as sr
from evalaware.utils.config import load_sft_rewrite_config


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default="rewrite-wildchat-final")
    parser.add_argument("--n-sim", type=int, default=1000)
    # accepted pairs expected in the window: 286 eligible originals x the frozen candidate's
    # development acceptance (57 / 91); the realised count is at least 100 whenever condition 1
    # holds
    parser.add_argument("--d8-n", type=int, default=179)
    args = parser.parse_args()
    conf = load_sft_rewrite_config(args.config)
    out = sr.operating_characteristics(
        conf.pilot,
        error_rates=(0.02, 0.03, 0.05, 0.08, 0.10, 0.15),
        confirm_rate=0.65,
        rejection_rates=(0.90, 0.93, 0.96, 0.98),
        w_values=(0.80, 0.82, 0.85, 0.88, 0.91, 0.94),
        d8_n=args.d8_n,
        seed=0,
        n_sim=args.n_sim,
    )
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
