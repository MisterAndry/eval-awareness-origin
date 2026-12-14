"""Write once or compare the registered offline Spark marking synthesis."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_reference_paired import analyze

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("approval", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    analyze(args.config, args.approval, write=args.write)
