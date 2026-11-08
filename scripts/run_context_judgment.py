"""EXP-047 measured or model-free dry path, with separate release admission."""

import argparse
from pathlib import Path

from evalaware.blackbox.context_judgment_measured import run, run_dry

if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("mode", choices=["dry", "smoke", "development", "final"])
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--scratch", type=Path)
    args = parser.parse_args()
    if args.mode == "dry":
        if args.scratch is None:
            parser.error("dry requires an exclusive scratch path outside the repository")
        run_dry(args.config, args.scratch)
    else:
        if args.scratch is not None:
            parser.error("measured attempts use the pinned attempt location")
        run(args.config, args.mode)
