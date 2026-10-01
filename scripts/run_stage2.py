"""Run a pre-registered Stage 2 primary measurement (evalaware.probes.stage2.run_stage2).

Usage: uv run python scripts/run_stage2.py --experiment EXP-NNN-s2-slug
Needs the base and every adapter's primary-cell caches on the fit set and C
(scripts/extract_activations.py --adapter ... --adapter-id ...). Refuses a dirty tree or
existing outputs; reproduces EXP-014's base estimate before reading any adapter score.
"""

from __future__ import annotations

import argparse
import json

from evalaware.probes.stage2 import run_stage2


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--experiment", required=True)
    args = ap.parse_args()
    summary = run_stage2(args.experiment)
    print(json.dumps(summary["primary"], indent=1, default=str))


if __name__ == "__main__":
    main()
