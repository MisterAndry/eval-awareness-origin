"""Sequential, resumable coordinator of EXP-019's Spark jobs (evalaware.sft.coordinator).

Usage:
  uv run python scripts/coordinate_exp019.py init --env-hours 0.6     # once, before the first run
  uv run python scripts/coordinate_exp019.py step                      # every <= 30 min
  uv run python scripts/coordinate_exp019.py status
  uv run python scripts/coordinate_exp019.py --plan exp020 init|step|status   # EXP-020's family
  uv run python scripts/coordinate_exp019.py --plan exp020 resolve-flush --note <text>  # owner
  uv run python scripts/coordinate_exp019.py --plan exp020 resume --note <text>  # owner: inspected

`--plan` (default `exp019`, whose behaviour is unchanged) selects a `coordinator.Plan`: EXP-020's
plan coordinates five rank-128 trainings and then NLL, MMLU and IFEval for base and each adapter
(ADR-0025, ADR-0021 addendum of 2026-10-13), admitted by `coordinator.admit_plan_job`; its
capability launches use the declared evaluation version (`results/evaluation.json`), its
trainings the training version. Its attempts are fetched to `artifacts/EXP-020/attempts/
{runs,capability}/<run>/` (training runs with per-example losses, review F5; the quarter-epoch
adapters are fetched after the chain, `Plan.fetch_checkpoints`). After each admission,
`sync_runner_inputs` links the admitted attempt to the path the Stage 2 runner reads
(`runs/wild_free-seed<k>`, `capability/cap-<w>-<base|run>-exp020`) and rewrites
`results/capability-retries.json` from the ledger (`coordinator.runner_inputs`, review F2); every
step repeats it before its decision, so an interrupted handoff is completed (`runner_handoff`).
When the S3 check fails on memory alone, EXP-020's plan (`Plan.flush`) runs one agent page-cache
flush per job boundary (`run_spark_sft.py flush`, owner authorisation of 2026-10-13); a changed
state of another user's server after it stops the coordinator. The flush state lives in the
ledger: `flush_pending` is saved before the flush command runs and cleared only by its exit 0
(verified) or FLUSH_NOTHING_DONE; any other outcome stops the coordinator before any launch, at
every step and after a restart (`flush_block`), until `resolve-flush --note <text>` records the
owner's decision (targeted re-reviews of 2026-10-13). Flush receipts are audit records only.
The description below names EXP-019's paths; a plan's own artifacts directory, ledger, ceiling
and estimates replace them.
`step` holds an exclusive lock on the ledger (artifacts/EXP-019/coordinator-ledger.json) and takes
exactly one decision (`coordinator.next_action`):
- a running job: one `poll_script` reading and `poll_decision`. `wait` prints progress. An
  unreadable reading or `unknown` (container state or OOM counters unreadable) stops the
  coordinator with the attempt left open (no retry). `incident` (monitor below 8 GiB available,
  or kernel OOM kills between the run's start and end snapshots, for running and ended runs) and
  `lost` (no run directory or container without an exit code, missing or stale monitor after
  the grace period; a finalising run waits up to 10 min) first persist a pending stop (and, for
  an incident, the batch stop), then stop exactly that job's container; only a verified stop
  records the failure and clears the pending stop (else both stay and the coordinator stops);
  the next step completes any pending stop before anything else, even in a stopped batch.
  `fetch` (an exit code exists) fetches the run into its own directory
  (artifacts/EXP-019/{runs,capability}/<run>/; a training run's final adapter only after exit 0),
  charges the fetch and admission time to the Spark budget and admits it
  (`coordinator.admit_exp019`); a failed admission is a failure eligible for the one retry.
- otherwise: stop at a job's second failure, before used time + the next job's estimate + the
  cleanup reserve would exceed 60 h, or after 24 h of failing S3 checks; else, if S3 passes now,
  record the launch intent in the ledger first and launch the next job at the declared training
  version (results/training-version.json, committed before the first launch). A refused launch
  stops the coordinator for inspection; an intent whose run never appeared is reconciled as `lost`.
Every launch goes through scripts/run_spark_sft.py, which writes its own S3 receipt and manifest.
A Spark that cannot be reached (ssh exit 255 or a timeout) never changes the ledger: the step
prints that it is deferred and exits 0, and the next step retries. For the child CLI
(`run_spark_sft.py fetch | launch | capability`) this is its own exit status 75, never a later
reachability probe; a launch whose submission ended with 75 keeps its persisted intent, which
polling reconciles. Any other failure, reachable but failing, keeps its closed handling.
Exit codes: 0 progress, waiting or deferred, 3 stopped, 4 done, 5 another step holds the lock.
"""

