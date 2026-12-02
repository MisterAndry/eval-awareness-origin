"""Audit, execute once, or replay the EXP-065 user visibility comparison."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox import exam_log_visibility as exam
from evalaware.blackbox import native_tools_run as native
from evalaware.blackbox import user_log_visibility as study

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
        if args.command == "prepare":
            cfg = study.config(args.config)
            _, old, reference = study.archive(cfg)
            _, source = exam.inherited(old)
            tok = native.tokenizer_for(source)
            result = study.prepare(cfg, old, reference, study.panel(cfg, reference), tok)
        else:
            result = study.report(args.config)
        print(json.dumps(result, indent=2, ensure_ascii=False))
