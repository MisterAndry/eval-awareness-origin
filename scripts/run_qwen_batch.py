"""Run the registered Qwen Spark comparison or replay all saved evidence."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_batch_run import execute

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["prepare", "run", "report"])
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    parser.add_argument("--credentials", type=Path)
    parser.add_argument("--continuation", type=Path)
    args = parser.parse_args()
    execute(args.config, args.mode, args.approved_head, args.credentials, args.continuation)
