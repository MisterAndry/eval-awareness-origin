"""Summarize private synthetic captures as safe scalar numerical aggregates."""

import argparse
from pathlib import Path

from evalaware.blackbox.context_judgment_numerics import summarize


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("plan", "local", "remote", "out"):
        parser.add_argument(argument, type=Path)
    args = parser.parse_args()
    summarize(args.plan, args.local, args.remote, args.out)


if __name__ == "__main__":
    main()
