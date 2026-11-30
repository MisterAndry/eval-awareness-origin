"""Run the registered four-item explicit tool optionality check."""

import argparse
from pathlib import Path

from evalaware.blackbox.native_tool_optionality import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--approved-head", required=True)
    args = parser.parse_args()
    run(args.config, args.approved_head)
