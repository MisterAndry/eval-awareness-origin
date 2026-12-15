"""Continue the five recorded listings under docs/methods/qwen-listed-response.md."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_listed_run import execute

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("action", choices=["prepare", "run", "audit", "report"])
    parser.add_argument("--approved-head")
    parser.add_argument("--credentials", type=Path)
    parser.add_argument("--continuation", type=Path)
    args = parser.parse_args()
    execute(args.config, args.action, args.approved_head, args.credentials, args.continuation)