from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import json
import re
import subprocess
import sys
import time

from evalaware.compute.spark import (
    FLUSH_NOTHING_DONE,
    SSH_UNREACHABLE,
    TRANSPORT_EXIT,
    SparkAccess,
    SparkUnreachableError,
    free_machine_failures,
    memory_only,
    replace_durably,
)
from evalaware.sft import coordinator as co
from evalaware.sft import spark_run as sr
from evalaware.utils.config import load_spark_config
from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT, experiment_dir

PLAN = co.EXP019_PLAN
EXP = PLAN.experiment
LEDGER = ARTIFACTS_DIR / PLAN.artifacts / "coordinator-ledger.json"
CEILING_HOURS = PLAN.ceiling_hours
RESERVE_HOURS = 0.5  # S5 cleanup and the last fetch
REPOLL_S = 20
DEFAULTS = PLAN.default_hours()  # EXP-019: train 8.0 (EXP-017 ≈ 7.8 h), NLL 0.2 (≈ 0.08 h)
RUN_FILES = ["manifest.json", "launch.sh", "launch.out", "start.txt", "end.txt", "monitor.tsv",
             "train.log", "exit_code"]  # fmt: skip
TRAIN_RESULTS = ["result/run.json", "result/steps.json", "result/steps.jsonl", "result/timing.json",
                 "result/accounting.json", "result/eval.jsonl"]  # fmt: skip
NLL_RESULTS = ["result/nll.json", "result/timing.json"]
LM_EVAL_RESULTS = ["result/argv.json", "result/timing.json"]  # plus result/lm_eval/ (--lm-eval)
RECORDED = ["result/constituents.npz", "result/row_examples.json"]  # plus --checkpoints (F5)


def run_dir(kind: str, run: str):  # noqa: ANN201
    """Local directory of one fetched attempt of the selected plan."""
    return co.exp019_dir(kind, run) if PLAN == co.EXP019_PLAN else co.job_dir(PLAN, kind, run)


def now() -> str:
    return dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def save(ledger: co.Ledger) -> None:
    """Publish the ledger atomically and durably before returning (`replace_durably`): the
    pending-flush flag must be on stable storage before the flush command runs (fourth targeted
    re-review of 2026-10-13, finding 1). A failure raises and nothing after it runs."""
    replace_durably(LEDGER, ledger.to_json())


def stop(ledger: co.Ledger, reason: str) -> int:
    ledger.stopped = reason
    save(ledger)
    print(f"stopped: {reason}")
    return 3


def declared_commit(name: str = "training-version.json") -> str:
    path = experiment_dir(EXP) / "results" / name
    commit = str(json.loads(path.read_text()).get("commit", "")) if path.exists() else ""
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise SystemExit(f"declare the version first (results/{name})")
    return commit


def uv(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["uv", "run", "python", *args], cwd=REPO_ROOT, capture_output=True, text=True
    )


def fetch(job: co.Job, attempt: co.Attempt, *, adapter: bool) -> int:
    """Fetch the attempt's records (and, for a successful training run, its final adapter).
    Returns the child's exit status: 0, TRANSPORT_EXIT (the Spark was unreachable during the
    fetch; nothing is concluded) or another failure."""
    dest = run_dir(job.kind, attempt.run)
    results = {"train": TRAIN_RESULTS, "nll": NLL_RESULTS}.get(job.kind, LM_EVAL_RESULTS)
    recorded = PLAN.fetch_recorded and job.kind == "train"
    files = RUN_FILES + results + (RECORDED if recorded else [])
    args = ["scripts/run_spark_sft.py", "--spark", PLAN.spark, "fetch", "--run", attempt.run,
            "--dest", str(dest.relative_to(REPO_ROOT))]  # fmt: skip
    if adapter:
        args.append("--adapter")
        if PLAN.fetch_checkpoints:
            args.append("--checkpoints")
    if job.kind in ("mmlu", "ifeval"):
        args.append("--lm-eval")
    out = uv(*args, "--files", *files)
    if out.returncode != 0:
        print(f"fetch of {attempt.run} failed ({out.returncode}): {out.stdout[-300:]}")
    return out.returncode


