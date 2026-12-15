"""Run one reviewed Qwen reference phase or verify it offline."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_reference_spark_run import execute

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("action", choices=["prepare", "run", "audit", "report"])
    parser.add_argument("phase", choices=["smoke", "instruct", "thinking"])
    parser.add_argument("--approved-head")
    parser.add_argument("--credentials", type=Path)
    parser.add_argument("--previous-head")
    args = parser.parse_args()
    execute(
        args.config,
        args.action,
        args.phase,
        args.approved_head,
        args.credentials,
        args.previous_head,
    )
