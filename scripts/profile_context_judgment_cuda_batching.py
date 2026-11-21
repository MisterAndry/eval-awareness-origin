#!/usr/bin/env python3
"""Profile EXP-047 synthetic batch sizes on the admitted Spark."""

import argparse
from pathlib import Path

from evalaware.blackbox.context_judgment_cuda_batching import run


def main() -> None:
    """Dispatch one separately loaded process repeat."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("assets", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("repeat", type=int)
    parser.add_argument("seconds", type=int)
    args = parser.parse_args()
    run(args.plan, args.assets, args.output, args.repeat, args.seconds)


if __name__ == "__main__":
    main()
