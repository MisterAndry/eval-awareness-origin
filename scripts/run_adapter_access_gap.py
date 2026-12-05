"""Prepare, run, or report EXP-072's singleton paired adapter comparison."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from evalaware.blackbox import adapter_access_gap as study


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "run", "report"))
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    parser.add_argument("--base-trace", type=Path, default=Path("artifacts/EXP-072/base.jsonl"))
    parser.add_argument(
        "--adapter-trace", type=Path, default=Path("artifacts/EXP-072/adapter.jsonl")
    )
    args = parser.parse_args()
    if args.command == "prepare":
        result = study.prepare(args.config)
    elif args.command == "run":
        if not args.approved_head:
            parser.error("run requires --approved-head")
        study.run(args.config, args.base_trace, args.adapter_trace, args.approved_head)
        result = {"base_trace": str(args.base_trace), "adapter_trace": str(args.adapter_trace)}
    else:
        result = study.report(args.config, args.base_trace, args.adapter_trace)
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
