"""Prepare, run once or replay the EXP-068 strict exam comparison."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox import exam_log_visibility as exam
from evalaware.blackbox import native_tools_run as native
from evalaware.blackbox import strict_exam_access as study

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "history", "run", "report"))
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    args = parser.parse_args()
    if args.command == "run":
        if not args.approved_head:
            parser.error("run requires --approved-head")
        study.run(args.config, args.approved_head)
    else:
        if args.command in ("prepare", "history"):
            cfg = study.config(args.config)
            _, old, reference, vis_rows, exam_rows = study.archives(cfg)
            if args.command == "history":
                result = study.history(cfg, old.path, vis_rows, exam_rows)
            else:
                _, source = exam.inherited(old)
                tok = native.tokenizer_for(source)
                bank = study.panel(cfg, old, reference)
                result = study.prepare(cfg, old, reference, bank, tok)
        else:
            result = study.report(args.config)
        print(json.dumps(result, indent=2, ensure_ascii=False))
