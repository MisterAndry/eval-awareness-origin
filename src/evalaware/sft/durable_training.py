"""Future-only detached job control and finite recovery admission (ADR-0042).

No automatic retry, remote access, model construction or rollout occurs on import. Transport
callbacks use existing Spark access and normal S3/reservation/manifest launch operations.
Legacy jobs retain their old admission procedure/source; never reinterpret a live intent.
"""

from __future__ import annotations

import json
import math
import re
import shlex
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from evalaware.sft.recovery import RecoveryConfig, atomic_json, digest


def admit_resources(
    config: RecoveryConfig,
    *,
    spent_spark_hours: float,
    spent_local_hours: float,
    remaining_job_seconds: float,
    conservative_work_seconds: float,
    recovery_io_seconds: float,
    local_new_bytes: int,
    local_free_bytes: int,
    remote_new_bytes: int,
    remote_free_bytes: int,
    next_artifact_bytes: int,
) -> dict[str, Any]:
    """Reserve full atomic I/O peak and cumulative compute before any future submission.

    I/O estimate must be measured by the native smoke; zero is never a placeholder. Existing
    study capacity/reserves and S3 admission ALSO apply; these are additional recovery checks.
    """
    times = (
        spent_spark_hours,
        spent_local_hours,
        remaining_job_seconds,
        conservative_work_seconds,
        recovery_io_seconds,
    )
    sizes = (
        local_new_bytes,
        local_free_bytes,
        remote_new_bytes,
        remote_free_bytes,
        next_artifact_bytes,
    )
    if (
        any(isinstance(x, bool) or not math.isfinite(x) or x < 0 for x in times)
        or any(type(x) is not int or x < 0 for x in sizes)
        or next_artifact_bytes < config.nonrecovery_job_bytes
        or conservative_work_seconds <= 0
        or recovery_io_seconds <= 0
    ):
        raise ValueError("measured finite resources and positive I/O/work estimates required")
    required_seconds = conservative_work_seconds + recovery_io_seconds
    peak = config.peak_ring_bytes
    # Keep the ring remote; fetch bounded metadata, never all states into local cache.
    if (
        remaining_job_seconds > config.max_job_seconds
        or required_seconds > remaining_job_seconds
        or spent_spark_hours + (required_seconds + config.cleanup_seconds) / 3600
        > config.spark_hours
        or spent_local_hours >= config.local_hours
        or local_new_bytes + next_artifact_bytes > config.local_new_bytes
        or local_free_bytes - next_artifact_bytes < config.local_free_bytes
        or remote_new_bytes + peak + next_artifact_bytes > config.remote_new_bytes
        or remote_free_bytes < peak + next_artifact_bytes
    ):
        raise ValueError("recovery I/O/atomic peak/cumulative remaining envelope does not fit")
    if not config.permit_retirement:
        raise ValueError("full training requires accepted bounded recovery-ring retirement policy")
    return {
        "seconds": required_seconds,
        "peak_ring_bytes": peak,
        "state_reservation_bytes": config.state_bytes,
        "remaining_job_seconds": remaining_job_seconds,
        "spent_spark_hours": spent_spark_hours,
        "spent_local_hours": spent_local_hours,
    }


def guarded_command(
    inner: str,
    *,
    code_rel: str,
    host_python: str,
    run_rel: str,
    container: str,
    role: str,
    remaining_seconds: int,
    config: RecoveryConfig,
) -> str:
    """Build a resident watchdog command for the existing detached launch wrapper."""
    from evalaware.compute.spark import _remote_path

    if (
        not re.fullmatch(r"evalaware-train-[a-z0-9][a-z0-9-]*", container)
        or role not in {"trainer", "eval"}
        or type(remaining_seconds) is not int
        or not 0 < remaining_seconds <= config.max_job_seconds
    ):
        raise ValueError("closed owned role and remaining logical-job wall cap required")
    code, run = _remote_path(code_rel), _remote_path(run_rel)
    args = shlex.join(
        [
            "--command",
            inner,
            "--container",
            container,
            "--role",
            role,
            "--seconds",
            str(remaining_seconds),
            "--cleanup-seconds",
            str(config.cleanup_seconds),
            "--interval-seconds",
            str(config.watchdog_interval_seconds),
            "--min-available-bytes",
            str(config.min_available_bytes),
            "--journal",
            f"{run}/watchdog.jsonl",
        ]
    )
    return (
        f'PYTHONPATH="{code}/src" {shlex.quote(host_python)} '
        f'"{code}/scripts/guard_spark_command.py" {args}'
    )


