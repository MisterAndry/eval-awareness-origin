#!/usr/bin/env python3
"""Run the admitted EXP-047 shared-prefix smoke."""

import argparse
from pathlib import Path

from evalaware.blackbox.context_judgment_cuda_prefix import run


def main() -> None:
    """Dispatch the bounded base-only synthetic probe."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("assets", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("seconds", type=int)
    args = parser.parse_args()
    run(args.plan, args.assets, args.out, args.seconds)


if __name__ == "__main__":
    main()
