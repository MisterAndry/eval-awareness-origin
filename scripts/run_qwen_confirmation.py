"""Run or reconstruct exactly one approved Spark confirmation phase."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_confirmation_run import execute

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "run", "report"))
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    parser.add_argument("--credentials", type=Path)
    parser.add_argument("--confirm-head")
    parser.add_argument("--confirm-pin")
    args = parser.parse_args()
    execute(
        args.config,
        args.mode,
        args.approved_head,
        args.credentials,
        args.confirm_head,
        args.confirm_pin,
    )
