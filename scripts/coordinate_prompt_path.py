"""Run the fixed EXP-038 chain after exact pre-use PASS; no automatic W analysis."""

from __future__ import annotations

import argparse
import fcntl
import time
from pathlib import Path

from evalaware.sft.prompt_path_runner import Runner, initialize
from evalaware.utils.config import load_prompt_path_study_config
from evalaware.utils.paths import ARTIFACTS_DIR


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="prompt-path-study")
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--code", required=True)
    init.add_argument("--review", type=Path, required=True)
    init.add_argument("--smoke", type=Path, required=True)
    init.add_argument("--staging-hours", type=float, required=True)
    init.add_argument("--local-hours", type=float, required=True)
    repair = sub.add_parser("resume-monitoring")
    repair.add_argument("--review", type=Path, required=True)
    repair.add_argument("--incident", type=Path, required=True)
    sub.add_parser("step")
    sub.add_parser("run")
    args = parser.parse_args()
    config = load_prompt_path_study_config(args.config)
    root = ARTIFACTS_DIR / config.artifact_root
    root.mkdir(parents=True, exist_ok=True)
    while True:
        with (root / "coordinator.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return 5
            if args.command == "init":
                initialize(
                    config,
                    commit=args.code,
                    review=args.review,
                    smoke=args.smoke,
                    staging_hours=args.staging_hours,
                    local_compute_hours=args.local_hours,
                )
                return 0
            try:
                runner = Runner(config)
                if args.command == "resume-monitoring":
                    return runner.resume_monitoring(args.review, args.incident)
                started = time.monotonic()
                result = runner.step()
                runner.state["local_compute_hours"] += (time.monotonic() - started) / 3600
                runner._step_started = None
                runner.save()
                if (
                    args.command == "run"
                    and result == 4
                    and runner.state.get("phase") == "training-and-capability-admitted"
                ):
                    result = runner.local_phase()
            except (ValueError, KeyError, OSError, RuntimeError):
                print("EXP-038 execution state unreadable; no launch", flush=True)
                return 3
        if args.command != "run" or result != 0:
            return result
        time.sleep(config.poll_seconds)


if __name__ == "__main__":
    raise SystemExit(main())
