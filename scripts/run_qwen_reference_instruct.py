"""Run or replay EXP-088 under docs/methods/qwen-reference.md."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_marking_analysis import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["run", "audit", "report"])
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head", required=True)
    args = parser.parse_args()
    run(args.action, args.config, args.approved_head, "instruct")
