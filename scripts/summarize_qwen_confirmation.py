"""Report disjoint turn times from previously verified historical evidence."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_confirmation import load
from evalaware.blackbox.qwen_confirmation_cost import describe
from evalaware.blackbox.qwen_run import _dump

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--timing", required=True)
    args = parser.parse_args()
    print(_dump(describe(load(args.config), args.timing)), end="")
