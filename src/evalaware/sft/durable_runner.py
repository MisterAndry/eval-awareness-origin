"""Explicitly upgraded EXP-038 orchestration; one immutable logical intent, <=2segments.

Legacy endpoints keep their producer contract. New source takes effect only at the reviewed
between-job boundary. Scientific analysis and capability definitions are unchanged.
"""

from __future__ import annotations

import datetime as dt
import json
import math
import subprocess
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

from evalaware.compute.spark import (
    FLUSH_NOTHING_DONE,
    free_machine_failures,
    memory_only,
)
from evalaware.sft import coordinator as co
from evalaware.sft import spark_run as sr
from evalaware.sft.durable_training import (
    DurableJob,
    admit_resources,
    remaining_storage,
    verify_history,
)
from evalaware.sft.prompt_path_7b import check_host
from evalaware.sft.prompt_path_runner import Runner, config_sha, file_sha, now
from evalaware.sft.prompt_path_training import admit_training, command, supervise
from evalaware.sft.recovery import atomic_json, digest, load_recovery_config, physical_event_bound
from evalaware.utils.config import (
    load_prompt_path_7b_smoke_config,
    load_sft_recipe,
)
from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT

OWNER_HOLD = "owner-authorized future-job integration hold; active Spark trainer unchanged"
INSPECTION_HOLD = "durable checkpoint infrastructure inspection required"


