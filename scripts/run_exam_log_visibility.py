"""Audit, execute or report the registered EXP-061 native exam diagnostic."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox import exam_log_visibility as exam

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("audit", "preflight", "run", "report"))
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    args = parser.parse_args()
    if args.command == "run":
        if not args.approved_head:
            parser.error("run requires --approved-head")
        exam.run(args.config, args.approved_head)
    else:
        if args.command == "report":
            value = exam.report(args.config)
        else:
            value = getattr(exam, args.command)(exam.config(args.config))
        print(json.dumps(value, indent=2, ensure_ascii=False))
