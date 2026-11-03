"""Prepare or run the fixed ADR-0039 remaining-seed direction replication."""

import argparse
import os
import time
from pathlib import Path

STARTED = time.monotonic()


def main() -> None:
    """Dispatch source freeze or one fresh-reviewed complete remaining-seed panel."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase", choices=["prepare", "run"])
    p.add_argument("--config", type=Path, required=True)
    a = p.parse_args()
    os.environ["HF_HUB_OFFLINE"] = os.environ["TRANSFORMERS_OFFLINE"] = "1"
    from threadpoolctl import threadpool_limits

    from evalaware.probes.direction_replication import prepare, run

    with threadpool_limits(1):
        result = prepare(a.config) if a.phase == "prepare" else run(a.config, started=STARTED)
    print(dict(id=result["id"], phase=a.phase, decision=result.get("decision", "prepared")))


if __name__ == "__main__":
    main()