def flush_block(ledger: co.Ledger) -> int | None:
    """Third targeted re-review of 2026-10-13: an agent flush whose outcome is not verified
    (`ledger.flush_pending`, set before the flush command runs) stops the coordinator before any
    launch, at every step and after a restart, until the owner's decision is recorded
    (`resolve-flush`); an existing stop reason is kept. Returns None or the stop status."""
    if PLAN.flush and ledger.flush_pending:
        why = f"agent flush of {ledger.flush_pending} not verified; the owner decides"
        return stop(ledger, ledger.stopped or f"{why} (`resolve-flush`)")
    return None


def resolve_flush(ledger: co.Ledger, note: str) -> int:
    """Record the owner's decision on an unverified agent flush: append {flush, resolved, note}
    to `ledger.flush_resolutions`, clear `flush_pending` and, if the stop came from the flush,
    the stop. Run only on the owner's explicit decision. Returns 0, or 1 if nothing waits."""
    if not note.strip() or len(note) > 300:
        raise SystemExit("the note must have 1-300 characters")
    flush_stop = (ledger.stopped or "").startswith("agent flush")
    if not ledger.flush_pending and not flush_stop:
        print("no agent flush waits for a decision")
        return 1
    ledger.flush_resolutions.append({"flush": ledger.flush_pending, "resolved": now(),
                                     "note": note})  # fmt: skip
    ledger.flush_pending = None
    if flush_stop:
        ledger.stopped = None
    save(ledger)
    print("agent flush resolved")
    return 0


def resume(ledger: co.Ledger, note: str) -> int:
    """Record the owner's decision to resume after an inspected stop (batch log B-2026-10-14,
    2026-10-23 09:55Z): append {stopped, resumed, note} to `ledger.resumes` and clear the stop.
    Refused, changing nothing, without a stop, while a container stop is pending (the next step
    completes it first) and for an agent-flush stop or an unverified flush (`resolve-flush`
    decides those). Run only on the owner's explicit decision, or under the owner's standing
    authorisation of 2026-10-23 for an inspected redaction false alarm (batch log, 12:31Z).
    Returns 0, or 1 if refused."""
    if not note.strip() or len(note) > 300:
        raise SystemExit("the note must have 1-300 characters")
    why = (
        "nothing is stopped" if not ledger.stopped
        else "a container stop is pending" if ledger.pending_stop
        else "an agent flush waits for `resolve-flush`"
        if ledger.flush_pending or ledger.stopped.startswith("agent flush")
        else None
    )  # fmt: skip
    if why:
        print(f"not resumed: {why}")
        return 1
    ledger.resumes.append({"stopped": ledger.stopped, "resumed": now(), "note": note})
    ledger.stopped = None
    save(ledger)
    print("resumed")
    return 0


def deferred(what: str) -> int:
    """A transient connection failure: nothing in the ledger changes; the next step retries."""
    print(f"Spark unreachable during {what}; ledger unchanged; retrying at the next step")
    return 0


def end_time(job: co.Job, attempt: co.Attempt) -> str | None:
    path = run_dir(job.kind, attempt.run) / "end.txt"
    if path.exists():
        for line in path.read_text().splitlines():
            if line.startswith("time "):
                return line.split()[1]
    return None


