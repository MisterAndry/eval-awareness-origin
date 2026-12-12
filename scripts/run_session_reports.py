"""Prepare, run or replay EXP-079."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox import session_reports_run as runner


def main() -> None:
    """Print the requested session-reports.md receipt to stdout."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("prepare", "run", "report"))
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    args = parser.parse_args()
    if args.operation == "prepare":
        result = runner.admit(args.config)[1].preparation
    else:
        if not args.approved_head:
            parser.error("--approved-head is required for run and report")
        operation = runner.run if args.operation == "run" else runner.report
        result = operation(args.config, args.approved_head)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
