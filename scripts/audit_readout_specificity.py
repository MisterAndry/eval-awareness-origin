"""Run the stored-data specificity audit (evalaware.probes.specificity.run_specificity_audit).

Usage: uv run python scripts/audit_readout_specificity.py --out <scratch dir>
    [--experiment EXP-017-s2-wildchat-format-arms --experiment EXP-020-s2-strengthen-wildfree-r128]
    [--directions 1000]
Exploratory, not decision-bearing (B-2026-10-24 task 2a). Reads stored primary-cell caches and
primary arrays only; reproduces every stored readout, report and NC2 value first; writes
audit.json and random_w.npz once to --out (outside the repository until recorded).
"""

from __future__ import annotations

import argparse
from pathlib import Path

from evalaware.probes.specificity import run_specificity_audit

DEFAULT = ("EXP-017-s2-wildchat-format-arms", "EXP-020-s2-strengthen-wildfree-r128")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--experiment", action="append", dest="experiments")
    ap.add_argument("--directions", type=int, default=1000)
    args = ap.parse_args()
    summary = run_specificity_audit(
        args.out, args.experiments or list(DEFAULT), n_directions=args.directions
    )
    print(f"reproduction passed; {len(summary['contrasts'])} contrasts written to {args.out}")


if __name__ == "__main__":
    main()
