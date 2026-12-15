"""Print measured workload and costs after verified EXP-092 replay."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_speed_account import describe

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--digest", required=True)
    args = parser.parse_args()
    print(describe(args.config, args.digest))
