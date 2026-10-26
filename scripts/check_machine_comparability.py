"""Compare the Spark with an earlier run family's machine (EXP-022's machine check, sft.spark_run).

Usage:
  uv run python scripts/check_machine_comparability.py --reference EXP-020 --spark dgx-spark-b \\
      --machine <receipt of `run_spark_sft.py machine --record`> --out <comparability.json>
  uv run python scripts/check_machine_comparability.py --reference EXP-020 \\
      --attempt artifacts/EXP-022/attempts/runs/<run> [--out <file.json>]
The reference is every fetched attempt under `artifacts/<reference>/attempts/{runs,capability}/`:
their driver, DGX OS and kernel (`start.txt`) must agree, and their manifest image ids are the
reference images. Before a launch, the machine receipt's driver, OS and kernel must equal them,
the pinned trainer and eval ids must be the reference ids and be on the machine. After a fetch,
the attempt's `start.txt` and manifest image must match. Local only (no SSH). Prints the record,
writes it once with `--out`, and exits 0 if comparable, 1 if anything differs.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from evalaware.sft import spark_run as sr
from evalaware.utils.config import load_spark_config
from evalaware.utils.paths import ARTIFACTS_DIR


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--reference", required=True, help="artifacts/<name>: the earlier run family")
    ap.add_argument("--spark", default="dgx-spark-b", help="configs/compute: its pinned images")
    side = ap.add_mutually_exclusive_group(required=True)
    side.add_argument("--machine", type=Path, help="a `run_spark_sft.py machine` receipt")
    side.add_argument("--attempt", type=Path, help="a fetched attempt directory")
    ap.add_argument("--out", type=Path, default=None, help="write-once JSON record")
    args = ap.parse_args()

    root = ARTIFACTS_DIR / args.reference / "attempts"
    attempts = sorted(
        d for kind in ("runs", "capability") for d in (root / kind).iterdir() if d.is_dir()
    )
    if args.machine is not None:
        spark = load_spark_config(args.spark)
        pinned = {r: spark.images[r]["image_id"] for r in ("trainer", "eval") if r in spark.images}
        machine = json.loads(args.machine.read_text())
        record = sr.machine_comparison(attempts, machine=machine, pinned=pinned)
        record["machine_receipt"] = str(args.machine)
    else:
        record = sr.machine_comparison(attempts, attempt=args.attempt)
    record = {"reference_artifacts": args.reference, **record}
    print(json.dumps(record, indent=1))
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x") as handle:
            handle.write(json.dumps(record, indent=1) + "\n")
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
