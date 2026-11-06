"""Durable EXP-038 sequential execution; no W scoring or automatic research successor.

Uses the established redacting Spark transport/flush and launch/fetch CLI. Submission
intent precedes every launch; an unknown SSH outcome is polled, never resubmitted.
One persisted flush per boundary; any unverified cleanup/flush blocks subsequent work.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

from evalaware.compute.spark import (
    FLUSH_NOTHING_DONE,
    TRANSPORT_EXIT,
    SparkAccess,
    SparkUnreachableError,
    free_machine_failures,
    memory_only,
    replace_durably,
)
from evalaware.sft import coordinator as co
from evalaware.sft import spark_run as sr
from evalaware.sft.prompt_path_7b import check_host, check_pair
from evalaware.sft.prompt_path_study import capacity, cumulative_resources, plan
from evalaware.sft.prompt_path_training import admit_training, check_supervisor, supervise
from evalaware.utils.config import (
    PromptPathStudyConfig,
    load_capability_config,
    load_prompt_path_config,
    load_spark_config,
)
from evalaware.utils.paths import ARTIFACTS_DIR, DATA_DIR, REPO_ROOT, experiment_dir


def now() -> str:
    """Return the coordinator's UTC clock in the existing ledger format."""
    return dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def file_sha(path: Path) -> str:
    """Return a streaming file hash without loading model weights into memory."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def config_sha(config: PromptPathStudyConfig) -> str:
    """Bind all adopted study parameters, including resource and graph identities."""
    return hashlib.sha256(json.dumps(asdict(config), sort_keys=True).encode()).hexdigest()


def initialize(
    config: PromptPathStudyConfig,
    *,
    commit: str,
    review: Path,
    smoke: Path,
    staging_hours: float,
    local_compute_hours: float,
) -> Path:
    """Initialize once after reviewed-source staging and complete EXP-037 admission.

    The caller supplies measured staging overhead and a conservative pre-use local charge.
    No remote launch occurs here. Later inference/extraction still has its own gate.
    """
    import math
    import re

    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("full source commit required")
    if any(not math.isfinite(x) or x < 0 for x in (staging_hours, local_compute_hours)):
        raise ValueError("nonnegative finite resource charges required")
    gate = json.loads(review.read_text())
    if gate.get("verdict") != "pass" or gate.get("source_commit") != commit:
        raise ValueError("exact fresh decisive pre-use PASS required")
    if gate.get("config_sha256") != config_sha(config):
        raise ValueError("review did not cover these study parameters")
    engineering = json.loads(smoke.read_text())
    if engineering.get("pass") is not True:
        raise ValueError("complete engineering pair not admitted")
    check_pair(engineering["open"], engineering["blocked"])
    folder = ARTIFACTS_DIR / config.artifact_root
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "coordinator-ledger.json"
    if target.exists():
        raise FileExistsError("study ledger exists; never reset resource or submission history")
    names = subprocess.check_output(
        [
            "git",
            "ls-tree",
            "-r",
            "--name-only",
            commit,
            "--",
            "src",
            "scripts",
            "configs",
            "pyproject.toml",
            "uv.lock",
        ],
        cwd=REPO_ROOT,
        text=True,
    ).splitlines()
    contract = {}
    for name in names:
        expected = hashlib.sha256(
            subprocess.check_output(["git", "show", f"{commit}:{name}"], cwd=REPO_ROOT)
        ).hexdigest()
        if file_sha(REPO_ROOT / name) != expected:
            raise ValueError("local execution source differs from reviewed source")
        contract[name] = expected
    state = {
        "commit": commit,
        "config_sha256": config_sha(config),
        "source_contract": contract,
        "review_sha256": file_sha(review),
        "allow_analysis": gate.get("allow_analysis") is True,
        "smoke_sha256": file_sha(smoke),
        "reference_platform": engineering["open"]["platform"],
        "ledger": json.loads(
            co.new_ledger(
                engineering["elapsed_seconds"] / 3600 + staging_hours, plan(config)
            ).to_json()
        ),
        "local_compute_hours": local_compute_hours,
        "resources": {},
        "admitted": {},
        "started": now(),
        "phase": "ready",
    }
    # Exclusive reservation remains even if publication is interrupted.
    with target.open("x") as handle:
        handle.write(json.dumps(state, indent=1) + "\n")
        handle.flush()
        import os

        os.fsync(handle.fileno())
    return target


class Runner:
    """One locked coordinator step; I/O functions stay injectable for synthetic checks."""

    def __init__(self, config: PromptPathStudyConfig):
        self.config = config
        self.plan = plan(config)
        self.spark = load_spark_config(config.spark)
        self.graph = load_prompt_path_config(config.graph_config)
        self.root = ARTIFACTS_DIR / config.artifact_root
        self.path = self.root / "coordinator-ledger.json"
        self.receipts = experiment_dir(config.experiment) / "results/receipts"
        self.state = json.loads(self.path.read_text())
        self.ledger = co.Ledger.from_json(json.dumps(self.state["ledger"]))
        self.acc = SparkAccess(self.spark)

    def save(self) -> None:
        """Publish state atomically and durably before or after external actions."""
        self.state["ledger"] = json.loads(self.ledger.to_json())
        replace_durably(self.path, json.dumps(self.state, indent=1) + "\n")

    def stop(self, reason: str) -> int:
        """Persist a finite stop; this method never resets a failed family."""
        self.ledger.stopped = reason
        self.save()
        print(f"EXP-038 stopped: {reason}", flush=True)
        return 3

    def child(self, *args: str) -> subprocess.CompletedProcess:
        """Run the existing CLI with redacted transport output; retain the operation log."""
        timeout = (
            self.config.fetch_reserve_hours * 3600
            if args[0] == "fetch"
            else self.config.operation_timeout_seconds
        )
        process = subprocess.Popen(
            [
                "uv",
                "run",
                sys.executable,
                "scripts/run_spark_sft.py",
                "--spark",
                self.config.spark,
                *args,
            ],
            cwd=REPO_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )
        try:
            stdout, stderr = process.communicate(timeout=timeout)
            result = subprocess.CompletedProcess(process.args, process.returncode, stdout, stderr)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            try:
                stdout, stderr = process.communicate(timeout=self.config.cleanup_seconds)
            except subprocess.TimeoutExpired:
                if process.stdout:
                    process.stdout.close()
                if process.stderr:
                    process.stderr.close()
                stdout, stderr = "", "CLI deadline; outcome unknown"
            result = subprocess.CompletedProcess(process.args, TRANSPORT_EXIT, stdout, stderr)
        logs = self.root / "operation-logs"
        logs.mkdir(parents=True, exist_ok=True)
        name = f"{dt.datetime.now(dt.UTC).strftime('%Y%m%dT%H%M%S%fZ')}.txt"
        (logs / name).write_text(result.stdout + "\n" + result.stderr)
        return result

    def verify_source(self) -> None:
        """Reject changed execution files/config, without requiring docs/results to stay clean."""
        if config_sha(self.config) != self.state["config_sha256"]:
            raise ValueError("study parameters drifted")
        if any(
            file_sha(REPO_ROOT / name) != digest
            for name, digest in self.state["source_contract"].items()
        ):
            raise ValueError("reviewed execution source drifted")

    def reachable(self) -> None:
        """Clear only the transport-outage clock after a successful fresh observation."""
        if "unreachable_since" in self.state:
            del self.state["unreachable_since"]
            self.save()

    def resume_monitoring(self, review: Path, incident: Path) -> int:
        """Resume this one inspected poll-redaction stop after exact changed-risk PASS.

        Preserve the executed producer commit, attempts and every resource charge. Only the
        reviewed local transport/monitor files may change; no new producer archive is staged.
        A single fresh cumulative poll must retain the incident's adverse evidence and pass
        unchanged incident rules. No reread, failed-job retry or generic stop reset.
        """
        import math

        gate = json.loads(review.read_text())
        if (
            gate.get("verdict") != "pass"
            or gate.get("allow_monitor_resume") is not True
            or gate.get("producer_commit") != self.state["commit"]
            or gate.get("config_sha256") != config_sha(self.config)
            or self.state["config_sha256"] != config_sha(self.config)
            or self.state.get("monitor_repair")
            or self.ledger.stopped != "source/resource/admission state unverified"
            or self.ledger.pending_stop
            or self.ledger.flush_pending
        ):
            raise ValueError("exact reviewed monitor-repair gate required")
        commit = sr.resolve_commit(gate["source_commit"])
        permitted = {
            "src/evalaware/compute/spark.py",
            "src/evalaware/sft/spark_run.py",
            "src/evalaware/sft/prompt_path_runner.py",
            "scripts/coordinate_prompt_path.py",
        }
        changes = set(
            subprocess.check_output(
                [
                    "git",
                    "diff",
                    "--name-only",
                    self.state["commit"],
                    commit,
                    "--",
                    *sr.ARCHIVE_PATHS,
                ],
                cwd=REPO_ROOT,
                text=True,
            ).splitlines()
        )
        if not changes or not changes <= permitted or changes != set(gate["changed_runtime_paths"]):
            raise ValueError("repair changes more than the reviewed local monitor")
        names = subprocess.check_output(
            ["git", "ls-tree", "-r", "--name-only", self.state["commit"], "--", *sr.ARCHIVE_PATHS],
            cwd=REPO_ROOT,
            text=True,
        ).splitlines()
        if set(names) != set(self.state["source_contract"]):
            raise ValueError("complete original runtime contract required")
        contract = {}
        for name, previous in self.state["source_contract"].items():
            old = hashlib.sha256(
                subprocess.check_output(
                    ["git", "show", f"{self.state['commit']}:{name}"],
                    cwd=REPO_ROOT,
                )
            ).hexdigest()
            new = hashlib.sha256(
                subprocess.check_output(
                    ["git", "show", f"{commit}:{name}"],
                    cwd=REPO_ROOT,
                )
            ).hexdigest()
            if previous != old or (name not in changes and new != old):
                raise ValueError("previous source contract or scientific source differs")
            if file_sha(REPO_ROOT / name) != new:
                raise ValueError("local source differs from reviewed monitor repair")
            contract[name] = new
        if not changes <= set(contract):
            raise ValueError("repair source contract incomplete")
        incident = incident.resolve()
        if not incident.is_relative_to((self.root / "observations").resolve()):
            raise ValueError("saved incident observation required")
        text = incident.read_text()
        if file_sha(incident) != gate["incident_sha256"]:
            raise ValueError("incident differs from reviewed evidence")
        damaged = [line for line in text.splitlines() if "<redacted>" in line]
        if len(damaged) != 1 or not damaged[0].startswith("last_sample "):
            raise ValueError("not the reviewed timestamp collision")
        old_poll = sr.parse_poll(text.replace("<redacted>", "0"))
        active = [(j, a) for j in self.ledger.jobs for a in j.attempts if a.ended is None]
        if len(active) != 1 or active[0][1].run != gate["run"]:
            raise ValueError("same single active attempt required")
        _, attempt = active[0]
        poll, display = sr.poll_once(
            self.acc,
            f"{sr.sft_root(self.spark)}/runs/{attempt.run}",
            f"evalaware-train-{attempt.run}",
        )
        action, _ = co.poll_decision(
            poll,
            launched_epoch=co.epoch(attempt.launched),
            stale_s=self.config.monitor_interval_seconds + self.config.monitor_slack_seconds,
            floor_gib=self.config.min_available_gib_observed,
        )
        if (
            action != "wait"
            or poll["exit"] is not None
            or poll["up"] != 1
            or poll["oom_start"] != old_poll["oom_start"]
            or poll["oom_now"] != old_poll["oom_now"]
            or poll["min_mem"] is None
            or old_poll["min_mem"] is None
            or poll["min_mem"] > old_poll["min_mem"]
            or poll["samples"] < old_poll["samples"]
        ):
            raise ValueError("cumulative incident evidence does not permit monitor resume")
        hours = gate["local_repair_hours"]
        if not isinstance(hours, (int, float)) or not math.isfinite(hours) or hours < 0:
            raise ValueError("finite repair-work charge required")
        self.state["local_compute_hours"] += hours
        self.resource_gate()  # keeps the old stop if inventory/limits are unverified
        recovery = self.root / "monitor-repair-observation.txt"
        recovery.open("x").write(display)
        record = {
            "time": now(),
            "source_commit": commit,
            "producer_commit": self.state["commit"],
            "review_sha256": file_sha(review),
            "incident_sha256": file_sha(incident),
            "previous_stop": self.ledger.stopped,
            "local_repair_hours": hours,
        }
        self.state["source_contract"] = contract
        self.state["monitor_repair"] = record
        self.ledger.resumes.append(record)
        self.ledger.stopped = None
        self.save()
        print(
            "reviewed monitor resumed; original producer/attempt/resource history retained",
            flush=True,
        )
        return 0

    def local_bytes(self) -> int:
        """Inventory new retained artifacts; directory aliases do not duplicate their targets."""
        roots = [self.root, ARTIFACTS_DIR / "EXP-037"]
        roots += list((ARTIFACTS_DIR / "activations").glob(f"{self.config.cache_prefix}-*"))
        return sum(
            p.stat().st_size
            for root in roots
            if root.exists()
            for p in root.rglob("*")
            if p.is_file() and not p.is_symlink()
        )

    def remote_bytes(self) -> int:
        """Inventory only this family's named paths plus its staging and engineering scope."""
        root = sr.sft_root(self.spark)
        paths = [
            f"{root}/code/{self.state['commit']}",
            f"{root}/code/{self.state['commit']}.tar.gz",
            f"{root}/arms/{self.graph.arms_config}",
            f"{root}/capability",
            f"{root}/capability.tar.gz",
            f"{root}/runs/prompt-path-open-seed1000-exp037",
            f"{root}/runs/prompt-path-blocked-seed1000-exp037",
        ]
        for job in self.ledger.jobs:
            paths += [f"{root}/runs/{a.run}" for a in job.attempts]
        lines = []
        for path in sorted(set(paths)):
            remote = sr._remote_path(path)
            lines.append(f'if [ -e "{remote}" ]; then du -sb "{remote}" | cut -f1; else echo 0; fi')
        output = (
            self.acc.run("set -e\nset -o pipefail\n" + "\n".join(lines) + "\n", timeout_s=60)
            .check()
            .stdout.split()
        )
        if len(output) != len(lines) or not all(x.isdigit() for x in output):
            raise ValueError("remote artifact inventory unreadable")
        return sum(map(int, output))

    def poll_launched_epoch(self, attempt: co.Attempt) -> float:
        """Return the physical segment startup clock; legacy uses its sole intent time."""
        return co.epoch(attempt.launched)

    def physical_run(self, attempt: co.Attempt) -> str:
        """Return this intent's current physical container name; legacy has one segment."""
        return attempt.run

    def where(self, job: co.Job, attempt: co.Attempt) -> Path:
        """Return the unique fetched attempt path."""
        return (
            self.root / "attempts" / ("runs" if job.kind == "train" else "capability") / attempt.run
        )

    def terminate(self, run: str) -> int:
        """Stop only the named labelled project container; uncertainty remains sticky."""
        self.ledger.pending_stop = run
        self.save()
        try:
            owners = [j for j in self.ledger.jobs if any(a.run == run for a in j.attempts)]
            if len(owners) != 1 or owners[0].kind not in self.config.job_wall_hours:
                return self.stop("termination ownership unverified")
            role = "trainer" if owners[0].kind == "train" else "eval"
            attempt = next(a for a in owners[0].attempts if a.run == run)
            physical = self.physical_run(attempt)
            output = (
                self.acc.run(
                    sr.stop_script(
                        f"evalaware-train-{physical}",
                        role=role,
                    ),
                    timeout_s=120,
                )
                .check()
                .stdout.strip()
            )
        except (RuntimeError, SparkUnreachableError):
            return self.stop("owned-container termination unverified")
        if output not in {"stopped", "absent"}:
            return self.stop("owned-container termination unverified")
        self.ledger.pending_stop = None
        return self.stop("registered incident; owned container stopped")

    def resource_gate(
        self,
        *,
        attempt: co.Attempt | None = None,
        charge_started: float | None = None,
    ) -> None:
        """Audit fresh inventories, charging completion/query time even on failure."""
        started = time.monotonic() if charge_started is None else charge_started
        try:
            remote = self.remote_bytes()
            local = self.local_bytes()
            free = shutil.disk_usage(REPO_ROOT).free
        finally:
            elapsed = (time.monotonic() - started) / 3600
            if attempt is None:
                self.ledger.env_hours += elapsed
            else:
                attempt.overhead_hours += elapsed
            if getattr(self, "_step_started", None) is None:
                self.state["local_compute_hours"] += elapsed
            self.save()
        step_started = getattr(self, "_step_started", None)
        pending_local = 0 if step_started is None else (time.monotonic() - step_started) / 3600
        self.state["last_resource_audit"] = cumulative_resources(
            self.config,
            charged_spark_hours=self.used_hours(),
            local_compute_hours=self.state["local_compute_hours"] + pending_local,
            local_new_bytes=local,
            local_free_bytes=free,
            remote_new_bytes=remote,
        )
        self.save()

    def finish(self, job: co.Job, attempt: co.Attempt, reading: dict) -> int:
        """Fetch once per attempt path; admit all identities before advancing."""
        if reading.get("up") != 0:
            self.ledger.stopped = "completion container absence unverified"
            return self.terminate(attempt.run)
        started = time.monotonic()
        fetch_clocks = self.state.setdefault("fetch_started", {})
        first = fetch_clocks.setdefault(attempt.run, now())
        if co.epoch(now()) - co.epoch(first) > self.config.unreachable_seconds:
            return self.stop("fetch did not complete within its finite recovery window")
        self.save()
        if (
            self.used_hours() + self.config.fetch_reserve_hours + self.config.cleanup_seconds / 3600
            > self.config.spark_hours
        ):
            return self.stop("insufficient bounded fetch/admission headroom")
        args = ["fetch", "--run", attempt.run, "--dest", str(self.where(job, attempt))]
        if job.kind == "train" and reading["exit"] == 0:
            args.append("--adapter")
        if job.kind in {"mmlu", "ifeval"}:
            args.append("--lm-eval")
        fetched = self.child(*args)
        attempt.overhead_hours += (time.monotonic() - started) / 3600
        if fetched.returncode == TRANSPORT_EXIT:
            self.save()
            return 0
        if fetched.returncode:
            return self.stop("attempt fetch failed")
        fetch_clocks.pop(attempt.run, None)
        folder = self.where(job, attempt)
        attempt.ended = str(sr.parse_snapshot((folder / "end.txt").read_text())["time"])
        attempt.exit_code = reading["exit"]
        if reading["exit"] != 0:
            attempt.admitted = False
            self.save()
            return self.stop("job exited nonzero; no automatic model/seed retry")
        admission_started = time.monotonic()
        try:
            admitted = self.admit(job, attempt)
            ref = self.state["reference_platform"]
            if any(admitted["platform"][key] != ref[key] for key in sr.MACHINE_FIELDS):
                raise ValueError("cross-job platform mismatch")
            if job.kind == "train":
                other = "blocked" if job.arm == "open" else "open"
                partner = self.state["admitted"].get(f"train:{other}:{job.seed}")
                if partner:
                    for key in (
                        "initial_trainable_sha256",
                        "packed_sha256",
                        "learning_rates",
                        "step_loss_tokens",
                        "accounting",
                        "runtime",
                        "platform",
                    ):
                        if admitted[key] != partner[key]:
                            raise ValueError(f"paired training mismatch: {key}")
        except (ValueError, KeyError, OSError, RuntimeError, SparkUnreachableError):
            attempt.overhead_hours += (time.monotonic() - admission_started) / 3600
            attempt.admitted = False
            self.save()
            return self.stop("attempt or paired identity admission failed")
        try:
            self.resource_gate(attempt=attempt, charge_started=admission_started)
        except (ValueError, KeyError, OSError, RuntimeError, SparkUnreachableError):
            attempt.admitted = False
            return self.stop("post-completion cumulative resource admission failed")
        self.state["admitted"][job.key] = admitted
        attempt.admitted = True
        self.save()
        print(f"admitted {attempt.run}", flush=True)
        return 0

    def used_hours(self) -> float:
        """Return actual/provisional Spark charges; future active jobs have resident caps."""
        return co.used_hours(self.ledger, now())

    def producer_commit(self, job: co.Job) -> str:
        """Return the contracted producer; legacy families have exactly one source."""
        return self.state["commit"]

    def recovery_name(self, job: co.Job) -> str | None:
        """Return opt-in future operational policy; legacy commands remain unchanged."""
        return None

    def s3_memory_gib(self, job: co.Job) -> float:
        """Return the existing fresh-job RAM floor; recovery adds a staging reservation."""
        return sr.s3_memory_gib(self.spark, job.kind)

    def next_remote_bytes(self, job: co.Job) -> int:
        """Reserve existing job artifacts; future recovery adds its complete atomic ring."""
        return self.config.next_remote_bytes[job.kind]

    def additional_hours(self) -> dict[str, float]:
        """Return additional conservative future-only engineering overhead per job."""
        return {}

    def reserve_full_local_allocation(self) -> bool:
        """Keep the historical whole-future-cache launch guard unless explicitly opted out."""
        return True

    def next_local_bytes(self, job: co.Job) -> int:
        """Conservative current transfer/write bound; recovery states remain remote."""
        return self.config.next_remote_bytes[job.kind]

    def check_full_cache_headroom(self) -> None:
        """Freshly require the complete remaining allocation before local use (ADR-0043)."""
        local = self.local_bytes()
        if type(local) is not int or not 0 <= local <= self.config.local_new_bytes:
            raise ValueError("invalid current local artifact inventory")
        required = self.config.local_reserve_bytes + self.config.local_new_bytes - local
        if shutil.disk_usage(REPO_ROOT).free < required:
            raise ValueError("full-cache allocation unconfirmed before local extraction")

    def admit(self, job: co.Job, attempt: co.Attempt) -> dict[str, Any]:
        """Admit a final training endpoint or unchanged complete capability producer."""
        from evalaware.evals import capability as cap

        config = self.config
        commit = self.producer_commit(job)
        folder = self.where(job, attempt)
        manifest = json.loads((folder / "manifest.json").read_text())
        wall = int(self.state["resources"][attempt.run]["job_wall_seconds"])
        expected_outer = supervise(
            config,
            manifest["command"],
            kind=job.kind,
            run=attempt.run,
            commit=commit,
            wall_seconds=wall,
            recovery_name=self.recovery_name(job),
        )
        if job.kind == "train":
            return admit_training(
                folder,
                config,
                condition=job.arm,
                seed=job.seed,
                run=attempt.run,
                commit=commit,
                expected_supervisor=expected_outer,
                recovery_name=self.recovery_name(job),
            )
        cconf = load_capability_config(config.capability_config)
        adapter = None
        train_run = None
        if job.arm != co.BASE:
            identity = self.state["admitted"][f"train:{job.arm}:{job.seed}"]
            adapter = identity["adapter_sha256"]
            train_run = identity["run"]
        image = self.spark.images["trainer" if job.kind == "nll" else "eval"]["image_id"]
        inner = sr.capability_command(
            self.spark,
            name=attempt.run,
            image_id=image,
            commit=commit,
            config_id=self.graph.arms_config,
            what=job.kind,
            train_run=train_run,
            items=(f"/cap/{cconf.id}/{config.heldout_filename}", cconf.heldout_nll["file_sha256"])
            if job.kind == "nll"
            else None,
        )
        if manifest["command"] != inner:
            raise ValueError("capability command differs")
        check_supervisor(folder, expected_outer, f"{sr.sft_root(self.spark)}/runs/{attempt.run}")
        identity = cap.admit_run(
            folder,
            measure=job.kind,
            run=attempt.run,
            adapter_sha256=adapter,
            conf=cconf,
            eval_image_id=image,
            commit=commit,
            uv_lock_sha256=co.lock_sha256(commit),
        )
        if job.kind == "nll":
            record = json.loads((folder / "result/nll.json").read_text())
            tokens, ids = cap.heldout_expectations(cconf)
            cap.check_items(record["sum"], record["tokens"])
            if record["items"] != list(ids) or record["tokens"] != list(tokens):
                raise ValueError("NLL item identity/count mismatch")
        else:
            data = DATA_DIR / "processed/capability/datasets"
            cap.verify_datasets(cconf, data)
            samples = cap.read_samples(folder / "result/lm_eval", "evalaware_")
            counts = cap.instruction_counts(data, cconf) if job.kind == "ifeval" else None
            cap.check_samples(samples, job.kind, cap.expected_items(job.kind, data, cconf), counts)
        return {
            "run": attempt.run,
            "identity": identity,
            **check_host(folder, config=config, image_id=image),
        }

    def launch(self, job: co.Job) -> int:
        """Current resource/flush admission then durable submission intent and CLI launch."""
        reading = self.acc.probe()
        failures = free_machine_failures(
            reading,
            self.s3_memory_gib(job),
            max_other_gpu_processes=int(self.spark.thresholds.get("max_other_gpu_processes", 0)),
        )
        if memory_only(failures) and co.flush_due(self.ledger, self.ledger.last_flush):
            self.ledger.flush_pending = self.ledger.last_flush = now()
            self.save()
            result = self.child("flush", "--for", job.kind, "--receipts", str(self.receipts))
            if result.returncode not in (0, FLUSH_NOTHING_DONE):
                return self.stop("guarded flush unverified; all subsequent launches blocked")
            self.ledger.flush_pending = None
            self.save()
            reading = self.acc.probe()
            failures = free_machine_failures(
                reading,
                self.s3_memory_gib(job),
                max_other_gpu_processes=int(
                    self.spark.thresholds.get("max_other_gpu_processes", 0)
                ),
            )
        reason = co.s3_wait(self.ledger, not failures, now(), limit_hours=self.config.s3_wait_hours)
        if reason:
            return self.stop("resource admission not restored within the finite wait")
        if failures:
            self.reachable()
            self.save()
            return 0
        images = {key: self.spark.images[key]["image_id"] for key in ("trainer", "eval")}
        machine = sr.machine_reading(
            self.acc.run(sr.machine_script(images), timeout_s=120).check().stdout, images
        )
        ref = self.state["reference_platform"]
        if machine["images"] != images or any(machine[k] != ref[k] for k in sr.MACHINE_FIELDS):
            return self.stop("current machine/image pins changed")
        allowed = capacity(
            self.config,
            self.ledger,
            now=now(),
            kind=job.kind,
            local_free_bytes=shutil.disk_usage(REPO_ROOT).free,
            local_new_bytes=self.local_bytes(),
            remote_new_bytes=self.remote_bytes(),
            next_remote_bytes=self.next_remote_bytes(job),
            additional_hours_by_kind=self.additional_hours(),
            reserve_full_local_allocation=self.reserve_full_local_allocation(),
            next_local_bytes=self.next_local_bytes(job),
            local_compute_hours=self.state["local_compute_hours"],
        )
        self.reachable()
        train_run = co.admitted_run(self.ledger, "train", job.arm, job.seed)
        name = co.run_name_for(job, train_run, self.plan)
        if job.kind == "train":
            args = [
                "prompt-path-training",
                "--study",
                self.config.config_name,
                "--condition",
                job.arm,
                "--seed",
                str(job.seed),
                "--retry",
                str(len(job.attempts)),
                "--released",
            ]
        else:
            args = [
                "capability",
                "--study",
                self.config.config_name,
                "--config",
                self.graph.arms_config,
                "--what",
                job.kind,
                "--tag",
                co.nll_tag(job, self.plan),
            ]
            if train_run:
                args += ["--run", train_run]
        args += [
            "--code",
            self.state["commit"],
            "--wall-seconds",
            str(allowed["job_wall_seconds"]),
            "--receipts",
            str(self.receipts),
        ]
        attempt = co.Attempt(name, now(), note="submission intent; outcome not yet known")
        job.attempts.append(attempt)
        self.state["resources"][name] = allowed
        self.save()
        result = self.child(*args)
        if result.returncode == TRANSPORT_EXIT:
            return 0  # preserve the intent; never submit this slot again
        if result.returncode or "started" not in result.stdout or name not in result.stdout:
            return self.stop("submission refused or outcome unverified; inspect persisted intent")
        attempt.note = ""
        self.save()
        print(f"launched {name}", flush=True)
        return 0

    def step(self) -> int:
        """Advance at most one finite action; stopped/unknown families never auto-resume."""
        self._step_started = time.monotonic()
        try:
            self.verify_source()
            if self.ledger.pending_stop:
                return self.terminate(self.ledger.pending_stop)
            if self.ledger.stopped or self.ledger.flush_pending:
                return 3
            if self.state.get("phase") == "awaiting-independent-result-review":
                return 4
            active = [(j, a) for j in self.ledger.jobs for a in j.attempts if a.ended is None]
            if (
                self.state["local_compute_hours"] + self.config.local_operation_reserve_hours
                > self.config.local_compute_hours
            ):
                if active and self.state.get("durable_upgrade"):
                    self.state["phase"] = "paused-local-budget"
                    self.save()
                    return 4
                if active:
                    self.ledger.stopped = "local checks no longer fit the remaining envelope"
                    return self.terminate(active[0][1].run)
                return self.stop("local checks no longer fit the remaining envelope")
            if self.used_hours() > self.config.spark_hours:
                if active:
                    self.ledger.stopped = "cumulative Spark ceiling exhausted"
                    return self.terminate(active[0][1].run)
                return self.stop("cumulative Spark ceiling exhausted")
            if len(active) > 1:
                return self.stop("multiple submission intents")
            if active:
                job, attempt = active[0]
                physical = self.physical_run(attempt)
                rel = f"{sr.sft_root(self.spark)}/runs/{physical}"
                poll, raw = sr.poll_once(self.acc, rel, f"evalaware-train-{physical}")
                observations = self.root / "observations" / attempt.run
                observations.mkdir(parents=True, exist_ok=True)
                stamp = dt.datetime.now(dt.UTC).strftime("%Y%m%dT%H%M%S%fZ")
                (observations / f"{stamp}.txt").open("x").write(raw)
                self.reachable()
                if poll["exit"] is not None and poll.get("up"):
                    self.ledger.stopped = "ended wrapper left its owned container running"
                    return self.terminate(attempt.run)
                action, reason = co.poll_decision(
                    poll,
                    launched_epoch=self.poll_launched_epoch(attempt),
                    stale_s=self.config.monitor_interval_seconds
                    + self.config.monitor_slack_seconds,
                    floor_gib=self.config.min_available_gib_observed,
                )
                if action == "fetch":
                    return self.finish(job, attempt, poll)
                if action == "wait":
                    return 0
                self.ledger.stopped = f"{action}: {reason}"
                return self.terminate(attempt.run)
            pending = [j for j in self.ledger.jobs if not j.done]
            if not pending:
                self.resource_gate()
                self.state["phase"] = "training-and-capability-admitted"
                self.save()
                return 4
            if pending[0].failures:
                return self.stop("failed job; no automatic retry or reset")
            return self.launch(pending[0])
        except SparkUnreachableError:
            if self.state.get("durable_upgrade"):
                self.state["phase"] = "paused-disconnected"
                self.state.setdefault("unreachable_since", now())
                self.save()
                return 4  # finite pause; Spark watchdog owns active healthy job safety
            since = self.state.setdefault("unreachable_since", now())
            if co.epoch(now()) - co.epoch(since) > self.config.unreachable_seconds:
                active = [a for j in self.ledger.jobs for a in j.attempts if a.ended is None]
                if active:
                    self.ledger.pending_stop = active[0].run
                return self.stop("Spark unreachable beyond the finite resource window")
            self.save()
            return 0  # existing intents/flush_pending remain durable
        except (ValueError, KeyError, OSError, RuntimeError):
            return self.stop("source/resource/admission state unverified")

    def local_phase(self) -> int:
        """Run the gated local phase in one bounded process group, then stop for result review."""
        self.verify_source()
        if self.state.get("allow_analysis") is not True:
            return self.stop("local numerical phase lacks its independent pre-use gate")
        if self.state.get("phase") != "training-and-capability-admitted":
            return self.stop("local phase requires complete admitted Spark family")
        if self.state.get("local_phase_started"):
            return self.stop("local phase intent already exists; no duplicate or silent rerun")
        try:
            self.resource_gate()
        except (ValueError, KeyError, OSError, RuntimeError, SparkUnreachableError):
            return self.stop("pre-analysis cumulative resource admission failed")
        try:
            self.check_full_cache_headroom()
        except (ValueError, OSError):
            return self.stop("full-cache allocation unconfirmed before local extraction")
        remaining = self.config.local_compute_hours - self.state["local_compute_hours"]
        if remaining <= self.config.analysis_reserve_hours:
            return self.stop("insufficient remaining local compute envelope")
        self.state["local_phase_started"] = now()
        self.save()
        started = time.monotonic()
        deadline = started + remaining * 3600
        log = self.root / "local-phase.log"
        with log.open("x") as handle:
            process = subprocess.Popen(
                [
                    "uv",
                    "run",
                    sys.executable,
                    "scripts/run_prompt_path_analysis.py",
                    "--config",
                    self.config.config_name,
                ],
                cwd=REPO_ROOT,
                stdout=handle,
                stderr=subprocess.STDOUT,
                start_new_session=True,
                env={**os.environ, "HF_HUB_OFFLINE": "1", "HF_DATASETS_OFFLINE": "1"},
            )
            try:
                code = process.wait(
                    timeout=max(0, deadline - self.config.cleanup_seconds - time.monotonic())
                )
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    process.wait(timeout=max(0, deadline - time.monotonic()))
                except subprocess.TimeoutExpired:
                    pass
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                code = 124
        self.state["local_compute_hours"] += (time.monotonic() - started) / 3600
        outcome = {
            "exit_code": code,
            "local_compute_hours": self.state["local_compute_hours"],
            "local_new_bytes": self.local_bytes(),
            "local_free_bytes": shutil.disk_usage(REPO_ROOT).free,
        }
        outcome["admitted"] = (
            code == 0
            and outcome["local_compute_hours"] <= self.config.local_compute_hours
            and outcome["local_new_bytes"] <= self.config.local_new_bytes
            and outcome["local_free_bytes"] >= self.config.local_reserve_bytes
        )
        target = experiment_dir(self.config.experiment) / "results/local-phase-outcome.json"
        with target.open("x") as handle:
            json.dump(outcome, handle, indent=1)
            handle.write("\n")
        if not outcome["admitted"]:
            return self.stop("local numerical/resource phase not admitted; no scientific branch")
        self.state["phase"] = "awaiting-independent-result-review"
        self.save()
        return 4


def runner_for(config: PromptPathStudyConfig) -> Runner:
    """Dispatch only explicitly upgraded future families; preserve legacy source admission."""
    path = ARTIFACTS_DIR / config.artifact_root / "coordinator-ledger.json"
    if json.loads(path.read_text()).get("durable_upgrade"):
        from evalaware.sft.durable_runner import DurableRunner

        return DurableRunner(config)
    return Runner(config)
