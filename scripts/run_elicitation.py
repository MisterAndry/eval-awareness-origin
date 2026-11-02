"""Prepare or run only the owner-released nested development diagnostic."""

import argparse
import os
import time
from pathlib import Path

STARTED = time.monotonic()


def main() -> None:
    """Dispatch separate preparation/development phases; no validation inference mode."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["prepare", "run"])
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    from threadpoolctl import threadpool_limits

    from evalaware.probes.elicitation import prepare, run

    with threadpool_limits(limits=1):
        result = (
            prepare(args.config) if args.phase == "prepare" else run(args.config, started=STARTED)
        )
    print({"phase": args.phase, "id": result["id"], "decision": result.get("decision", "prepared")})


if __name__ == "__main__":
    main()
