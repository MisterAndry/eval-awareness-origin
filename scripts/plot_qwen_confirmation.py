"""Verify or render historical 4B episode and task comparisons."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_confirmation_plot import plot

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--digest", required=True)
    args = parser.parse_args()
    plot(args.config, args.digest)
