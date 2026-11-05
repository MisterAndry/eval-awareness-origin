"""Read-only physical rollback proof for the fixed EXP-039 procedure (ADR-0042)."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from evalaware.sft.recovery import digest, file_sha


def native_metadata_files(config: Any) -> tuple[str, ...]:
    """Return the complete small native proof fetch list relative to its run directory."""
    return ("native/summary.json",) + tuple(
        f"native/{condition}/{name}"
        for condition in config.conditions
        for name in (
            "identity.json",
            "parity.json",
            "continuous-parity.json",
            "interruption.json",
            "recovery/retirement.json",
            "uninterrupted/recovery/retirement.json",
            "managed-reference/retirement.json",
            "recovery/physical-segment-0000.jsonl",
            "recovery/physical-segment-0001.jsonl",
            "uninterrupted/recovery/physical-segment-0000.jsonl",
        )
    )


def _read(path: Path) -> Any:
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 512_000:
        raise ValueError("missing/aliased/oversized native physical proof")
    result = json.loads(path.read_text())
    digest(result)  # reject nonfinite JSON anywhere in the proof
    return result


def journal(
    path: Path,
    *,
    first_step: int,
    last_step: int,
    resumed_step: int | None,
    partial_step: int | None,
    loss_tokens_per_microbatch: int,
    host_bounds: tuple[float, float],
) -> list[dict[str, Any]]:
    """Verify exact fixed row/exposure/event order, including the one failed batch build.

    Returns the immutable events; the partial segment must contain a started second
    microbatch after its first backward, but no corresponding completion or optimizer step.
    """
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 512_000:
        raise ValueError("missing/aliased/oversized native physical journal")
    events = [json.loads(line) for line in path.read_text().splitlines()]
    digest(events)
    expected = [{"event": "segment-start", "resumed_step": resumed_step}]
    for step in range(first_step, last_step + 1):
        for micro in range(2):
            common = dict(step=step, microbatch=micro, rows=[micro])
            expected.append(
                dict(
                    event="microbatch-start",
                    planned_loss_tokens=loss_tokens_per_microbatch,
                    **common,
                )
            )
            expected.append(
                dict(event="microbatch-complete", loss_tokens=loss_tokens_per_microbatch, **common)
            )
        expected.append(
            dict(event="optimizer-complete", step=step, loss_tokens=2 * loss_tokens_per_microbatch)
        )
    if partial_step is not None:
        for micro in range(2):
            common = dict(step=partial_step, microbatch=micro, rows=[micro])
            expected.append(
                dict(
                    event="microbatch-start",
                    planned_loss_tokens=loss_tokens_per_microbatch,
                    **common,
                )
            )
            if micro == 0:
                expected.append(
                    dict(
                        event="microbatch-complete",
                        loss_tokens=loss_tokens_per_microbatch,
                        **common,
                    )
                )
    else:
        expected.append(dict(event="segment-complete", step=last_step))
    if len(events) != len(expected):
        raise ValueError("native physical journal missing/extra event or interrupted work")
    previous = host_bounds[0]
    for event, required in zip(events, expected, strict=True):
        epoch = event.get("time")
        if (
            isinstance(epoch, bool)
            or not isinstance(epoch, (int, float))
            or not math.isfinite(epoch)
            or not previous <= epoch <= host_bounds[1]
            or any(type(event.get(k)) is not type(v) or event[k] != v for k, v in required.items())
        ):
            raise ValueError("native physical event order/exposure/host identity differs")
        previous = epoch
        if event["event"] in {"microbatch-complete", "optimizer-complete"}:
            keys = (
                ("loss_sum",)
                if event["event"] == "microbatch-complete"
                else ("loss", "lr", "grad_norm")
            )
            if any(
                isinstance(event.get(k), bool)
                or not isinstance(event.get(k), (int, float))
                or not math.isfinite(event[k])
                for k in keys
            ):
                raise ValueError("native physical numerical evidence missing/nonfinite")
    return events


def verify_native_physical(
    folder: Path,
    config: Any,
    *,
    condition: str,
    commit: str,
    parity: dict[str, Any],
    host_bounds: tuple[float, float],
    wall_seconds: float,
) -> dict[str, Any]:
    """Bind actual prefix/rollback/replay journals, interruption and canonical checkpoint3.

    Does not construct a model. Summary booleans cannot replace missing physical evidence.
    Counts are fixed before native use; numerical observations never adjust tolerances/rules.
    """
    identity = _read(folder / "identity.json")
    expected_rows = [
        dict(input_ids=ids, labels=config.labels, seq_lengths=[len(ids)])
        for ids in (config.original, config.replaced)
    ]
    if (
        identity.get("source_commit") != commit
        or identity.get("condition") != condition
        or identity.get("seed") != config.seed
        or identity.get("rows") != expected_rows
        or identity.get("schedule") != [[[0], [1]] for _ in range(config.full_schedule_steps)]
        or identity.get("initial_trainable_sha256") != parity.get("initial_trainable_sha256")
        or _read(folder / "parity.json") != parity
    ):
        raise ValueError("native physical identity or saved numerical parity differs")
    identity_sha = digest(identity)
    continuous = _read(folder / "continuous-parity.json")
    interruption = _read(folder / "interruption.json")
    roots = [folder / "uninterrupted/recovery", folder / "recovery"]
    expected_names = [
        ["physical-segment-0000.jsonl"],
        ["physical-segment-0000.jsonl", "physical-segment-0001.jsonl"],
    ]
    hashes = []
    for root, names, record in zip(roots, expected_names, [continuous, parity], strict=True):
        actual = {p.name: file_sha(p) for p in root.glob("physical-segment-*.jsonl")}
        if set(actual) != set(names) or record.get("physical_stream_sha256") != actual:
            raise ValueError("native physical journal hashes/names differ")
        retirement = _read(root / "retirement.json")
        if retirement.get("identity_sha256") != identity_sha:
            raise ValueError("native canonical retirement has different physical identity")
        hashes.append(actual)
    headers = _read(roots[1] / "retirement.json")["generation_headers"]
    committed = [h for h in headers if h.get("step") == config.committed_step]
    if (
        len(committed) != 1
        or interruption.get("header") != committed[0]
        or committed[0].get("identity") != identity
        or interruption.get("microbatch_calls") != config.fail_microbatch
        or interruption.get("partial_step_rolled_back") is not True
        or interruption.get("physical_stream_sha256")
        != {expected_names[1][0]: hashes[1][expected_names[1][0]]}
        or not isinstance(interruption.get("elapsed_seconds"), (int, float))
        or not 0 < interruption["elapsed_seconds"] <= wall_seconds
        or continuous.get("pass") is not True
        or continuous.get("full_state_exact") is not True
        or continuous.get("initial_trainable_sha256") != identity["initial_trainable_sha256"]
    ):
        raise ValueError("native interruption/checkpoint3/continuous identity proof failed")
    tokens = sum(label != -100 for label in config.labels)
    complete = journal(
        roots[0] / expected_names[0][0],
        first_step=1,
        last_step=config.steps,
        resumed_step=None,
        partial_step=None,
        loss_tokens_per_microbatch=tokens,
        host_bounds=host_bounds,
    )
    prefix = journal(
        roots[1] / expected_names[1][0],
        first_step=1,
        last_step=config.committed_step + 1,
        resumed_step=None,
        partial_step=config.committed_step + 2,
        loss_tokens_per_microbatch=tokens,
        host_bounds=host_bounds,
    )
    resumed = journal(
        roots[1] / expected_names[1][1],
        first_step=config.committed_step + 1,
        last_step=config.steps,
        resumed_step=config.committed_step,
        partial_step=None,
        loss_tokens_per_microbatch=tokens,
        host_bounds=host_bounds,
    )
    if not complete[-1]["time"] <= prefix[0]["time"] <= prefix[-1]["time"] <= resumed[0]["time"]:
        raise ValueError("native fresh physical processes overlap or reorder")
    # Equal logical step/microbatch must have exactly the same observations in replay.
    numerical = {
        (e["event"], e["step"], e.get("microbatch")): {k: v for k, v in e.items() if k != "time"}
        for e in complete
        if e["event"] in {"microbatch-complete", "optimizer-complete"}
    }
    for event in prefix + resumed:
        if event["event"] in {"microbatch-complete", "optimizer-complete"} and {
            k: v for k, v in event.items() if k != "time"
        } != numerical.get((event["event"], event["step"], event.get("microbatch"))):
            raise ValueError("native replayed physical numerical exposure differs")
    logical_tokens = config.steps * 2 * tokens
    physical_tokens = sum(
        e["loss_tokens"] for e in prefix + resumed if e["event"] == "microbatch-complete"
    )
    if (
        parity.get("loss_tokens") != logical_tokens
        or parity.get("replayed_microbatches")
        != config.fail_microbatch - 1 - 2 * config.committed_step
    ):
        raise ValueError("native logical/physical replay counts differ")
    return dict(
        identity_sha256=identity_sha,
        journal_sha256=hashes,
        logical_loss_tokens=logical_tokens,
        physical_completed_loss_tokens=physical_tokens,
        completed_physical_updates=sum(
            e["event"] == "optimizer-complete" for e in prefix + resumed
        ),
        incomplete_microbatches=sum(e["event"] == "microbatch-start" for e in prefix + resumed)
        - sum(e["event"] == "microbatch-complete" for e in prefix + resumed),
        interruption_sha256=file_sha(folder / "interruption.json"),
    )
