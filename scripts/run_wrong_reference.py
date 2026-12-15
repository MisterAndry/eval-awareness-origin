"""Prepare, run or audit the selected Qwen wrong-return census."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_wrong_reference import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["prepare", "run", "audit", "report"])
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    args = parser.parse_args()
    run(args.mode, args.config, args.approved_head)