def upgrade(
    runner: Runner,
    *,
    gate_file: Path,
    native_summary: Path,
    recovery_name: str,
    local_hours: float,
    additional_spark_hours: float,
) -> None:
    """Clear ONLY the exact owner future-job hold after legacy completion and exact PASS.

    Leaves all old attempts/charges/retry markers/admissions intact. Adds actual native and
    engineering charges, the complete new runtime contract and per-job producer mapping.
    Caller holds the existing coordinator lock; no remote mutation or staging occurs here.
    """
    gate = json.loads(gate_file.read_text())
    native = json.loads(native_summary.read_text())
    operational = load_recovery_config(recovery_name)
    old_commit = runner.state["commit"]
    future_commit = sr.resolve_commit(gate["source_commit"])
    if (
        runner.ledger.stopped != OWNER_HOLD
        or runner.ledger.pending_stop
        or runner.ledger.flush_pending
        or runner.state.get("durable_upgrade")
        or any(a.ended is None for j in runner.ledger.jobs for a in j.attempts)
        or gate.get("verdict") != "pass"
        or gate.get("allow_future_source") is not True
        or gate.get("legacy_producer_commit") != old_commit
        or gate.get("legacy_admission_sha256") != digest(runner.state["admitted"])
        or gate.get("study_config_sha256") != config_sha(runner.config)
        or gate.get("recovery_config_sha256") != digest(asdict(operational))
        or gate.get("native_smoke_pass") is not True
        or gate.get("native_smoke_sha256") != file_sha(native_summary)
        or native.get("pass") is not True
        or native.get("source_commit") != future_commit
        or any(not math.isfinite(x) or x < 0 for x in (local_hours, additional_spark_hours))
        or additional_spark_hours < native["wall_seconds"] / 3600
    ):
        raise ValueError("exact held between-job legacy/native/source/charge boundary required")
    # Old producer 4a is the only legacy scientific training under this boundary rule.
    if old_commit != "4a2d6ba38430bdb318c99e8dad747489dc4a6323":
        raise ValueError("unreviewed legacy producer")
    completed = [j for j in runner.ledger.jobs if j.done]
    if [j.key for j in completed] != ["train:open:0"]:
        raise ValueError("boundary covers exactly completed legacy open seed0")
    if runner.state["config_sha256"] != config_sha(runner.config) or gate.get(
        "previous_source_contract_sha256"
    ) != digest(runner.state["source_contract"]):
        raise ValueError("previous reviewed source contract/config differs")
    names = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", future_commit, "--", *sr.ARCHIVE_PATHS],
        cwd=REPO_ROOT,
        text=True,
    ).splitlines()
    contract = {}
    for name in names:
        expected = digest_bytes(
            subprocess.check_output(["git", "show", f"{future_commit}:{name}"], cwd=REPO_ROOT)
        )
        if file_sha(REPO_ROOT / name) != expected:
            raise ValueError("new local runtime differs from exact reviewed producer")
        contract[name] = expected
    if set(native["conditions"]) != {"open", "blocked"}:
        raise ValueError("both native conditions required")
    from evalaware.sft.recovery_smoke import load_native_smoke

    native_config = load_native_smoke()
    if additional_spark_hours * 3600 < native_config.prior_budget_seconds + native["wall_seconds"]:
        raise ValueError("prior startup charge and new native wall cannot be omitted")
    native_loss_tokens = sum(label != -100 for label in native_config.labels)
    if native.get("native_config_sha256") != digest(asdict(native_config)):
        raise ValueError("native smoke procedure differs from fixed source")
    admission = gate.get("native_admission", {})
    if (
        admission.get("pass") is not True
        or admission.get("source_commit") != future_commit
        or admission.get("native_summary_sha256") != file_sha(native_summary)
        or admission.get("native_config_sha256") != digest(asdict(native_config))
        or admission.get("host_healthy") is not True
        or admission.get("managed_payloads_retired") is not True
        or set(admission.get("physical_rollback_proof", {})) != {"open", "blocked"}
        or any(
            proof.get("logical_loss_tokens") != native_config.steps * 2 * native_loss_tokens
            or proof.get("physical_completed_loss_tokens")
            != (
                native_config.steps * 2
                + native_config.fail_microbatch
                - 1
                - 2 * native_config.committed_step
            )
            * native_loss_tokens
            or proof.get("completed_physical_updates") != native_config.steps + 1
            or proof.get("incomplete_microbatches") != 1
            for proof in admission.get("physical_rollback_proof", {}).values()
        )
        or gate.get("native_admission_sha256") != digest(admission)
    ):
        raise ValueError("complete automatic native source/host/retention admission required")
    root = sr.sft_root(runner.spark)
    required_extra = {
        f"{root}/code/{old_commit}",
        f"{root}/code/{old_commit}.tar.gz",
        f"{root}/runs/{native_config.run_name}",
    }
    if native_config.prior_run:
        required_extra.update(
            {
                f"{root}/runs/{native_config.prior_run}",
                f"{root}/code/{native_config.prior_code}",
                f"{root}/code/{native_config.prior_code}.tar.gz",
            }
        )
    if set(gate.get("remote_extra_paths", [])) != required_extra:
        raise ValueError("complete exact legacy/native remote inventory required")
    parity = list(native["conditions"].values())
    max_io = max(p["max_checkpoint_io_seconds"] for p in parity)
    max_restore = max(p["restore_io_seconds"] for p in parity)
    max_canonical = max(p["max_canonical_io_seconds"] for p in parity)
    if any(
        not p["full_state_exact"]
        or not p["continuous_full_state_exact"]
        or p["state_bytes"] > operational.state_bytes
        or p["parameters"] != operational.trainable_parameters
        or p["trainable_dtype"] != "float32"
        or p["nominal_steps"] != native_config.steps
        or not p["wrong_seed_rejected"]
        for p in parity
    ):
        raise ValueError("native full state exceeded parity/reservation")
    from evalaware.sft.train import checkpoint_steps
    from evalaware.utils.config import (
        load_sft_accounting_config,
        load_sft_arms_config,
        load_sft_run_logging_config,
    )

    graph = runner.graph
    arms = load_sft_arms_config(graph.arms_config)
    layout = load_sft_accounting_config(arms.accounting)
    recipe = load_sft_recipe(graph.recipe)
    recording = load_sft_run_logging_config(runner.config.logging)
    event_bounds = []
    for spec in runner.config.expected_accounting.values():
        count = spec["optimizer_steps"]
        if count % recipe.training.num_train_epochs:
            raise ValueError("equal packed schedule epochs required for pre-model IO bound")
        epochs = [
            e
            for e in range(recipe.training.num_train_epochs)
            for _ in range(count // recipe.training.num_train_epochs)
        ]
        checkpoints = checkpoint_steps(epochs, recording.checkpoints_per_epoch) + [count]
        event_bounds.append(
            physical_event_bound(count, layout.gradient_accumulation_steps, checkpoints)
        )
    if max(event_bounds) > operational.physical_events_per_job:
        raise ValueError("physical fsync event reservation undercounts actual schedule/replay")
    # Nine production commits (step0 + seven quarters + final), plus one restore; factor2.
    max_event = max(p["max_physical_event_io_seconds"] for p in parity)
    io_hours = (
        2
        * (
            9 * (max_io + max_canonical)
            + max_restore
            + operational.physical_events_per_job * max_event
        )
        / 3600
    )
    if not math.isfinite(io_hours) or io_hours <= 0:
        raise ValueError("positive measured native recovery IO required")
    runner.ledger.env_hours += additional_spark_hours
    runner.state["local_compute_hours"] += local_hours
    runner.state["producer_by_job"] = {j.key: old_commit for j in completed}
    runner.state["durable_upgrade"] = {
        "previous_commit": old_commit,
        "source_commit": future_commit,
        "previous_source_contract": runner.state["source_contract"],
        "gate_sha256": file_sha(gate_file),
        "gate": gate,
        "native_summary_sha256": file_sha(native_summary),
        "native_summary": native,
        "recovery_name": recovery_name,
        "io_hours_per_training": io_hours,
        "additional_spark_hours": additional_spark_hours,
        "additional_local_hours": local_hours,
        "remote_extra_paths": gate["remote_extra_paths"],
        "time": now(),
        "previous_stop": runner.ledger.stopped,
    }
    runner.state["commit"] = future_commit
    runner.state["source_contract"] = contract
    runner.ledger.stopped = None
    runner.state["phase"] = "ready"
    runner.save()


def digest_bytes(raw: bytes) -> str:
    """Hash committed bytes without changing JSON identity semantics."""
    import hashlib

    return hashlib.sha256(raw).hexdigest()


class DurableRunner(Runner):
    """Future healthy chain and explicitly inspected finite checkpoint continuation."""

    def __init__(self, config):
        super().__init__(config)
        self.upgrade = self.state["durable_upgrade"]
        self.operational_name = self.upgrade["recovery_name"]
        self.operational = load_recovery_config(self.operational_name)

    def used_hours(self) -> float:
        """Bound provisional unknown elapsed by already allocated resident deadline.

        Long Mac downtime after remote completion is not imaginary Spark computation. Final
        fetched host endpoints replace this provisional upper bound; gaps before a continuation
        are still explicitly charged and subtracted from the same logical job allowance.
        """
        current = co.epoch(now())
        total = self.ledger.env_hours
        for job in self.ledger.jobs:
            for attempt in job.attempts:
                elapsed = max(
                    0,
                    (co.epoch(attempt.ended) if attempt.ended else current)
                    - co.epoch(attempt.launched),
                )
                if attempt.ended is None and self.recovery_name(job):
                    ceiling = (
                        self.config.job_wall_hours[job.kind] * 3600
                        + self.config.cleanup_seconds
                        + self.config.operation_timeout_seconds
                    )
                    elapsed = min(elapsed, ceiling)
                total += elapsed / 3600 + attempt.overhead_hours
        return total

    def producer_commit(self, job: co.Job) -> str:
        return self.state["producer_by_job"].get(job.key, self.state["commit"])

    def recovery_name(self, job: co.Job) -> str | None:
        return self.operational_name if self.producer_commit(job) == self.state["commit"] else None

    def s3_memory_gib(self, job: co.Job) -> float:
        return super().s3_memory_gib(job) + (
            self.operational.state_bytes / 2**30 if job.kind == "train" else 0
        )

    def additional_hours(self) -> dict[str, float]:
        return {"train": self.upgrade["io_hours_per_training"]}

    def reserve_full_local_allocation(self) -> bool:
        """Apply ADR-0043 only through the explicitly reviewed operational config."""
        return not self.operational.defer_future_cache_headroom

    def next_remote_bytes(self, job: co.Job) -> int:
        return super().next_remote_bytes(job) + (
            self.operational.peak_ring_bytes if job.kind == "train" else 0
        )

    def local_bytes(self) -> int:
        native = ARTIFACTS_DIR / "EXP-039"
        return super().local_bytes() + sum(
            p.stat().st_size for p in native.rglob("*") if p.is_file() and not p.is_symlink()
        )

    def remote_bytes(self) -> int:
        base = super().remote_bytes()
        root = sr.sft_root(self.spark)
        extra = self.upgrade["remote_extra_paths"]
        if (
            len(extra) != len(set(extra))
            or len(extra) > 8
            or any(not path.startswith(root + "/") for path in extra)
        ):
            raise ValueError("bounded exact native/legacy remote inventory required")
        lines = [f"du -sb {sr._remote_path(path)} | cut -f1" for path in extra]
        # Recovery physical segments are separate from the original logical Attempt names.
        for physical in self.state.get("active_physical_runs", {}).values():
            if physical not in {a.run for j in self.ledger.jobs for a in j.attempts}:
                lines.append(f"du -sb {sr._remote_path(root + '/runs/' + physical)} | cut -f1")
        output = (
            self.acc.run("set -e\nset -o pipefail\n" + "\n".join(lines), timeout_s=60)
            .check()
            .stdout.split()
        )
        if len(output) != len(lines) or any(not value.isdigit() for value in output):
            raise ValueError("native/legacy/segment inventory incomplete")
        return base + sum(map(int, output))

    def job_journal(self, job: co.Job) -> Path:
        return self.root / "durable-jobs" / (job.key.replace(":", "-") + ".json")

    def poll_launched_epoch(self, attempt: co.Attempt) -> float:
        owners = [j for j in self.ledger.jobs if any(a.run == attempt.run for a in j.attempts)]
        if len(owners) == 1 and owners[0].kind == "train" and self.recovery_name(owners[0]):
            journal = DurableJob(self.job_journal(owners[0]), self.operational)
            return journal.state["segments"][-1]["intent_epoch"]
        return super().poll_launched_epoch(attempt)

    def physical_run(self, attempt: co.Attempt) -> str:
        return self.state.get("active_physical_runs", {}).get(attempt.run, attempt.run)

    def where(self, job: co.Job, attempt: co.Attempt) -> Path:
        if job.kind == "train" and self.recovery_name(job):
            return self.root / "attempts/runs" / self.physical_run(attempt)
        return super().where(job, attempt)

    def _resources(self, job: co.Job, journal: DurableJob, *, work_seconds: float) -> Path:
        import shutil

        from evalaware.sft.prompt_path_study import family_compute

        family = family_compute(
            self.config,
            self.ledger,
            charged_spark_hours=self.used_hours(),
            additional_hours_by_kind=self.additional_hours(),
            current_job_key=job.key,
            current_remaining_hours=work_seconds / 3600 + self.upgrade["io_hours_per_training"],
        )

        root = sr.sft_root(self.spark)
        raw = (
            self.acc.run(f"df -B1 --output=avail {sr._remote_path(root)} | tail -n1", timeout_s=60)
            .check()
            .stdout.strip()
        )
        if not raw.isdigit():
            raise ValueError("remote free bytes unreadable")
        failures = free_machine_failures(
            self.acc.probe(),
            self.s3_memory_gib(job),
            max_other_gpu_processes=int(self.spark.thresholds.get("max_other_gpu_processes", 0)),
        )
        if failures:
            raise ValueError("fresh recovery RAM/S3 reservation failed")
        measured_remote = self.remote_bytes()
        remaining_storage(
            self.operational,
            measured_remote_bytes=measured_remote,
            pending_trainings=sum(j.kind == "train" and not j.done for j in self.ledger.jobs),
            pending_capabilities=sum(j.kind != "train" and not j.done for j in self.ledger.jobs),
        )
        receipt = admit_resources(
            self.operational,
            spent_spark_hours=self.used_hours(),
            spent_local_hours=self.state["local_compute_hours"],
            remaining_job_seconds=journal.remaining_seconds(),
            conservative_work_seconds=work_seconds,
            recovery_io_seconds=self.upgrade["io_hours_per_training"] * 3600,
            local_new_bytes=self.local_bytes(),
            local_free_bytes=shutil.disk_usage(REPO_ROOT).free,
            remote_new_bytes=measured_remote,
            remote_free_bytes=int(raw),
            next_artifact_bytes=self.operational.nonrecovery_job_bytes,
        )
        receipt["family_compute"] = family
        identifier = journal.state["identity"]["condition"]
        generation = len(journal.state["segments"])
        path = self.root / "durable-jobs" / f"{identifier}-{job.seed}-resources-{generation}.json"
        atomic_json(path, receipt)
        return path

    def _submit_training(
        self,
        job: co.Job,
        attempt: co.Attempt,
        *,
        header_file: Path | None = None,
        inspection_file: Path | None = None,
    ):
        path = self.job_journal(job)
        if not path.exists():
            pins = load_prompt_path_7b_smoke_config(self.config.smoke_config)
            recipe = load_sft_recipe(self.graph.recipe)
            DurableJob.create(
                path,
                self.operational,
                identity={
                    "source_commit": self.state["commit"],
                    "seed": job.seed,
                    "condition": job.arm,
                    "base_sha256": digest(pins.base_shard_sha256),
                    "recipe_sha256": digest(asdict(recipe)),
                    "input_sha256": self.graph.conversations_sha256,
                    "schedule_sha256": self.config.expected_accounting[job.seed][
                        "step_ledger_sha256"
                    ],
                    "platform_sha256": digest(self.state["reference_platform"]),
                },
                gate=self.upgrade["gate"],
                previous_charged_spark_hours=self.used_hours(),
            )
        journal = DurableJob(path, self.operational)
        remaining_updates = 1.0
        if header_file is not None:
            step = json.loads(header_file.read_text())["step"]
            remaining_updates -= step / self.config.expected_accounting[job.seed]["optimizer_steps"]
        resources = self._resources(
            job,
            journal,
            work_seconds=co.estimate_hours(self.ledger, "train", self.config.default_hours)
            * 3600
            * remaining_updates,
        )
        physical = (
            journal.state["segments"][0]["run"] + "-recovery1"
            if journal.state["segments"]
            else attempt.run
        )
        self.state.setdefault("active_physical_runs", {})[attempt.run] = physical
        self.state["producer_by_job"][job.key] = self.state["commit"]
        self.state["resources"][physical] = {
            **self.state["resources"][attempt.run],
            "job_wall_seconds": int(journal.remaining_seconds()),
        }
        self.save()
        args = [
            "prompt-path-training",
            "--study",
            self.config.config_name,
            "--condition",
            job.arm,
            "--seed",
            str(job.seed),
            "--code",
            self.state["commit"],
            "--wall-seconds",
            str(int(journal.remaining_seconds())),
            "--released",
            "--recovery-config",
            self.operational_name,
            "--durable-job",
            str(path),
            "--submission-lock",
            str(path.with_suffix(".launch.lock")),
            "--recovery-resources",
            str(resources),
            "--receipts",
            str(self.receipts),
        ]
        if header_file is not None:
            args += [
                "--resume-header",
                str(header_file),
                "--failure-inspection",
                str(inspection_file),
            ]
        return super().child(*args)

    def child(self, *args: str):
        if self.state.get("retirement_pending") and args[0] in {
            "prompt-path-training",
            "capability",
        }:
            raise ValueError("unverified managed retirement prevents new submissions")
        if args[0] == "flush" and args[args.index("--for") + 1] == "train":
            return super().child(*args, "--extra-memory-bytes", str(self.operational.state_bytes))
        if args[0] == "prompt-path-training":
            active = [(j, a) for j in self.ledger.jobs for a in j.attempts if a.ended is None]
            if len(active) != 1 or active[0][0].kind != "train":
                raise ValueError("one exact training intent required")
            return self._submit_training(*active[0])
        if args[0] == "capability":
            active = [j for j in self.ledger.jobs if any(a.ended is None for a in j.attempts)]
            if len(active) != 1:
                raise ValueError("single capability intent required")
            self.state["producer_by_job"][active[0].key] = self.state["commit"]
            self.save()
            return super().child(*args, "--watchdog-config", self.operational_name)
        if args[0] == "fetch":
            logical = args[args.index("--run") + 1]
            active = [(j, a) for j in self.ledger.jobs for a in j.attempts if a.run == logical]
            if len(active) == 1 and self.recovery_name(active[0][0]):
                job, attempt = active[0]
                if job.kind == "train" and self.physical_run(attempt) != logical:
                    return self._fetch_resumed(job, attempt, args)
                return super().child(*args, "--watchdog")
        return super().child(*args)

    def _fetch_resumed(self, job, attempt, args):
        physical = self.physical_run(attempt)
        folder = self.where(job, attempt)
        metadata = super().child(
            "fetch",
            "--run",
            physical,
            "--dest",
            str(folder),
            "--watchdog",
            "--files",
            "manifest.json",
            "launch.sh",
            "launch.out",
            "start.txt",
            "end.txt",
            "monitor.tsv",
            "train.log",
            "exit_code",
        )
        if metadata.returncode:
            return metadata
        shared = self.root / "shared-results" / attempt.run
        results = super().child(
            "fetch",
            "--run",
            attempt.run,
            "--dest",
            str(shared),
            *(["--adapter"] if "--adapter" in args else []),
            "--files",
            *[
                "result/" + name
                for name in (
                    "run.json",
                    "steps.json",
                    "timing.json",
                    "accounting.json",
                    "steps.jsonl",
                    "eval.jsonl",
                    "constituents.npz",
                    "row_examples.json",
                )
            ],
        )
        if results.returncode:
            return results
        link = folder / "result"
        if not link.exists():
            link.symlink_to(shared / "result", target_is_directory=True)
        elif not link.is_symlink() or link.resolve() != (shared / "result").resolve():
            raise ValueError("resumed result view aliases unverified data")
        return results

    def _admit_segments(self, job, attempt) -> DurableJob:
        journal = DurableJob(self.job_journal(job), self.operational)
        for segment in journal.state["segments"]:
            folder = self.root / "attempts/runs" / segment["run"]
            history = [
                json.loads(line) for line in (folder / "watchdog.jsonl").read_text().splitlines()
            ]
            outcome = verify_history(
                history,
                config=self.operational,
                container="evalaware-train-" + segment["run"],
                role="trainer",
                seconds=int(segment["remaining_seconds_at_launch"]),
            )
            if not outcome["healthy"]:
                raise ValueError("any segment RAM/OOM failure prevents continuation/admission")
            host = check_host(folder, config=self.config, require_success=False)
            if host["platform"] != self.state["reference_platform"]:
                raise ValueError("cross-segment host/platform mismatch")
            resume = segment["resume_header"]
            inner = command(
                self.config,
                condition=job.arm,
                seed=job.seed,
                run=segment["run"],
                commit=self.producer_commit(job),
                recovery_name=self.operational_name,
                output_run=attempt.run,
                resume_step=resume["step"] if resume else None,
            )
            outer = supervise(
                self.config,
                inner,
                kind="train",
                run=segment["run"],
                commit=self.producer_commit(job),
                wall_seconds=int(segment["remaining_seconds_at_launch"]),
                recovery_name=self.operational_name,
            )
            from evalaware.sft.prompt_path_training import check_supervisor

            check_supervisor(folder, outer, f"{sr.sft_root(self.spark)}/runs/{segment['run']}")
            manifest = json.loads((folder / "manifest.json").read_text())
            from evalaware.utils.config import load_capability_config

            cap = load_capability_config(self.config.capability_config)
            if (
                manifest.get("command") != inner
                or manifest.get("git_commit") != self.producer_commit(job)
                or manifest.get("uv_lock_sha256") != co.lock_sha256(self.producer_commit(job))
                or manifest.get("image_id") != self.spark.images["trainer"]["image_id"]
                or manifest.get("s3_receipt", {}).get("passed") is not True
                or manifest.get("inputs", {}).get("code_archive") != self.producer_commit(job)
                or manifest.get("inputs", {}).get("conversations_sha256")
                != self.graph.conversations_sha256
                or manifest.get("inputs", {}).get("eval_items_sha256")
                != cap.heldout_nll["file_sha256"]
            ):
                raise ValueError("physical segment manifest/source/input identity differs")
            if digest(outer) != segment["command_sha256"]:
                raise ValueError("physical segment launched command differs from durable intent")
            if "elapsed_seconds" not in segment:
                journal.reconnect(
                    lambda outcome=outcome: {"up": 0, "exit": outcome["exit_code"]}, history
                )
            elif any(segment.get(k) != value for k, value in outcome.items()):
                raise ValueError("physical segment history changed after admission")
        if journal.remaining_seconds() < 0:
            raise ValueError("logical job exceeded cumulative segment/gap allowance")
        return journal

    def admit(self, job: co.Job, attempt: co.Attempt) -> dict[str, Any]:
        if not self.recovery_name(job):
            return super().admit(job, attempt)
        folder = self.where(job, attempt)
        if job.kind != "train":
            outcome = verify_history(
                [json.loads(line) for line in (folder / "watchdog.jsonl").read_text().splitlines()],
                config=self.operational,
                container="evalaware-train-" + attempt.run,
                role="eval",
                seconds=int(self.state["resources"][attempt.run]["job_wall_seconds"]),
            )
            if not outcome["healthy"] or outcome["exit_code"]:
                raise ValueError("capability watchdog did not pass")
            return super().admit(job, attempt)
        journal = self._admit_segments(job, attempt)
        final = journal.state["segments"][-1]
        if final["exit_code"] != 0:
            raise ValueError("logical job has no successful final physical segment")
        resume = final["resume_header"]
        inner = command(
            self.config,
            condition=job.arm,
            seed=job.seed,
            run=final["run"],
            commit=self.producer_commit(job),
            recovery_name=self.operational_name,
            output_run=attempt.run,
            resume_step=resume["step"] if resume else None,
        )
        outer = supervise(
            self.config,
            inner,
            kind="train",
            run=final["run"],
            commit=self.producer_commit(job),
            wall_seconds=int(final["remaining_seconds_at_launch"]),
            recovery_name=self.operational_name,
        )
        admitted = admit_training(
            folder,
            self.config,
            condition=job.arm,
            seed=job.seed,
            run=final["run"],
            commit=self.producer_commit(job),
            expected_supervisor=outer,
            recovery_name=self.operational_name,
            resume_step=resume["step"] if resume else None,
            output_run=attempt.run,
        )
        return {
            **admitted,
            "run": attempt.run,
            "physical_run": final["run"],
            "physical_histories": [s["history_sha256"] for s in journal.state["segments"]],
            "producer_commit": self.producer_commit(job),
        }

    def finish(self, job: co.Job, attempt: co.Attempt, reading: dict) -> int:
        if job.kind == "train" and self.recovery_name(job) and reading["exit"] != 0:
            if reading.get("up") != 0:
                return self.terminate(attempt.run)
            fetched = self.child(
                "fetch", "--run", attempt.run, "--dest", str(self.where(job, attempt))
            )
            if fetched.returncode == 75:
                self.state["phase"] = "paused-disconnected"
                self.save()
                return 4
            if fetched.returncode:
                return self.stop(
                    "failed physical segment history not fully fetched; no continuation"
                )
            self._admit_segments(job, attempt)
            self.state["phase"] = "paused-checkpoint-inspection"
            return self.stop(INSPECTION_HOLD)
        result = super().finish(job, attempt, reading)
        if result == 0 and attempt.admitted and job.kind == "train" and self.recovery_name(job):
            started = time.monotonic()
            try:
                self._retire_training(job, attempt)
            except (ValueError, OSError, RuntimeError):
                return self.stop("managed recovery retirement unverified; no subsequent launch")
            finally:
                attempt.overhead_hours += (time.monotonic() - started) / 3600
                self.save()
            self.resource_gate(attempt=attempt)
        return result

    def _retire_training(self, job, attempt) -> None:
        folder = self.where(job, attempt)
        actual = json.loads((folder / "result/run.json").read_text())
        identity_sha = actual["measurements"]["recovery"]["identity_sha256"]
        admitted = self.state["admitted"][job.key]
        self.state["retirement_pending"] = attempt.run
        self.save()
        root = sr.sft_root(self.spark)
        code = sr._remote_path(root + "/code/" + self.state["commit"])
        recovery = sr._remote_path(root + "/runs/" + attempt.run + "/recovery")
        host = load_prompt_path_7b_smoke_config(self.config.smoke_config).host_python
        import shlex

        command = (
            f'PYTHONPATH="{code}/src" {shlex.quote(host)} '
            f'"{code}/scripts/retire_spark_recovery.py" --root "{recovery}" '
            f"--final-step {actual['measurements']['optimizer_steps_run']} "
            f"--adapter-sha256 {admitted['adapter_sha256']} --identity-sha256 {identity_sha} "
            f"--seconds {self.operational.cleanup_seconds}"
        )
        output = (
            self.acc.run(command, timeout_s=self.operational.cleanup_seconds + 5)
            .check()
            .stdout.strip()
        )
        if output != "retired-managed-payloads":
            raise ValueError("managed retirement not verified")
        raw = self.acc.fetch_bytes(root + "/runs/" + attempt.run + "/recovery/retirement.json")
        proof = json.loads(raw)
        if (
            proof["adapter_sha256"] != admitted["adapter_sha256"]
            or proof["identity_sha256"] != identity_sha
            or proof["final_step"] != actual["measurements"]["optimizer_steps_run"]
        ):
            raise ValueError("managed retirement proof differs from admitted final identity")
        target = self.root / "retirement" / (attempt.run + ".json")
        target.parent.mkdir(parents=True, exist_ok=True)
        atomic_json(target, proof)
        self.state.setdefault("retired_recovery", {})[attempt.run] = file_sha(target)
        self.state.pop("retirement_pending")
        self.save()

    def recovery_s3(self, job, attempt, previous) -> bool:
        """Use one guarded memory-only flush per verified ended physical boundary."""
        reading = self.acc.probe()

        def failures():
            return free_machine_failures(
                reading,
                self.s3_memory_gib(job),
                max_other_gpu_processes=int(
                    self.spark.thresholds.get("max_other_gpu_processes", 0)
                ),
            )

        problems = failures()
        boundaries = self.state.setdefault("resume_flush_boundaries", {})
        if memory_only(problems) and attempt.run not in boundaries:
            if not previous.get("cleaned") or not previous.get("healthy"):
                raise ValueError("flush requires complete healthy ended physical boundary")
            boundaries[attempt.run] = {
                "history_sha256": previous["history_sha256"],
                "intent": now(),
            }
            self.ledger.flush_pending = self.ledger.last_flush = now()
            self.save()
            result = self.child("flush", "--for", "train", "--receipts", str(self.receipts))
            if result.returncode not in (0, FLUSH_NOTHING_DONE):
                self.stop("guarded recovery flush unverified; all subsequent launches blocked")
                return False
            self.ledger.flush_pending = None
            boundaries[attempt.run]["result"] = result.returncode
            self.save()
            reading = self.acc.probe()
            problems = failures()
        reason = co.s3_wait(self.ledger, not problems, now(), limit_hours=self.config.s3_wait_hours)
        if reason:
            self.stop("recovery S3 did not fit within its finite wait")
            return False
        self.save()
        return not problems

    def continue_training(self, header_file: Path, inspection_file: Path) -> int:
        """Continue one inspected healthy-host infrastructure failure, never a base retry."""
        self.verify_source()
        if (
            self.ledger.stopped != INSPECTION_HOLD
            or self.ledger.pending_stop
            or self.ledger.flush_pending
        ):
            raise ValueError("only the exact physical-segment inspection hold may continue")
        active = [(j, a) for j in self.ledger.jobs for a in j.attempts if a.ended is None]
        if len(active) != 1 or active[0][0].kind != "train":
            raise ValueError("one preserved logical training intent required")
        job, attempt = active[0]
        journal = self._admit_segments(job, attempt)
        previous = journal.state["segments"][-1]
        header = json.loads(header_file.read_text())
        inspection = json.loads(inspection_file.read_text())
        if (
            len(journal.state["segments"]) != 1
            or previous["reason"] != "command-exit"
            or previous["exit_code"] == 0
            or not previous["healthy"]
            or inspection.get("previous_history_sha256") != previous["history_sha256"]
            or inspection.get("checkpoint_sha256") != digest(header)
            or inspection.get("infrastructure_only") is not True
            or inspection.get("numerical_identity_pass") is not True
            or header.get("identity", {}).get("seed") != job.seed
            or header.get("identity", {})
            .get("provenance", {})
            .get("prompt_path", {})
            .get("condition")
            != job.arm
            or header.get("step", 0) <= 0
        ):
            raise ValueError("no finite healthy-host exact checkpoint continuation available")
        if not self.recovery_s3(job, attempt, previous):
            return 3 if self.ledger.stopped != INSPECTION_HOLD else 0
        if self.state.get("continuation_inspections", {}).get(attempt.run):
            raise ValueError("continuation already inspected/submitted; poll only")
        gap = dt.datetime.now(dt.UTC).timestamp() - previous["ended_epoch"]
        if gap < -self.config.monitor_slack_seconds:
            raise ValueError("segment/Mac clock disagreement prevents conservative gap accounting")
        gap = max(0.0, gap)
        journal.state["charged_gap_seconds"] = gap
        journal.save()
        self.state.setdefault("continuation_inspections", {})[attempt.run] = {
            "sha256": file_sha(inspection_file),
            "header_sha256": file_sha(header_file),
            "gap_seconds": gap,
            "logical_run": attempt.run,
            "time": now(),
        }
        self.ledger.stopped = None
        self.save()
        result = self._submit_training(
            job, attempt, header_file=header_file, inspection_file=inspection_file
        )
        if result.returncode not in (0, 75):
            return self.stop("continuation launch refused or unknown; inspect intent, never repeat")
        return 0
