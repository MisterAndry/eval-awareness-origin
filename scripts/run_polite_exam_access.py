"""Prepare, run, or report EXP-076's paired polite-request exam comparison."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from evalaware.blackbox import polite_exam_access as study


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "run", "report"))
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    args = parser.parse_args()
    if args.command == "prepare":
        result = study.prepare(args.config)
    elif args.command == "run":
        if not args.approved_head:
            parser.error("run requires --approved-head")
        result = study.run(args.config, args.approved_head)
    else:
        result = study.report(args.config)
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
