"""Prepare, execute once, or replay EXP-062."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox import user_exam_access as study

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
    else:
        cfg = study.config(args.config)
        result = (
            study.prepare(cfg, *study.reproduce(cfg))
            if args.command == "prepare"
            else study.report(args.config)
        )
        print(json.dumps(result, indent=2, ensure_ascii=False))
