"""Sequential, resumable coordinator of EXP-019's Spark jobs (evalaware.sft.coordinator).

Usage:
  uv run python scripts/coordinate_exp019.py init --env-hours 0.6     # once, before the first run
  uv run python scripts/coordinate_exp019.py step                      # every <= 30 min
  uv run python scripts/coordinate_exp019.py status
`step` takes exactly one decision (`coordinator.next_action`) on the local ledger
artifacts/EXP-019/coordinator-ledger.json:
- a running job: print progress; fetch its monitor and stop on a host-memory incident (< 8 GiB
  available); when it has ended, fetch it into artifacts/EXP-019/{runs,capability}/<run name>/
  (training with its final adapter) and admit it (`admit_training_run` / `admit_nll_run`);
- otherwise: stop after a job's second failure, before the 60 h Spark ceiling would be exceeded
  (used time + the next job's estimate) or after 24 h of failing S3 checks; else, if the S3 check
  passes now, launch the next job of the fixed order (six trainings, then six NLL runs) at the
  declared training version (results/training-version.json, committed before the first launch).
Every launch goes through scripts/run_spark_sft.py, which writes its own S3 receipt and manifest.
Exit codes: 0 progress or waiting, 3 stopped, 4 done.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

from evalaware.compute.spark import SparkAccess, free_machine_failures
from evalaware.sft import coordinator as co
from evalaware.sft import spark_run as sr
from evalaware.utils.config import load_spark_config
from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT, experiment_dir

EXP = "EXP-019-s2-glimmer-stem-arm"
CONFIG = co.EXP019_CONFIG
SPARK = co.EXP019_SPARK
LEDGER = ARTIFACTS_DIR / "EXP-019" / "coordinator-ledger.json"
CEILING_HOURS = 60.0
DEFAULTS = {"train": 8.0, "nll": 0.2}  # EXP-017: ≈ 7.8 h + recording; NLL ≈ 0.08 h


def now() -> str:
    return dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def save(ledger: co.Ledger) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    tmp = LEDGER.with_suffix(".tmp")
    tmp.write_text(ledger.to_json())
    tmp.replace(LEDGER)


def declared_commit() -> str:
    path = experiment_dir(EXP) / "results" / "training-version.json"
    commit = str(json.loads(path.read_text()).get("commit", ""))
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise SystemExit("declare the training version (results/training-version.json) first")
    return commit


def uv(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["uv", "run", "python", *args], cwd=REPO_ROOT, capture_output=True, text=True
    )


def end_time(run_dir: Path) -> str:
    for line in (run_dir / "end.txt").read_text().splitlines():
        if line.startswith("time "):
            return line.split()[1]
    raise ValueError("end.txt has no time")


def poll(acc: SparkAccess, ledger: co.Ledger, job: co.Job, attempt: co.Attempt, commit: str) -> int:
    root = sr.sft_root(acc.config)
    run_rel = f"{root}/runs/{attempt.run}"
    state = sr.parse_progress(
        acc.run(sr.progress_script(run_rel, f"evalaware-train-{attempt.run}")).check().stdout
    )
    try:
        monitor = acc.fetch_bytes(f"{run_rel}/monitor.tsv").decode()
        mem = sr.parse_monitor(monitor)["min_mem_available_bytes"]
    except RuntimeError:  # not written yet in the first seconds of a run
        mem = None
    if co.memory_incident(mem):
        ledger.stopped = f"host-memory incident during {attempt.run}: min available {mem} B"
        save(ledger)
        print(ledger.stopped)
        return 3
    if state["state"] == "running":
        shown = "n/a" if mem is None else f"{mem / 2**30:.1f} GiB"
        print(f"{attempt.run}: running; min available {shown}; {state['rest']}")
        return 0
    dest = co.exp019_dir(job.kind, attempt.run)
    args = ["scripts/run_spark_sft.py", "--spark", SPARK, "fetch", "--run", attempt.run,
            "--dest", str(dest.relative_to(REPO_ROOT))]  # fmt: skip
    if job.kind == "train":
        args.append("--adapter")
    else:
        args += ["--files", *sr_files_nll()]
    out = uv(*args)
    if out.returncode != 0:
        ledger.stopped = f"fetch of {attempt.run} failed: {out.stderr[-300:]}"
        save(ledger)
        print(ledger.stopped)
        return 3
    attempt.ended = end_time(dest)
    attempt.exit_code = int((dest / "exit_code").read_text().strip())
    train_run = co.admitted_run(ledger, "train", job.arm, job.seed)
    try:
        co.admit_exp019(job.kind, job.arm, job.seed, attempt.run, train_run, commit)
        attempt.admitted = True
    except ValueError as exc:
        attempt.admitted = False
        attempt.note = str(exc)[:500]
    save(ledger)
    print(f"{attempt.run}: ended {attempt.ended}, exit {attempt.exit_code}, "
          f"admitted {attempt.admitted} {attempt.note}")  # fmt: skip
    return 0


def sr_files_nll() -> list[str]:
    return ["manifest.json", "launch.sh", "start.txt", "end.txt", "monitor.tsv", "train.log",
            "exit_code", "result/nll.json", "result/timing.json"]  # fmt: skip


def launch(acc: SparkAccess, ledger: co.Ledger, job: co.Job, run: str, commit: str) -> int:
    spark = acc.config
    reading = acc.probe()
    failures = free_machine_failures(
        reading,
        spark.thresholds["min_available_memory_gib"],
        max_other_gpu_processes=int(spark.thresholds.get("max_other_gpu_processes", 0)),
    )
    stop = co.s3_wait(ledger, not failures, now())
    if stop:
        ledger.stopped = stop
        save(ledger)
        print(stop)
        return 3
    if failures:
        save(ledger)
        print(f"S3 not met, waiting since {ledger.s3_wait_since}: {failures}")
        return 0
    receipts = str((experiment_dir(EXP) / "results" / "receipts").relative_to(REPO_ROOT))
    if job.kind == "train":
        tag = f"retry{len(job.attempts)}" if job.attempts else ""
        args = ["scripts/run_spark_sft.py", "--spark", SPARK, "launch", "--config", CONFIG,
                "--arm", job.arm, "--seed", str(job.seed), "--released", "--code", commit,
                "--receipts", receipts, *(["--tag", tag] if tag else [])]  # fmt: skip
    else:
        train_run = co.admitted_run(ledger, "train", job.arm, job.seed)
        args = ["scripts/run_spark_sft.py", "--spark", SPARK, "capability", "--what", "nll",
                "--run", train_run, "--tag", co.nll_tag(job), "--config", CONFIG,
                "--code", commit, "--receipts", receipts]  # fmt: skip
    started = now()
    out = uv(*args)
    if out.returncode != 0 or "started" not in out.stdout or run not in out.stdout:
        ledger.stopped = f"launch of {run} refused: {out.stdout[-300:]} {out.stderr[-300:]}"
        save(ledger)
        print(ledger.stopped)
        return 3
    job.attempts.append(co.Attempt(run=run, launched=started))
    save(ledger)
    print(f"launched {run} at {started}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    ini = sub.add_parser("init")
    ini.add_argument("--env-hours", type=float, required=True)
    sub.add_parser("step")
    sub.add_parser("status")
    args = ap.parse_args()
    if args.cmd == "init":
        if LEDGER.exists():
            raise SystemExit(f"{LEDGER} exists")
        save(co.new_ledger(args.env_hours))
        print(f"ledger created: {LEDGER}")
        return 0
    ledger = co.Ledger.from_json(LEDGER.read_text())
    t = now()
    if args.cmd == "status":
        done = [j.key for j in ledger.jobs if j.done]
        print(json.dumps({"used_hours": round(co.used_hours(ledger, t), 2), "done": done,
                          "stopped": ledger.stopped, "s3_wait_since": ledger.s3_wait_since},
                         indent=1))  # fmt: skip
        return 0
    commit = declared_commit()
    action, what = co.next_action(ledger, t, ceiling_hours=CEILING_HOURS, defaults=DEFAULTS)
    if action == "stopped":
        ledger.stopped = what
        save(ledger)
        print(f"stopped: {what}")
        return 3
    if action == "done":
        print("all jobs admitted")
        return 4
    acc = SparkAccess(load_spark_config(SPARK))
    if action == "poll":
        job, attempt = what
        return poll(acc, ledger, job, attempt, commit)
    job, run = what
    return launch(acc, ledger, job, run, commit)


if __name__ == "__main__":
    sys.exit(main())