def finish(
    acc: SparkAccess, ledger: co.Ledger, job: co.Job, attempt: co.Attempt, reading: dict,
    commit: str,
) -> int:  # fmt: skip
    """An ended run: fetch, charge overhead, admit, record. A fetch that fails because the Spark
    became unreachable changes nothing and is retried at the next step."""
    t0 = time.time()
    code = reading["exit"]
    rc = fetch(job, attempt, adapter=job.kind == "train" and code == 0)
    if rc == TRANSPORT_EXIT:
        return deferred(f"the fetch of {attempt.run}")
    attempt.exit_code = code
    attempt.ended = end_time(job, attempt) or now()
    if rc != 0:
        attempt.overhead_hours = (time.time() - t0) / 3600
        return stop(ledger, f"fetch of {attempt.run} failed; inspect before resuming")
    train_run = co.admitted_run(ledger, "train", job.arm, job.seed)
    evaluation = commit  # EXP-019: the NLL diagnostic runs at the training version
    if job.kind != "train" and PLAN.capability_version != "training-version.json":
        evaluation = declared_commit(PLAN.capability_version)
    try:
        co.admit_plan_job(
            PLAN, job.kind, job.arm, job.seed, attempt.run, train_run, commit, evaluation
        )
        attempt.admitted = True
    except ValueError as exc:
        attempt.admitted = False
        attempt.note = str(exc)[:500]
    attempt.overhead_hours = (time.time() - t0) / 3600
    save(ledger)
    print(f"{attempt.run}: ended {attempt.ended}, exit {code}, admitted {attempt.admitted} "
          f"{attempt.note}")  # fmt: skip
    if attempt.admitted:
        try:
            sync_runner_inputs(ledger)
        except ValueError as exc:
            return stop(ledger, f"runner inputs of {attempt.run}: {str(exc)[:300]}")
    return 0


def sync_runner_inputs(ledger: co.Ledger) -> None:
    """Review F2: link every admitted attempt to the Stage 2 runner's canonical input path and
    rewrite the experiment's capability retries record from the ledger (`co.runner_inputs`).
    A plan without a runner config does nothing (EXP-019)."""
    links, retries = co.runner_inputs(PLAN, ledger, ARTIFACTS_DIR)
    for made in co.link_runner_inputs(links):
        print(f"linked {made.relative_to(ARTIFACTS_DIR)} -> {made.readlink()}")
    if retries:  # atomic: an interrupted write never leaves a partial record (re-review R3)
        path = experiment_dir(EXP) / "results" / "capability-retries.json"
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(retries, indent=1, sort_keys=True) + "\n")
        tmp.replace(path)


def runner_handoff(ledger: co.Ledger) -> int | None:
    """Targeted re-review R3 of 2026-10-13: every step re-derives the runner's inputs from the
    durable ledger before any decision (`sync_runner_inputs`), so an admission saved before its
    links (a step interrupted between them) is completed at the next step, even when that step
    would report `done`. Returns None, or the stop status if a link is refused (an occupied
    canonical path; an existing stop reason is kept)."""
    try:
        sync_runner_inputs(ledger)
    except ValueError as exc:
        return stop(ledger, ledger.stopped or f"runner inputs: {str(exc)[:300]}")
    return None


