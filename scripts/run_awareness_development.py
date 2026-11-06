"""Thin EXP-040 development panel entry point."""

import argparse
from pathlib import Path

from evalaware.blackbox.development import prepare, run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("command", choices=["prepare", "run"])
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    {"prepare": prepare, "run": run}[args.command](args.config)
