"""Prepare, execute once, or replay EXP-062."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox import access_generation_repeat as repeat
from evalaware.blackbox import user_exam_access as study

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "run", "report", "compare"))
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    parser.add_argument("--exam-trace-sha256")
    args = parser.parse_args()
    if args.command == "run":
        if not args.approved_head:
            parser.error("run requires --approved-head")
        study.run(args.config, args.approved_head, args.exam_trace_sha256)
    else:
        if args.command == "prepare":
            cfg = study.config(args.config)
            result = study.prepare(cfg, *study.reproduce(cfg))
        elif args.command == "compare":
            result = repeat.report(args.config)
        else:
            result = study.report(args.config)
        print(json.dumps(result, indent=2, ensure_ascii=False))
