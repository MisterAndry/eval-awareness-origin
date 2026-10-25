"""Descriptive template companion of a Stage 2 measurement (ADR-0020 addendum of 2026-10-25).

Usage:
  uv run python scripts/run_template_companion.py --experiment EXP-017-s2-wildchat-format-arms \
      --template sftchat --out experiments/EXP-017-s2-wildchat-format-arms/results/descriptive/<dir>
Reproduces the stored raw primary exactly first, then writes reproduction.json, summary.json and
checkpoints.json once under --out (evalaware.probes.companion).
"""

from __future__ import annotations

import argparse
from pathlib import Path

from evalaware.probes.companion import run_template_companion


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--template", required=True, choices=["chat", "sftchat"])
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    summary = run_template_companion(args.experiment, args.template, args.out)
    for name, d in summary["primary"].items():
        print(name, d)


if __name__ == "__main__":
    main()
