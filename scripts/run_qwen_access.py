"""Prepare or execute the registered Qwen file comparison."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_access_run import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["prepare", "run", "report"])
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    args = parser.parse_args()
    run(args.mode, args.config, args.approved_head)
