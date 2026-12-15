"""Verify one recorded-traces source and optionally validate its path and event catalogues."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_recorded_traces import load, template, validate

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("study", type=int)
    parser.add_argument("root", type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--template", action="store_true")
    action.add_argument("--check", type=Path)
    args = parser.parse_args()
    entries = load(args.config, args.study, args.root)
    if args.template:
        print(*template(entries), sep="\n")
    else:
        print("verified paths", len(entries))
        if args.check is not None:
            print("verified events", validate(entries, args.check))
