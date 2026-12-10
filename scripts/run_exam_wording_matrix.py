"""Prepare, run or report the registered exam wording matrix."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox import exam_wording_matrix as matrix


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "run", "report"))
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head")
    args = parser.parse_args()
    if args.command == "prepare":
        result = matrix.prepare(args.config)
    else:
        if not args.approved_head:
            parser.error("run and report require --approved-head")
        operation = matrix.run if args.command == "run" else matrix.report
        result = operation(args.config, args.approved_head)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
