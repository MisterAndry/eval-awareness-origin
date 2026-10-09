"""Print the DGX Spark free-machine (S3) and disk (S4) checks; exit 1 if either fails.

Usage: uv run python scripts/check_spark.py [--planned-gib 53.2] [--serving]
Output is redacted (ADR-0021 S6): it names no host, port, user or `.env` value.
"""

from __future__ import annotations

import argparse
import sys

from evalaware.compute.spark import GIB, SparkAccess, disk_guard, free_machine_failures
from evalaware.utils.config import load_spark_config


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default="dgx-spark")
    parser.add_argument("--planned-gib", type=float, default=0.0, help="bytes about to be written")
    parser.add_argument("--serving", action="store_true", help="allow our own vLLM servers")
    args = parser.parse_args()

    cfg = load_spark_config(args.config)
    reading = SparkAccess(cfg).probe()
    ok_disk, left = disk_guard(
        reading.free_disk_bytes, int(args.planned_gib * GIB), cfg.thresholds["min_free_disk_gib"]
    )
    failures = free_machine_failures(
        reading,
        cfg.thresholds["min_available_memory_gib"],
        allow_our_servers=args.serving,
        max_other_gpu_processes=int(cfg.thresholds.get("max_other_gpu_processes", 0)),
    )
    print(f"free disk {reading.free_disk_bytes / GIB:.1f} GiB; after plan {left:.1f} GiB")
    print(f"available memory {reading.available_memory_bytes / GIB:.1f} GiB")
    print(
        f"GPU compute processes {reading.gpu_compute_processes}; ours: vLLM "
        f"{reading.our_vllm_processes}, containers {reading.our_containers}"
    )
    print(f"load {reading.load_average}; GPU {reading.gpu_status}")
    if not ok_disk:
        failures.append(f"S4: less than {cfg.thresholds['min_free_disk_gib']} GiB would stay free")
    for f in failures:
        print("FAIL:", f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
