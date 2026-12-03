"""Prepare, run or report the EXP-071 batched-vs-singleton engineering smoke."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox import batched_singleton_smoke as study

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "run", "report"))
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    args = parser.parse_args()
    if args.command == "run":
        if not args.approved_head:
            parser.error("run requires --approved-head")
        study.run(args.config, args.approved_head)
    elif args.command == "prepare":
        print(json.dumps(study.preparation(args.config), indent=2, ensure_ascii=False))
    else:
        print(json.dumps(study.report(args.config), indent=2, ensure_ascii=False))