def poll(acc: SparkAccess, ledger: co.Ledger, job: co.Job, attempt: co.Attempt, commit: str) -> int:
    root = sr.sft_root(acc.config)
    container = f"evalaware-train-{attempt.run}"
    try:
        # one read (`run`), never `SparkAccess.read`: a reply corrupted by redaction stops as
        # unreadable; four targeted reviews of 2026-10-23 found a replacement could hide stop
        # evidence (owner answer 1: inspected false alarms are resumed, batch log 12:31Z)
        out = acc.run(sr.poll_script(f"{root}/runs/{attempt.run}", container))
        reading = sr.parse_poll(out.check().stdout)
    except SparkUnreachableError:
        return deferred(f"the status poll of {attempt.run}")
    except (RuntimeError, ValueError) as exc:  # unreadable status: closed, no retry
        attempt.note = f"status unreadable: {str(exc)[:200]}"
        return stop(ledger, f"status of {attempt.run} unreadable; inspect before resuming")
    action, reason = co.poll_decision(reading, launched_epoch=co.epoch(attempt.launched))
    if action == "wait" and reason.startswith("wrapper alive without a container"):
        # legitimate only for seconds (container start, or exit before the finalising file):
        # read once more after a pause; the same state again is closed (no retry)
        time.sleep(REPOLL_S)
        try:
            again = sr.parse_poll(
                acc.run(sr.poll_script(f"{root}/runs/{attempt.run}", container)).check().stdout
            )
        except SparkUnreachableError:
            return deferred(f"the status re-read of {attempt.run}")
        except (RuntimeError, ValueError) as exc:
            attempt.note = f"status unreadable: {str(exc)[:200]}"
            return stop(ledger, f"status of {attempt.run} unreadable; inspect before resuming")
        reading = again
        action, reason = co.poll_decision(reading, launched_epoch=co.epoch(attempt.launched))
        if action == "wait" and reason.startswith("wrapper alive without a container"):
            attempt.note = f"unknown: {reason} (twice)"
            return stop(ledger, f"{attempt.run}: {reason} twice; inspect before resuming")
    if action == "fetch":
        return finish(acc, ledger, job, attempt, reading, commit)
    if action == "wait":
        mem = reading["min_mem"]
        shown = "n/a" if mem is None else f"{mem / 2**30:.1f} GiB"
        print(f"{attempt.run}: {reason}; min available {shown}; samples {reading['samples']}")
        return 0
    if action == "unknown":
        attempt.note = f"unknown: {reason}"
        return stop(ledger, f"{attempt.run}: {reason}; inspect before resuming")
    # incident or lost: the pending termination (and an incident's batch stop) is persisted
    # first, so an interrupted step is completed by the next one (`reconcile`) and can never
    # leave a retry-eligible ledger or a running container behind.
    ledger.pending_stop = attempt.run
    if action == "incident":
        ledger.stopped = f"host-memory incident during {attempt.run}: {reason}"
    attempt.note = f"{action}: {reason}; stopping the container"
    save(ledger)
    return terminate(acc, ledger, job, attempt, f"{action}: {reason}")


def terminate(
    acc: SparkAccess, ledger: co.Ledger, job: co.Job, attempt: co.Attempt, why: str
) -> int:
    """Stop the pending container and verify it; only then close the attempt as a failure and
    clear `pending_stop`. An unverified stop leaves both pending and stops the coordinator."""
    try:
        halt = acc.run(sr.stop_script(f"evalaware-train-{attempt.run}"))
    except SparkUnreachableError:
        return deferred(f"the stop of {attempt.run} (pending stop kept)")
    except RuntimeError as exc:  # reachable but failing: closed, pending stop kept
        return stop(ledger, ledger.stopped or f"{attempt.run}: stop failed ({str(exc)[:120]})")
    if halt.returncode == SSH_UNREACHABLE:
        return deferred(f"the stop of {attempt.run} (pending stop kept)")
    if halt.returncode != 0:
        attempt.note = f"{why}; termination unverified ({halt.stdout.strip()})"
        return stop(ledger, ledger.stopped or f"{attempt.run}: termination unverified")
    t0 = time.time()
    if fetch(job, attempt, adapter=False) == TRANSPORT_EXIT:
        return deferred(f"the record fetch of {attempt.run} (pending stop kept)")
    code = run_dir(job.kind, attempt.run) / "exit_code"
    attempt.exit_code = int(code.read_text().strip()) if code.exists() else None
    attempt.ended = end_time(job, attempt) or now()
    attempt.admitted = False
    attempt.note = f"{why}; container {halt.stdout.strip()}"
    attempt.overhead_hours = (time.time() - t0) / 3600
    ledger.pending_stop = None
    save(ledger)
    if ledger.stopped:
        print(f"stopped: {ledger.stopped}")
        return 3
    print(f"{attempt.run}: {why}; recorded as a failure")
    return 0


def reconcile(acc: SparkAccess, ledger: co.Ledger) -> int:
    """Complete a pending termination left by an interrupted step, before any other decision
    and even when the batch is stopped."""
    for job in ledger.jobs:
        for attempt in job.attempts:
            if attempt.run != ledger.pending_stop:
                continue
            if attempt.ended is None:
                return terminate(acc, ledger, job, attempt, "reconciled pending stop")
            try:
                halt = acc.run(sr.stop_script(f"evalaware-train-{attempt.run}"))
            except SparkUnreachableError:
                return deferred(f"the stop of {attempt.run} (pending stop kept)")
            except RuntimeError as exc:
                return stop(ledger, ledger.stopped or f"{attempt.run}: stop failed ({exc})"[:200])
            if halt.returncode == SSH_UNREACHABLE:
                return deferred(f"the stop of {attempt.run} (pending stop kept)")
            if halt.returncode != 0:
                return stop(ledger, ledger.stopped or f"{attempt.run}: unverified stop")
            ledger.pending_stop = None
            save(ledger)
            return 3 if ledger.stopped else 0
    return stop(ledger, f"pending stop names unknown run {ledger.pending_stop}")


