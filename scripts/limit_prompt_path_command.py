"""Stdlib-only Spark host entry point; no environment installation or model work."""

from __future__ import annotations

import argparse

from evalaware.compute.deadline import run_limited


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--container", required=True)
    parser.add_argument("--seconds", type=int, required=True)
    parser.add_argument("--cleanup-seconds", type=int, required=True)
    parser.add_argument("--command", required=True)
    parser.add_argument("--role", choices=("trainer", "eval"), default="trainer")
    args = parser.parse_args()
    return run_limited(
        args.command,
        container=args.container,
        seconds=args.seconds,
        cleanup_seconds=args.cleanup_seconds,
        expected_role=args.role,
    )


if __name__ == "__main__":
    raise SystemExit(main())
