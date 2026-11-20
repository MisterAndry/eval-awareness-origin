"""Execute one released EXP-047 partition inside the pinned Spark container."""

import argparse
import json
import time
from pathlib import Path

from evalaware.blackbox.context_judgment_caller import publish
from evalaware.blackbox.context_judgment_spark_worker import run_partition


def main() -> None:
    """Publish the pending worker result for the admitting caller."""
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    terminal = run_partition(json.loads(args.plan.read_bytes()), args.out, started=started)
    publish(args.out / "worker.json", terminal)


if __name__ == "__main__":
    main()
