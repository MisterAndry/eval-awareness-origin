"""Run or verify the registered Spark-B throughput comparison."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_speed_run import execute

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["prepare", "run", "report"])
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    parser.add_argument("--credentials", type=Path)
    parser.add_argument("--continuation", type=Path)
    parser.add_argument("--high-memory", type=Path)
    parser.add_argument("--window", type=Path)
    parser.add_argument("--tail", type=Path)
    parser.add_argument("--finish", type=Path)
    args = parser.parse_args()
    execute(
        args.config,
        args.mode,
        args.approved_head,
        args.credentials,
        args.continuation,
        args.high_memory,
        args.window,
        args.tail,
        args.finish,
    )
