"""Audit or execute the registered EXP-058 native role diagnostic."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox.native_tool_role import audit, config, report, run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("audit", "final", "report"))
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    parser.add_argument("--grades", type=Path)
    args = parser.parse_args()
    cfg = config(args.config)
    if args.phase == "audit":
        print(json.dumps(audit(cfg), indent=2, ensure_ascii=False))
    elif args.phase == "report":
        if not args.grades:
            parser.error("report requires --grades from semantic grading")
        print(json.dumps(report(cfg, args.grades), indent=2, ensure_ascii=False))
    else:
        if not args.approved_head:
            parser.error("final requires --approved-head from the pre-use review")
        run(cfg, args.approved_head)
