"""Freeze or execute the sole ADR-0036 task-boundary placement."""

import argparse
import os
import time
from pathlib import Path

STARTED = time.monotonic()


def main() -> None:
    """Keep preparation separate from the reviewed one-attempt inference boundary."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["prepare", "run"])
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    from threadpoolctl import threadpool_limits

    from evalaware.probes.task_boundary import prepare, run

    with threadpool_limits(limits=1):
        result = (
            prepare(args.config) if args.phase == "prepare" else run(args.config, started=STARTED)
        )
    print({"id": result["id"], "phase": args.phase, "decision": result.get("decision", "prepared")})


if __name__ == "__main__":
    main()
