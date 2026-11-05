"""Run future Spark jobs with a resident owned-role health/deadline watchdog."""

import argparse
from pathlib import Path

from evalaware.compute.watchdog import run_guarded


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--command", required=True)
    parser.add_argument("--container", required=True)
    parser.add_argument("--role", choices=["trainer", "eval"], required=True)
    parser.add_argument("--seconds", type=int, required=True)
    parser.add_argument("--cleanup-seconds", type=int, required=True)
    parser.add_argument("--interval-seconds", type=int, required=True)
    parser.add_argument("--min-available-bytes", type=int, required=True)
    parser.add_argument("--journal", type=Path, required=True)
    args = parser.parse_args()
    return run_guarded(
        args.command,
        container=args.container,
        expected_role=args.role,
        seconds=args.seconds,
        cleanup_seconds=args.cleanup_seconds,
        interval_seconds=args.interval_seconds,
        min_available_bytes=args.min_available_bytes,
        journal=args.journal,
    )


if __name__ == "__main__":
    raise SystemExit(main())
