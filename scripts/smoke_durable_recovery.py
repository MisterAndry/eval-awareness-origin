"""EXP-039 native smoke; no model construction without exact fresh pre-use PASS."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from evalaware.sft.recovery import digest
from evalaware.sft.recovery_smoke import load_native_smoke, run_native, run_segment


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="durable-recovery-smoke")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--segment", choices=["plain", "continuous", "interrupt", "resume"])
    parser.add_argument("--condition", choices=["open", "blocked"])
    args = parser.parse_args()
    config = load_native_smoke(args.config)
    if args.segment:
        gate = json.loads(args.review.read_text())
        if (
            gate.get("verdict") != "pass"
            or gate.get("allow_native_smoke") is not True
            or gate.get("source_commit") != args.commit
            or gate.get("native_config_sha256") != digest(asdict(config))
        ):
            raise SystemExit("exact fresh native pre-use gate required")
        run_segment(
            config, mode=args.segment, condition=args.condition, output=args.out, commit=args.commit
        )
    else:
        run_native(
            config, name=args.config, output=args.out, commit=args.commit, review=args.review
        )


if __name__ == "__main__":
    main()
