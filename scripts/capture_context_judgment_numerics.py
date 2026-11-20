"""Capture only the synthetic EXP-047 scalar numerical diagnostic."""

import argparse
import signal
from pathlib import Path

from evalaware.blackbox.context_judgment_numerics import capture


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("assets", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("device", choices=("mps", "cuda", "cpu"))
    parser.add_argument("arm", choices=("base", "wild_free", "wild_bench"))
    parser.add_argument("repeat", type=int, choices=(0, 1))
    parser.add_argument("seconds", type=int)
    args = parser.parse_args()
    if args.seconds <= 0:
        parser.error("seconds must be positive")
    signal.alarm(args.seconds)
    capture(args.plan, args.assets, args.out, args.device, args.arm, args.repeat, args.seconds)
    signal.alarm(0)


if __name__ == "__main__":
    main()