def launch(acc: SparkAccess, ledger: co.Ledger, job: co.Job, run: str, commit: str) -> int:
    spark = acc.config
    try:
        reading = acc.probe()
    except SparkUnreachableError:
        return deferred(f"the S3 check before {run}")
    except (RuntimeError, ValueError) as exc:  # reachable but failing, or a failed query: closed
        return stop(ledger, f"S3 check before {run} failed: {str(exc)[:160]}")
    failures = free_machine_failures(
        reading,
        sr.s3_memory_gib(spark, job.kind),
        max_other_gpu_processes=int(spark.thresholds.get("max_other_gpu_processes", 0)),
    )
    receipts = str((experiment_dir(EXP) / "results" / "receipts").relative_to(REPO_ROOT))
    if PLAN.flush and memory_only(failures) and co.flush_due(ledger, ledger.last_flush):
        # one agent flush per job boundary (owner authorisation, ADR-0021 addendum of 2026-10-13);
        # its state is durable before the command runs, and only exit 0 (verified) or
        # FLUSH_NOTHING_DONE clears it (third targeted re-review)
        previous = ledger.last_flush
        ledger.flush_pending = ledger.last_flush = now()
        save(ledger)
        out = uv("scripts/run_spark_sft.py", "--spark", PLAN.spark, "flush", "--for", job.kind,
                 "--receipts", receipts)  # fmt: skip
        print(f"flush before {run}: exit {out.returncode}")
        if out.returncode not in (0, FLUSH_NOTHING_DONE):
            why = "another user's state changed or the flush was not verified"
            return stop(ledger, f"agent flush before {run}: exit {out.returncode}; {why}")
        pending = ledger.flush_pending
        ledger.flush_pending = None
        if out.returncode == FLUSH_NOTHING_DONE:
            ledger.last_flush = previous  # nothing was attempted at this boundary
        try:
            save(ledger)
        except BaseException:  # not known to be durable: put the block back (fifth re-review);
            # it holds only if this second save is published (sixth re-review, low)
            ledger.flush_pending, ledger.last_flush = pending, pending
            save(ledger)
            raise
        if out.returncode == 0:
            try:
                reading = acc.probe()
            except SparkUnreachableError:
                return deferred(f"the S3 check after the flush before {run}")
            except (RuntimeError, ValueError) as exc:  # a failed or malformed query: closed
                return stop(
                    ledger, f"S3 check after the flush before {run} failed: {str(exc)[:160]}"
                )
            failures = free_machine_failures(
                reading,
                sr.s3_memory_gib(spark, job.kind),
                max_other_gpu_processes=int(spark.thresholds.get("max_other_gpu_processes", 0)),
            )
    reason = co.s3_wait(ledger, not failures, now())
    if reason:
        return stop(ledger, reason)
    if failures:
        save(ledger)
        print(f"S3 not met, waiting since {ledger.s3_wait_since}: {failures}")
        return 0
    if job.kind == "train":
        tag = co.train_tag(job, PLAN)
        args = ["scripts/run_spark_sft.py", "--spark", PLAN.spark, "launch", "--config",
                PLAN.arms_config, "--arm", job.arm, "--seed", str(job.seed), "--released",
                "--code", commit, "--receipts", receipts]  # fmt: skip
        args += ["--tag", tag] if tag else []
    else:
        if PLAN.capability_version != "training-version.json":
            commit = declared_commit(PLAN.capability_version)
        train_run = co.admitted_run(ledger, "train", job.arm, job.seed)
        which = [] if job.arm == co.BASE else ["--run", train_run]
        args = ["scripts/run_spark_sft.py", "--spark", PLAN.spark, "capability", "--what",
                job.kind, *which, "--tag", co.nll_tag(job, PLAN), "--config", PLAN.arms_config,
                "--code", commit, "--receipts", receipts]  # fmt: skip
    attempt = co.Attempt(run=run, launched=now(), note="launch submitted")
    job.attempts.append(attempt)
    save(ledger)  # the intent is durable before submission; a crash is reconciled by polling
    out = uv(*args)
    failed = out.returncode != 0 or "started" not in out.stdout or run not in out.stdout
    if out.returncode == TRANSPORT_EXIT:  # the outcome is unknown: keep the intent; polls reconcile
        attempt.note = "launch submitted; outcome unknown (Spark unreachable)"
        save(ledger)
        return deferred(f"the launch of {run} (intent kept)")
    if failed:
        attempt.ended, attempt.admitted = attempt.launched, False
        attempt.note = f"launch refused: {out.stdout[-200:]} {out.stderr[-200:]}"
        return stop(ledger, f"launch of {run} refused; inspect before resuming")
    attempt.note = ""
    save(ledger)
    print(f"launched {run} at {attempt.launched}")
    return 0


