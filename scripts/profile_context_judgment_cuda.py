"""Run a label-free EXP-047 accelerator profile from a private plan."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox import context_judgment_caller as caller
from evalaware.blackbox.context_judgment_cuda import synthetic


def main() -> None:
    """Publish a complete synthetic profile in the reserved output directory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("device", choices=["mps", "cuda"])
    parser.add_argument("plan", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    with args.plan.open() as stream:
        plan = json.load(stream)
    caller.publish(args.out / "profile.json", synthetic(plan, args.out, args.device))


if __name__ == "__main__":
    main()
