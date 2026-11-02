"""Prepare or run the reviewed no-fit frozen-readout target-transfer diagnostic."""

import argparse
import resource
import signal
import time
from pathlib import Path

STARTED = time.monotonic()


def main() -> None:
    """Dispatch exact source freeze or the fixed independently reviewed four-head profile."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["prepare", "run"])
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    from threadpoolctl import threadpool_limits

    from evalaware.probes.context_information import InformationResourceError
    from evalaware.probes.readout_transport import load_transport_config, prepare, run

    cfg = load_transport_config(args.config)

    def exhausted(signum: int, frame: object) -> None:
        raise InformationResourceError("kernel CPU ceiling")

    signal.signal(signal.SIGXCPU, exhausted)
    remaining = int(cfg.max_cpu_seconds - cfg.build_cpu_reservation)
    resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining + 1))
    with threadpool_limits(1):
        record = (
            prepare(args.config) if args.phase == "prepare" else run(args.config, started=STARTED)
        )
    print({"phase": args.phase, "id": cfg.id, "decision": record.get("decision", "prepared")})


if __name__ == "__main__":
    main()
