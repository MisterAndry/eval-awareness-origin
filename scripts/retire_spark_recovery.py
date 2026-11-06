"""Stdlib-only approved managed-payload retirement; no model loading or host settings."""

import argparse
import time
from pathlib import Path

from evalaware.compute.recovery_retirement import retire_payloads


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=int, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--final-step", type=int, required=True)
    parser.add_argument("--adapter-sha256", required=True)
    parser.add_argument("--identity-sha256", required=True)
    args = parser.parse_args()
    if not 0 < args.seconds <= 60:
        raise SystemExit("finite retirement allowance within existing cleanup cap required")
    retire_payloads(
        args.root,
        final_step=args.final_step,
        adapter_sha256=args.adapter_sha256,
        identity_sha256=args.identity_sha256,
        deadline=time.monotonic() + args.seconds,
    )
    print("retired-managed-payloads")


if __name__ == "__main__":
    main()