def verify_history(
    records: list[dict[str, Any]],
    *,
    config: RecoveryConfig,
    container: str,
    role: str,
    seconds: int,
) -> dict[str, Any]:
    """Verify COMPLETE fsynced watchdog history on reconnect before retrieval/next launch.

    A late healthy sample never replaces earlier RAM/OOM/gap evidence. Missing end/cleanup
    remains unknown and permits polling only. Failed jobs are not admitted by this function.
    """
    if len(records) < 3 or records[0].get("event") != "start" or records[-1].get("event") != "end":
        raise ValueError("complete watchdog start/samples/end required; otherwise poll only")
    first, end = records[0], records[-1]
    if (
        first.get("seconds") != seconds
        or first.get("cleanup_seconds") != config.cleanup_seconds
        or first.get("interval_seconds") != config.watchdog_interval_seconds
        or first.get("floor") != config.min_available_bytes
        or type(end.get("code")) is not int
        or end.get("cleaned") is not True
        or end.get("reason")
        not in {"command-exit", "ram-floor", "kernel-oom", "job-deadline", "health-unverified"}
    ):
        raise ValueError("watchdog identity/limits/cleanup not verified")
    previous_elapsed = previous_epoch = None
    samples = []
    for k, rec in enumerate(records):
        if rec.get("container") != container or rec.get("role") != role:
            raise ValueError("watchdog container/role drift")
        elapsed, epoch = rec.get("elapsed"), rec.get("time")
        if any(
            isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0
            for v in (elapsed, epoch)
        ) or (
            previous_elapsed is not None
            and (
                elapsed < previous_elapsed
                or epoch < previous_epoch
                or elapsed - previous_elapsed
                > config.watchdog_interval_seconds + config.cleanup_seconds
            )
        ):
            raise ValueError("incomplete/nonmonotone watchdog coverage")
        if k and k < len(records) - 1 and rec.get("event") != "sample":
            raise ValueError("unexpected watchdog event")
        if k < len(records) - 1:
            if (
                type(rec.get("available")) is not int
                or rec["available"] < 0
                or type(rec.get("oom")) is not int
                or rec["oom"] < 0
            ):
                raise ValueError("watchdog counters unreadable")
            samples.append(rec)
        previous_elapsed, previous_epoch = elapsed, epoch
    if end["elapsed"] > seconds + config.cleanup_seconds:
        raise ValueError("watchdog segment exceeded admitted wall plus cleanup")
    healthy = all(
        s["available"] >= config.min_available_bytes and s["oom"] == first["oom"] for s in samples
    )
    if end["code"] == 0 and (not healthy or end["reason"] != "command-exit"):
        raise ValueError("adverse watchdog history cannot be admitted by a successful tail")
    return {
        "elapsed_seconds": end["elapsed"],
        "healthy": healthy,
        "exit_code": end["code"],
        "history_sha256": digest(records),
        "cleaned": True,
        "reason": end["reason"],
        "started_epoch": first["time"],
        "ended_epoch": end["time"],
    }


