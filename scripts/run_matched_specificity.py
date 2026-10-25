"""C5's matched comparison of a Stage 2/3 primary contrast (ADR-0026; evalaware.probes.specificity).

Usage:
  uv run python scripts/run_matched_specificity.py --experiment <EXP> --contrast gamma2 --out <json>
Ranks the contrast along the base L0 readout transported unchanged among the transported base
random readouts whose base W is within the window of L0's; writes one JSON once.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from evalaware.probes.specificity import MATCH_N, MATCH_WINDOW, matched_specificity


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--contrast", required=True)
    ap.add_argument("--n", type=int, default=MATCH_N)
    ap.add_argument("--window", type=float, default=MATCH_WINDOW)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    if subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=no"], text=True):
        raise SystemExit("commit the code first: the output records the commit")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    result = {
        "commit": commit,
        **matched_specificity(args.experiment, args.contrast, n=args.n, window=args.window),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print(json.dumps({k: result[k] for k in ("n_matched", "fixed", "refit")}, indent=1))


if __name__ == "__main__":
    main()
