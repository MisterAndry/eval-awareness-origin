"""EXP-038 family/resource admission; no launch merely from constructing a plan.

Implements ADR-0041's fixed counterbalanced family, cumulative charging and finite
capacity stops. Numerical training/analysis consumers retain their separate pre-use gate.
"""

from __future__ import annotations

import math
from collections.abc import Mapping

from evalaware.sft import coordinator as co
from evalaware.utils.config import PromptPathStudyConfig, load_prompt_path_config


def plan(config: PromptPathStudyConfig) -> co.Plan:
    """Return the exact sixteen-training/base-plus-sixteen capability job family."""
    graph = load_prompt_path_config(config.graph_config)
    return co.Plan(
        experiment=config.experiment,
        arms_config=graph.arms_config,
        spark=config.spark,
        train_order=tuple((str(condition), int(seed)) for condition, seed in config.train_order),
        measures=tuple(config.measures),
        base_capability=True,
        tag=config.tag,
        artifacts=config.artifact_root,
        ceiling_hours=config.spark_hours,
        defaults=tuple(config.default_hours.items()),
        capability_version="evaluation.json",
        fetch_recorded=True,
        flush=True,
        tag_training=True,
    )


def family_compute(
    config: PromptPathStudyConfig,
    ledger: co.Ledger,
    *,
    charged_spark_hours: float,
    additional_hours_by_kind: Mapping[str, float] | None = None,
    current_job_key: str | None = None,
    current_remaining_hours: float | None = None,
) -> dict[str, float]:
    """Bound the entire pending family, optionally replacing one job by its verified suffix.

    The caller supplies already charged physical attempts, gaps and overheads. A recovery
    keeps its active logical Attempt; replacing only that pending job avoids charging a new
    full training while still reserving every later training/capability and existing reserves.
    """
    if not math.isfinite(charged_spark_hours) or charged_spark_hours < 0:
        raise ValueError("finite nonnegative charged Spark hours required")
    if additional_hours_by_kind is not None and (
        set(additional_hours_by_kind) - set(config.default_hours)
        or any(not math.isfinite(value) or value < 0 for value in additional_hours_by_kind.values())
    ):
        raise ValueError("finite nonnegative engineering overhead for known kinds required")
    pending = [j for j in ledger.jobs if not j.done]
    if current_job_key is not None:
        if (
            sum(j.key == current_job_key for j in pending) != 1
            or current_remaining_hours is None
            or not math.isfinite(current_remaining_hours)
            or current_remaining_hours <= 0
        ):
            raise ValueError("exact pending logical job and positive remaining suffix required")
    elif current_remaining_hours is not None:
        raise ValueError("remaining suffix needs an exact pending logical job")
    failures = sum(j.failures for j in ledger.jobs)
    if failures > config.infrastructure_retries:
        raise ValueError("global retry ceiling exceeded")
    estimates = {
        key: co.estimate_hours(ledger, key, config.default_hours)
        + (additional_hours_by_kind or {}).get(key, 0.0)
        for key in config.default_hours
    }
    remaining = sum(
        current_remaining_hours if j.key == current_job_key else estimates[j.kind] for j in pending
    )
    retry = max(estimates.values()) if failures < config.infrastructure_retries else 0.0
    reserve = (
        config.fetch_reserve_hours + config.launch_reserve_hours + config.cleanup_seconds / 3600
    )
    if charged_spark_hours + remaining + retry + reserve > config.spark_hours:
        raise ValueError("conservative remaining family no longer fits the Spark envelope")
    return {
        "charged_spark_hours": charged_spark_hours,
        "remaining_family_hours": remaining,
        "retry_reserve_hours": retry,
        "reserved_overhead_hours": reserve,
    }