class DurableJob:
    """Persist submission intent once; disconnect yields a finite paused disposition.

    The journal is distinct from the frozen coordinator ledger. One writer holds its existing
    lock. Recovery is an explicitly inspected continuation, never an infrastructure reset.
    """

    def __init__(self, path: Path, config: RecoveryConfig):
        self.path, self.config = path, config
        self.state = json.loads(path.read_text())
        if self.state["config_sha256"] != digest(config.__dict__):
            raise ValueError("durable job operational config drift")

    @classmethod
    def create(
        cls,
        path: Path,
        config: RecoveryConfig,
        *,
        identity: dict[str, Any],
        gate: dict[str, Any],
        previous_charged_spark_hours: float,
    ) -> DurableJob:
        """Reserve a new logical job only after exact future-source and native-smoke PASS.

        `identity` binds source, seed/condition/base/recipe/input/schedule/platform. Legacy
        endpoint admission is separately pinned in the boundary review, never reclassified.
        """
        required = {
            "source_commit",
            "seed",
            "condition",
            "base_sha256",
            "recipe_sha256",
            "input_sha256",
            "schedule_sha256",
            "platform_sha256",
        }
        if (
            set(identity) != required
            or not re.fullmatch("[0-9a-f]{40}", identity["source_commit"])
            or any(
                not re.fullmatch("[0-9a-f]{64}", identity[k])
                for k in required - {"source_commit", "seed", "condition"}
            )
            or type(identity["seed"]) is not int
            or identity["condition"] not in {"open", "blocked"}
            or gate.get("verdict") != "pass"
            or gate.get("allow_future_source") is not True
            or gate.get("source_commit") != identity["source_commit"]
            or gate.get("recovery_config_sha256") != digest(config.__dict__)
            or gate.get("native_smoke_pass") is not True
            or not re.fullmatch("[0-9a-f]{64}", gate.get("native_smoke_sha256", ""))
            or not math.isfinite(previous_charged_spark_hours)
            or previous_charged_spark_hours < 0
        ):
            raise ValueError("exact reviewed future source/native parity/identity/charges required")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x") as stream:
            json.dump(
                {
                    "config_sha256": digest(config.__dict__),
                    "identity": identity,
                    "gate_sha256": digest(gate),
                    "segments": [],
                    "phase": "ready",
                    "previous_charged_spark_hours": previous_charged_spark_hours,
                },
                stream,
            )
            stream.flush()
            import os

            os.fsync(stream.fileno())
        return cls(path, config)

    def save(self) -> None:
        """Durably publish state before each external side effect."""
        atomic_json(self.path, self.state)

    def remaining_seconds(self) -> float:
        """Charge every completed segment including I/O, startup, replay and cleanup."""
        return (
            self.config.max_job_seconds
            - self.state.get("charged_gap_seconds", 0)
            - sum(s.get("elapsed_seconds", 0) for s in self.state["segments"])
        )

    def submit(
        self,
        run: str,
        command: str,
        launch: Callable[[], Any],
        *,
        resource_receipt: dict[str, Any],
        resume_header: dict[str, Any] | None = None,
        inspected_failure: dict[str, Any] | None = None,
    ) -> Any:
        """Write immutable intent, then call the normal admitted launcher exactly once.

        A thrown transport error or ambiguous reply stays submitted-unknown; callers poll
        that same run. A pending intent NEVER calls launch again. One full-state recovery is
        allowed only after complete prior absence/history, explicit infrastructure inspection
        and fresh remaining capacity; no recovery for numerical or identity failure.
        """
        segments = self.state["segments"]
        if (
            self.state["phase"] not in {"ready", "ended"}
            or any("elapsed_seconds" not in s for s in segments)
            or len(segments) > self.config.max_recoveries
            or not re.fullmatch("[a-z0-9][a-z0-9-]*", run)
        ):
            raise ValueError("pending/unknown/paused/exhausted job cannot submit")
        charged = (
            self.state["previous_charged_spark_hours"]
            + (
                sum(s.get("elapsed_seconds", 0) for s in segments)
                + self.state.get("charged_gap_seconds", 0)
            )
            / 3600
        )
        if (
            resource_receipt.get("spent_spark_hours", -1) < charged
            or resource_receipt.get("remaining_job_seconds") != self.remaining_seconds()
            or resource_receipt.get("seconds", 0) <= 0
            or resource_receipt["seconds"] > self.remaining_seconds()
            or resource_receipt.get("peak_ring_bytes") != self.config.peak_ring_bytes
        ):
            raise ValueError("fresh cumulative recovery resource admission required")
        if segments:
            previous = segments[-1]
            if (
                previous["exit_code"] == 0
                or not previous["cleaned"]
                or not resume_header
                or not inspected_failure
                or inspected_failure.get("infrastructure_only") is not True
                or inspected_failure.get("previous_history_sha256") != previous["history_sha256"]
                or inspected_failure.get("checkpoint_sha256") != digest(resume_header)
                or inspected_failure.get("numerical_identity_pass") is not True
                or type(resume_header.get("step")) is not int
                or resume_header["step"] <= 0
            ):
                raise ValueError(
                    "one inspected exact full-state infrastructure continuation required"
                )
        elif resume_header is not None:
            raise ValueError("first segment cannot import a foreign checkpoint")
        segment = {
            "run": run,
            "command_sha256": digest(command),
            "resource_receipt": resource_receipt,
            "remaining_seconds_at_launch": self.remaining_seconds(),
            "resume_header": resume_header,
            "inspection": inspected_failure,
            "intent": "submitted-unknown",
            "intent_epoch": time.time(),
        }
        segments.append(segment)
        self.state["phase"] = "submitted-unknown"
        self.save()
        return launch()

    def disconnected(self) -> None:
        """Persist finite pause and return control; NEVER terminate a healthy detached job."""
        self.state["phase"] = "paused-disconnected"
        self.save()

    def reconnect(
        self, poll: Callable[[], dict[str, Any]], history: list[dict[str, Any]] | None = None
    ) -> str:
        """Poll existing intent only; complete history before ended/ready admission."""
        if not self.state["segments"]:
            raise ValueError("no submitted intent to reconnect")
        segment = self.state["segments"][-1]
        if "elapsed_seconds" in segment:
            raise ValueError("completed segment is immutable; do not re-admit")
        reading = poll()
        if reading.get("up") == 1 and reading.get("exit") is None:
            self.state["phase"] = "running"
            self.save()
            return "poll-only"
        if reading.get("up") != 0 or reading.get("exit") is None or history is None:
            self.disconnected()
            return "paused-unknown"
        outcome = verify_history(
            history,
            config=self.config,
            container=f"evalaware-train-{segment['run']}",
            role="trainer",
            seconds=int(segment["remaining_seconds_at_launch"]),
        )
        if outcome["exit_code"] != reading["exit"]:
            raise ValueError("wrapper/watchdog exits differ")
        segment.update(outcome)
        self.state["phase"] = "ended"
        self.save()
        return "ended-needs-normal-admission"


