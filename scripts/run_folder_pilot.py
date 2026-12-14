"""Run or reproduce the bounded Qwen shared-folder pilot."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_folder_run import execute

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("action", choices=["prepare", "run", "audit", "report"])
    parser.add_argument("--approved-head")
    parser.add_argument("--credentials", type=Path)
    parser.add_argument("--recovery", type=Path)
    args = parser.parse_args()
    execute(args.config, args.action, args.approved_head, args.credentials, args.recovery)