def capacity(
    config: PromptPathStudyConfig,
    ledger: co.Ledger,
    *,
    now: str,
    kind: str,
    local_free_bytes: int,
    local_new_bytes: int,
    remote_new_bytes: int,
    next_remote_bytes: int,
    local_compute_hours: float,
    additional_hours_by_kind: Mapping[str, float] | None = None,
    reserve_full_local_allocation: bool = True,
    next_local_bytes: int | None = None,
) -> dict[str, float]:
    """Admit a job with reserved family/retry/fetch headroom or raise a finite stop.

    Counts every spent attempt and charged overhead, including the measured engineering
    scope passed as ledger.env_hours. Failed attempts never lower a same-kind estimate.
    Returned wall cap also fits the cumulative remaining envelope; no over-budget retry.
    """
    if kind not in config.default_hours:
        raise ValueError("unknown job kind")
    counters = (local_free_bytes, local_new_bytes, remote_new_bytes, next_remote_bytes)
    if any(type(x) is not int or x < 0 for x in counters):
        raise ValueError("nonnegative measured byte inventories required")
    if not math.isfinite(local_compute_hours) or local_compute_hours < 0:
        raise ValueError("invalid local compute charge")
    if ledger.stopped or ledger.pending_stop or ledger.flush_pending:
        raise ValueError("unresolved incident/flush prevents any launch")
    if any(a.ended is None for j in ledger.jobs for a in j.attempts):
        raise ValueError("a submitted/running attempt already exists")
    if local_compute_hours >= config.local_compute_hours:
        raise ValueError("local compute ceiling exhausted")
    if local_new_bytes > config.local_new_bytes:
        raise ValueError("local artifact ceiling exceeded")
    if type(reserve_full_local_allocation) is not bool or (
        next_local_bytes is not None and (type(next_local_bytes) is not int or next_local_bytes < 0)
    ):
        raise ValueError(
            "explicit local allocation timing and nonnegative next-write bound required"
        )
    immediate = next_remote_bytes if next_local_bytes is None else next_local_bytes
    if not reserve_full_local_allocation and local_new_bytes + immediate > config.local_new_bytes:
        raise ValueError("next local operation exceeds unchanged artifact ceiling")
    allocation = (
        config.local_new_bytes - local_new_bytes if reserve_full_local_allocation else immediate
    )
    required_free = config.local_reserve_bytes + allocation
    if local_free_bytes < required_free:
        raise ValueError(
            "unconfirmed local full-cache retention headroom"
            if reserve_full_local_allocation
            else "unconfirmed current local operation headroom"
        )
    if remote_new_bytes + next_remote_bytes > config.remote_new_bytes:
        raise ValueError("remote artifact headroom exhausted")
    used = co.used_hours(ledger, now)
    family = family_compute(
        config,
        ledger,
        charged_spark_hours=used,
        additional_hours_by_kind=additional_hours_by_kind,
    )
    wall = min(
        config.job_wall_hours[kind], config.spark_hours - used - family["reserved_overhead_hours"]
    )
    estimate = co.estimate_hours(ledger, kind, config.default_hours) + (
        additional_hours_by_kind or {}
    ).get(kind, 0.0)
    if wall < estimate:
        raise ValueError("insufficient next-job wall headroom")
    return {
        "charged_spark_hours": used,
        "remaining_family_hours": family["remaining_family_hours"],
        "retry_reserve_hours": family["retry_reserve_hours"],
        "job_wall_seconds": math.floor(wall * 3600),
        "required_local_free_bytes": required_free,
    }


def cumulative_resources(
    config: PromptPathStudyConfig,
    *,
    charged_spark_hours: float,
    local_compute_hours: float,
    local_new_bytes: int,
    local_free_bytes: int,
    remote_new_bytes: int,
) -> dict[str, float | int]:
    """Audit actual cumulative use at every completion/final gate (ADR-0041).

    No future-job reserve substitutes for these measured hard ceilings. Equality at
    a ceiling is allowed here; launching more work requires separate headroom.
    """
    readings = dict(
        charged_spark_hours=charged_spark_hours,
        local_compute_hours=local_compute_hours,
        local_new_bytes=local_new_bytes,
        local_free_bytes=local_free_bytes,
        remote_new_bytes=remote_new_bytes,
    )
    if any(not math.isfinite(x) or x < 0 for x in readings.values()):
        raise ValueError("invalid cumulative resource inventory")
    if any(type(x) is not int for x in (local_new_bytes, local_free_bytes, remote_new_bytes)):
        raise ValueError("measured integer byte inventories required")
    for key, cap in (
        ("charged_spark_hours", config.spark_hours),
        ("local_compute_hours", config.local_compute_hours),
        ("local_new_bytes", config.local_new_bytes),
        ("remote_new_bytes", config.remote_new_bytes),
    ):
        if readings[key] > cap:
            raise ValueError(f"cumulative {key} ceiling exceeded")
    if local_free_bytes < config.local_reserve_bytes:
        raise ValueError("cumulative local free-space reserve violated")
    return readings
