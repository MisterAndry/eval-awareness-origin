"""Audit or execute the registered native OLMo tool diagnostic."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox.native_tools_run import audit, config, report, run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("audit", "final", "report"))
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    args = parser.parse_args()
    cfg = config(args.config)
    if args.phase == "audit":
        audit(cfg)
    elif args.phase == "final":
        if not args.approved_head:
            parser.error("final requires --approved-head from the pre-use review")
        run(cfg, args.approved_head)
    else:
        print(json.dumps(report(cfg), indent=2))
