"""Create/poll a future-only durable job under the existing exclusive coordinator lock.

Does not release/alter legacy jobs, submit models, flush memory or resume failures. New
submissions use run_spark_sft.py prompt-path-training with the durable options and normal S3.
"""

import argparse
import fcntl
import json
from pathlib import Path

from evalaware.compute.spark import SparkAccess
from evalaware.sft import spark_run as sr
from evalaware.sft.durable_training import DurableJob
from evalaware.sft.recovery import load_recovery_config
from evalaware.utils.config import load_spark_config


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="durable-recovery")
    parser.add_argument("--job", type=Path, required=True)
    parser.add_argument("--coordinator-lock", type=Path, required=True)
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create")
    create.add_argument("--identity", type=Path, required=True)
    create.add_argument("--review", type=Path, required=True)
    create.add_argument("--spent-spark-hours", type=float, required=True)
    poll = sub.add_parser("poll")
    poll.add_argument("--spark", default="dgx-spark-b")
    sub.add_parser("pause")
    args = parser.parse_args()
    config = load_recovery_config(args.config)
    with args.coordinator_lock.open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if args.command == "create":
            DurableJob.create(
                args.job,
                config,
                identity=json.loads(args.identity.read_text()),
                gate=json.loads(args.review.read_text()),
                previous_charged_spark_hours=args.spent_spark_hours,
            )
            return 0
        job = DurableJob(args.job, config)
        if args.command == "pause":
            job.disconnected()
            return 4
        from evalaware.compute.spark import SparkUnreachableError

        spark = load_spark_config(args.spark)
        acc = SparkAccess(spark)
        segment = job.state["segments"][-1]
        run = segment["run"]
        root = sr.sft_root(spark)
        try:
            reading, _ = sr.poll_once(acc, f"{root}/runs/{run}", f"evalaware-train-{run}")
            history = None
            if reading.get("up") == 0 and reading.get("exit") is not None:
                remote = sr._remote_path(f"{root}/runs/{run}/watchdog.jsonl")
                raw = acc.run(f"cat {remote}", redact_stdout=False).check().stdout
                if len(raw) > 4 * 1024 * 1024:
                    raise ValueError("watchdog history exceeds bounded size")
                try:
                    history = [json.loads(line) for line in raw.splitlines()]
                except ValueError:
                    raise ValueError("watchdog history malformed; raw withheld") from None
            result = job.reconnect(lambda: reading, history)
        except SparkUnreachableError:
            job.disconnected()
            return 4
        print(result)
        return 0 if result == "poll-only" else 4


if __name__ == "__main__":
    raise SystemExit(main())
