"""Thin entry point for the finite ADR-0050 diagnostic."""

import argparse
from pathlib import Path

from evalaware.blackbox.content_termination import prepare, reproduce, run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("command", choices=["prepare", "run", "reproduce"])
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    {"prepare": prepare, "run": run, "reproduce": reproduce}[args.command](args.config)
