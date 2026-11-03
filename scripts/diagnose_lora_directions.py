"""Freeze or execute the fixed ADR-0038 learned-update direction controls."""

import argparse
import os
import time
from pathlib import Path

STARTED = time.monotonic()


def main() -> None:
    """Dispatch exact source preparation or one independently reviewed fixed run."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase", choices=["prepare", "run"])
    p.add_argument("--config", type=Path, required=True)
    a = p.parse_args()
    os.environ["HF_HUB_OFFLINE"] = os.environ["TRANSFORMERS_OFFLINE"] = "1"
    from threadpoolctl import threadpool_limits

    from evalaware.probes.lora_directions import prepare, run

    with threadpool_limits(1):
        result = prepare(a.config) if a.phase == "prepare" else run(a.config, started=STARTED)
    print(dict(id=result["id"], phase=a.phase, decision=result.get("decision", "prepared")))


if __name__ == "__main__":
    main()