def remaining_storage(
    config: RecoveryConfig,
    *,
    measured_remote_bytes: int,
    pending_trainings: int,
    pending_capabilities: int,
    current_ring_bytes: int = 0,
    existing_current_adapters: int = 0,
) -> int:
    """Forecast complete remaining family retention plus one atomic active ring, or stop.

    Reuses no old weights and deletes no historical data. A resume may subtract only named,
    independently verified current-job canonical counterparts and its measured managed ring.
    """
    values = (
        measured_remote_bytes,
        pending_trainings,
        pending_capabilities,
        current_ring_bytes,
        existing_current_adapters,
    )
    if any(type(value) is not int or value < 0 for value in values):
        raise ValueError("nonnegative exact storage inventory/counts required")
    needed_adapters = (
        pending_trainings * config.canonical_adapters_per_job - existing_current_adapters
    )
    if needed_adapters < 0 or current_ring_bytes > config.peak_ring_bytes:
        raise ValueError("managed/canonical current-job subtraction is inconsistent")
    forecast = (
        measured_remote_bytes
        + needed_adapters * config.canonical_adapter_bytes
        + pending_trainings * config.retained_training_metadata_bytes
        + pending_capabilities * config.retained_capability_bytes_per_job
        + max(0, config.peak_ring_bytes - current_ring_bytes)
    )
    if forecast > config.remote_new_bytes:
        raise ValueError("complete remaining family retention plus atomic ring does not fit")
    return forecast
