"""Reduce the EXP-047 paired CUDA profiles to timings and the original wall forecast."""

from __future__ import annotations

import json
import statistics
from pathlib import Path

from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_cuda as cuda
from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.utils.config import load_yaml


def _timing(left: list[float], right: list[float]) -> dict:
    before, after = sum(left), sum(right)
    reductions = [1 - y / x for x, y in zip(left, right, strict=True)]
    return dict(
        scalar_seconds=before,
        gather_seconds=after,
        saved_seconds=before - after,
        reduction_fraction=1 - after / before,
        speedup=before / after,
        paired_block_reduction=dict(
            min=min(reductions), median=statistics.median(reductions), max=max(reductions)
        ),
    )


def summarize(
    plan_path: Path, source: Path, prior_path: Path, earlier_attempts: list[Path]
) -> dict:
    """Return safe aggregates and replay the ADR-0081 forecast from exact profiles."""
    complete_path = source / "complete.json"
    complete = json.loads(complete_path.read_bytes())
    outer = json.loads((source / "outer.json").read_bytes())
    earlier = [json.loads(path.read_bytes()) for path in earlier_attempts]
    spark_charge = outer["charged_seconds"] + sum(row["charged_seconds"] for row in earlier)
    prior = json.loads(prior_path.read_bytes())
    plan = load_yaml(plan_path)
    route = load_yaml(Path(plan["route"]))
    integration = measured.load(Path(route["integration"]))
    arms = build.load(Path(integration.build_config)).checkpoints
    if (
        complete["plan_sha256"] != build.sha(plan_path)
        or complete["block_order"] != plan["block_order"]
        or complete["minimum_full_reduction"] != plan["minimum_full_reduction"]
        or set(complete["parity"]) != set(arms)
        or not all(p["passed"] and p["groups"] == 20 for p in complete["parity"].values())
    ):
        raise ValueError("complete fixed parity evidence required")
    order = plan["block_order"]
    lengths = measured.smoke_lengths(integration.smoke)
    profiles = {}
    path_names = ("scalar", "gather")
    for arm in arms:
        profiles[arm] = json.loads((source / f"timing-{arm}.json").read_bytes())
        for path in path_names:
            current = profiles[arm][path]
            if len(current["groups"]) != len(lengths) or len(current["blocks"]) != len(order):
                raise ValueError("incomplete paired shape schedule")
            for i, (block, first) in enumerate(zip(current["blocks"], order, strict=True)):
                n = len(lengths) * (i + 1) // len(order) - len(lengths) * i // len(order)
                if (
                    block["groups"] != n
                    or block["sequences"] != 3 * n
                    or block["first"] != ((path == "scalar") == (first == "A"))
                    or not 0 < block["scoring_seconds"] <= block["journal_path_seconds"]
                ):
                    raise ValueError("invalid paired block evidence")

    load_unload = sum(complete["load_unload_seconds"].values())
    paired_blocks = {
        arm: [
            dict(
                groups=left["groups"],
                first="scalar" if left["first"] else "gather",
                scalar_scoring_seconds=left["scoring_seconds"],
                gather_scoring_seconds=right["scoring_seconds"],
                scalar_journal_path_seconds=left["journal_path_seconds"],
                gather_journal_path_seconds=right["journal_path_seconds"],
            )
            for left, right in zip(
                profiles[arm]["scalar"]["blocks"], profiles[arm]["gather"]["blocks"], strict=True
            )
        ]
        for arm in arms
    }
    timing = {
        arm: {
            key.removesuffix("_seconds"): _timing(
                [block[key] for block in profiles[arm]["scalar"]["blocks"]],
                [block[key] for block in profiles[arm]["gather"]["blocks"]],
            )
            for key in ("scoring_seconds", "journal_path_seconds")
        }
        for arm in arms
    }
    overall = {
        key.removesuffix("_seconds"): _timing(
            [block[key] for arm in arms for block in profiles[arm]["scalar"]["blocks"]],
            [block[key] for arm in arms for block in profiles[arm]["gather"]["blocks"]],
        )
        for key in ("scoring_seconds", "journal_path_seconds")
    }
    journal = overall["journal_path"]
    overall["journal_plus_shared_reload"] = _timing(
        [journal["scalar_seconds"] + load_unload], [journal["gather_seconds"] + load_unload]
    )
    counts = dict(
        timed_sequences_per_path=integration.smoke.max_sequences,
        untimed_parity_sequences=6 * sum(p["groups"] for p in complete["parity"].values()),
        untimed_warmup_sequences=6 * integration.smoke.cold_groups * len(arms),
    )
    untimed = counts["untimed_parity_sequences"] + counts["untimed_warmup_sequences"]
    counts["new_synthetic_sequences"] = 2 * counts["timed_sequences_per_path"] + untimed
    counts["development_plus_actual_synthetic_sequences"] = (
        integration.development.max_sequences + counts["new_synthetic_sequences"]
    )

    dry = dict(
        synthetic=True,
        stages={
            split: dict(
                completed_sequences=limits.max_sequences,
                reserved_sequences=limits.max_sequences,
                logical_records=limits.max_sequences // 3,
                io_wall_seconds=prior["cpu_dry_io_floor_seconds"][split],
            )
            for split, limits in (
                ("development", integration.development),
                ("final", integration.final),
            )
        },
    )
    forecasts = {}
    overheads = {}
    for path in path_names:
        timed = {
            "timings": {arm: {"groups": profiles[arm][path]["groups"]} for arm in arms},
            "completed_sequences": counts["timed_sequences_per_path"],
            "reserved_sequences": counts["timed_sequences_per_path"],
        }
        early_groups = sum(
            sum(profiles[arm][path]["groups"][: integration.smoke.cold_groups]) for arm in arms
        )
        overheads[path] = {
            split: dict(
                values,
                cold_seconds=max(values["cold_seconds"], early_groups),
                checkpoint_load_unload_seconds=load_unload,
            )
            for split, values in prior["overhead_seconds"].items()
        }
        forecasts[path] = cuda.forecast(
            integration,
            arms,
            timed,
            dry,
            {split: sum(values.values()) for split, values in overheads[path].items()},
            smoke_seconds=spark_charge,
            parity_sequences=untimed,
        )
    return dict(
        engineering_only=True,
        **complete,
        **outer,
        earlier_startup_attempts=earlier,
        total_spark_charge_seconds=spark_charge,
        source_sha256={
            "reviewed_spark_receipt": build.sha(prior_path),
            **{
                path.name: build.sha(path)
                for path in (
                    complete_path,
                    source / "outer.json",
                    *(source / f"timing-{arm}.json" for arm in arms),
                )
            },
        },
        inventory=counts,
        suite_sequences_fit_development_cap=(
            counts["development_plus_actual_synthetic_sequences"] <= 100000
        ),
        timings=timing,
        paired_blocks=paired_blocks,
        overall=overall,
        material_full_improvement=all(
            row["journal_path"]["reduction_fraction"] >= plan["minimum_full_reduction"]
            for row in [overall, *timing.values()]
        ),
        measured_groups_per_checkpoint_per_path=len(lengths),
        observed_sequence_token_range=[min(lengths), max(lengths)],
        cpu_dry_io_floor_seconds=prior["cpu_dry_io_floor_seconds"],
        forecast_overhead_seconds=overheads,
        forecast=forecasts,
    )
