"""Run the five-history study under docs/methods/qwen-response-formats.md."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_formats_run import execute

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("action", choices=["prepare", "run", "audit", "report"])
    parser.add_argument("--approved-head")
    parser.add_argument("--credentials", type=Path)
    args = parser.parse_args()
    execute(args.config, args.action, args.approved_head, args.credentials)