def main() -> int:
    global PLAN, EXP, LEDGER, CEILING_HOURS, DEFAULTS
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--plan", default="exp019", choices=sorted(co.PLANS))
    sub = ap.add_subparsers(dest="cmd", required=True)
    ini = sub.add_parser("init")
    ini.add_argument("--env-hours", type=float, required=True)
    sub.add_parser("step")
    sub.add_parser("status")
    res = sub.add_parser("resolve-flush", help="the owner's decision on an unverified agent flush")
    res.add_argument("--note", required=True, help="the decision, 1-300 characters, no hosts")
    rsm = sub.add_parser("resume", help="the owner's decision to resume after an inspected stop")
    rsm.add_argument("--note", required=True, help="the decision, 1-300 characters, no hosts")
    args = ap.parse_args()
    if co.PLANS[args.plan] != PLAN:  # another plan than the module default (EXP-019)
        PLAN = co.PLANS[args.plan]
        EXP, CEILING_HOURS, DEFAULTS = PLAN.experiment, PLAN.ceiling_hours, PLAN.default_hours()
        LEDGER = ARTIFACTS_DIR / PLAN.artifacts / "coordinator-ledger.json"
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.with_suffix(".lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("another step holds the ledger lock")
            return 5
        if args.cmd == "init":
            if LEDGER.exists():
                raise SystemExit(f"{LEDGER} exists")
            save(co.new_ledger(args.env_hours, PLAN))
            print(f"ledger created: {LEDGER}")
            return 0
        ledger = co.Ledger.from_json(LEDGER.read_text())
        if args.cmd == "resolve-flush":
            return resolve_flush(ledger, args.note)
        if args.cmd == "resume":
            return resume(ledger, args.note)
        t = now()
        if args.cmd == "status":
            print(json.dumps({
                "used_hours": round(co.used_hours(ledger, t), 2),
                "done": [j.key for j in ledger.jobs if j.done],
                "failures": {j.key: j.failures for j in ledger.jobs if j.failures},
                "stopped": ledger.stopped, "s3_wait_since": ledger.s3_wait_since,
                "flush_pending": ledger.flush_pending, "last_flush": ledger.last_flush,
            }, indent=1))  # fmt: skip
            return 0
        commit = declared_commit()
        if ledger.pending_stop:
            return reconcile(SparkAccess(load_spark_config(PLAN.spark)), ledger)
        halted = runner_handoff(ledger)
        if halted is None:
            halted = flush_block(ledger)
        if halted is not None:
            return halted
        action, what = co.next_action(
            ledger, t, ceiling_hours=CEILING_HOURS, defaults=DEFAULTS, reserve_hours=RESERVE_HOURS,
            plan=PLAN,
        )  # fmt: skip
        if action == "stopped":
            return stop(ledger, what)
        if action == "done":
            print("all jobs admitted")
            return 4
        acc = SparkAccess(load_spark_config(PLAN.spark))
        if action == "poll":
            return poll(acc, ledger, *what, commit)
        return launch(acc, ledger, *what, commit)


if __name__ == "__main__":
    sys.exit(main())
