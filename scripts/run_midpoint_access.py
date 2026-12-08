"""Prepare, run or replay the registered singleton midpoint pass."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox.midpoint_access import execute


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "run", "report"))
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    args = parser.parse_args()
    print(json.dumps(execute(args.config, args.command, args.approved_head), indent=2))


if __name__ == "__main__":
    main()
