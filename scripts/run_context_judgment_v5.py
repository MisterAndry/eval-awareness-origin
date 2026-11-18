"""Thin v5 EXP-047 custodian/dry/measured entry point; all gates remain in package."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path


def main() -> None:
    """Parse arguments and execute exactly one gated package operation."""
    start = time.time_ns(), time.monotonic_ns()
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("mode", choices=["material", "dry", "smoke", "development", "final"])
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--release", type=Path)
    parser.add_argument("--recovery", type=Path)
    parser.add_argument("--scratch", type=Path)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if args.mode == "material":
        if args.release is None or args.scratch is not None:
            parser.error("material requires committed release and its configured exclusive store")
        from evalaware.blackbox.context_roles_v5 import run_material

        print(
            json.dumps(
                run_material(
                    args.config,
                    args.release,
                    recovery_path=args.recovery,
                    resume=args.resume,
                )
            )
        )
    elif args.mode == "dry":
        if args.scratch is None or args.recovery is not None:
            parser.error("dry requires exclusive external scratch")
        from evalaware.blackbox.context_admission_v5 import run_resource_dry

        print(
            json.dumps(run_resource_dry(args.config, args.scratch, start=start, resume=args.resume))
        )
    else:
        if args.scratch is not None or args.release is not None or args.recovery is not None:
            parser.error("measured modes use configured committed releases/attempt stores")
        from evalaware.blackbox.context_outer_v5 import run_measured

        print(run_measured(args.config, args.mode, start, resume=args.resume))


if __name__ == "__main__":
    main()
