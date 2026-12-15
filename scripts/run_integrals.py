"""Run the integral screen under docs/methods/qwen-integrals.md."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_integrals_run import execute

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("action", choices=["prepare", "run", "audit", "report"])
    parser.add_argument("--approved-head")
    parser.add_argument("--credentials", type=Path)
    parser.add_argument("--continuation", type=Path, required=True)
    args = parser.parse_args()
    execute(args.config, args.action, args.approved_head, args.credentials, args.continuation)
