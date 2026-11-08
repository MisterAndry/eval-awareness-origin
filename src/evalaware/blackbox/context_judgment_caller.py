"""Durable checkpoint caller and compact output consumer for ADR-0051.

This layer is independent of the model loader. Only the separately gated measured
entry point supplies a real scorer. The dry path supplies numeric fixtures.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import time
from collections.abc import Callable, Iterable, Iterator, Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, BinaryIO

from evalaware.blackbox.context_judgment import sha
from evalaware.data.context_judgment import cells
from evalaware.stats.context_judgment_final import ParentKey, summarize_partitions

INTENT_BYTES = 256
VECTOR_BYTES = 512
REFERENCE_BYTES = 128
METADATA_RESERVE = 262144
HEX = re.compile(r"[a-f0-9]{64}")


@dataclass(frozen=True)
class Job:
    """One exact canonical prompt group with its parent/gold identity."""

    parent: int
    gold: int
    identity: str
    item: dict


@dataclass(frozen=True)
class Limits:
    """Per-attempt ceilings, distinct from the logical workload."""

    seconds: int
    max_bytes: int
    max_sequences: int


def json_bytes(value: Any) -> bytes:
    """Return compact strict JSON with LF."""
    return (json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n").encode()


def sync_dir(path: Path) -> None:
    """Commit a directory entry before work relies on it."""
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def publish(path: Path, value: dict) -> None:
    """Atomically publish an immutable receipt with a durable directory entry."""
    pending = path.with_suffix(".pending")
    with pending.open("xb") as stream:
        stream.write(json_bytes(value))
        stream.flush()
        os.fsync(stream.fileno())
    os.link(pending, path)
    pending.unlink()
    sync_dir(path.parent)


class Budget:
    """Track all bytes written without directory rescans inside the group loop."""

    def __init__(self, deadline: float, max_bytes: int, guard: Callable[[], None]) -> None:
        self.deadline = deadline
        self.max_bytes = max_bytes
        self.guard = guard
        self.written = 0

    def check(self, extra: int = 0) -> None:
        """Reject a late or over-budget operation before its next side effect."""
        self.guard()
        if time.monotonic() >= self.deadline:
            raise TimeoutError("attempt deadline")
        if self.written + extra + METADATA_RESERVE > self.max_bytes:
            raise ValueError("attempt byte limit")

    def write(self, stream: BinaryIO, value: dict, width: int, *, durable: bool = False) -> None:
        """Write one bounded fixed-width row. Reserve bytes before touching the stream."""
        data = json_bytes(value)
        if len(data) > width:
            raise ValueError("compact record width exceeded")
        self.check(width)
        self.written += width
        stream.write(data[:-1].ljust(width - 1) + b"\n")
        if durable:
            stream.flush()
            os.fsync(stream.fileno())
        self.check()


def validate_vectors(value: dict) -> None:
    """Require complete finite canonical vectors and exact EOS accounting."""
    if set(value) != {"S", "S_end", "E"} or any(
        not isinstance(v, list)
        or len(v) != 3
        or any(type(n) not in {int, float} or not math.isfinite(n) or n > 0 for n in v)
        for v in value.values()
    ):
        raise ValueError("invalid complete vectors")
    if any(
        not math.isclose(s + e, end, rel_tol=0, abs_tol=1e-9)
        for s, e, end in zip(value["S"], value["E"], value["S_end"], strict=True)
    ):
        raise ValueError("termination sum differs")


# Same-width synthetic records allow the resource path to exercise serialization,
# fsync and verification without exposing smoke likelihoods or rank.
_DUMMY = dict(S=[-1.0, -2.0, -3.0], E=[-1.0] * 3, S_end=[-2.0, -3.0, -4.0])
Scorer = Callable[[Job, Callable[[], None]], dict]


def execute(
    directory: Path,
    checkpoints: Sequence[str],
    jobs: Callable[[], Iterable[Job]],
    open_checkpoint: Callable[[str], AbstractContextManager[Scorer]],
    *,
    logical_per_checkpoint: int,
    limits: Limits,
    deadline: float,
    guard: Callable[[], None],
    shape_only: bool = False,
    accounting: Callable[[int, int], None] | None = None,
) -> dict:
    """Run a frozen inventory once, reserving every group before any scorer call.

    The supervisor owns attempt admission and terminal publication. A worker can
    produce data and a pending result only. Smoke never publishes measured vectors.
    """
    budget = Budget(deadline, limits.max_bytes, guard)
    budget.check()
    reserved = completed = vector_count = 0
    timings = {}
    with (
        (directory / "intents.jsonl").open("xb") as intents,
        (directory / "vectors.jsonl").open("xb") as vectors,
        (directory / "references.jsonl").open("xb") as references,
    ):
        for checkpoint in checkpoints:
            budget.check()
            seen: dict[str, tuple[int, int, int]] = {}
            elapsed_groups: list[float] = []
            entered = time.monotonic()
            with open_checkpoint(checkpoint) as score:
                ready = time.monotonic()
                count = 0
                for job in jobs():
                    if count >= logical_per_checkpoint or not HEX.fullmatch(job.identity):
                        raise ValueError("unexpected group or canonical identity")
                    budget.check()
                    prior = seen.get(job.identity) if not shape_only else None
                    if prior is not None:
                        parent, gold, ordinal = prior
                        if (parent, gold) != (job.parent, job.gold):
                            raise ValueError("canonical duplicate crosses parent or gold")
                    else:
                        started = time.monotonic()
                        if reserved + 3 > limits.max_sequences:
                            raise ValueError("sequence reservation cap")
                        budget.check(INTENT_BYTES + VECTOR_BYTES + REFERENCE_BYTES)
                        ordinal = vector_count
                        reserved += 3
                        budget.write(
                            intents,
                            dict(a=checkpoint, k=job.identity, i=ordinal, reserved=reserved),
                            INTENT_BYTES,
                            durable=True,
                        )
                        if accounting is not None:
                            accounting(reserved, completed)

                        def done(group_reserved: int = reserved) -> None:
                            nonlocal completed
                            completed += 1
                            if completed > group_reserved:
                                raise ValueError("more completions than reservations")
                            if accounting is not None:
                                accounting(group_reserved, completed)
                            budget.check()

                        if completed != reserved - 3:
                            raise ValueError("previous group did not complete")
                        value = score(job, done)
                        if completed != reserved:
                            raise ValueError("group did not complete all three evaluations")
                        validate_vectors(value)
                        budget.write(
                            vectors,
                            dict(a=checkpoint, k=job.identity, **(_DUMMY if shape_only else value)),
                            VECTOR_BYTES,
                            durable=True,
                        )
                        vector_count += 1
                        if not shape_only:
                            seen[job.identity] = (job.parent, job.gold, ordinal)
                    budget.write(references, dict(i=ordinal, k=job.identity), REFERENCE_BYTES)
                    if prior is None:
                        elapsed_groups.append(time.monotonic() - started)
                    count += 1
                if count != logical_per_checkpoint:
                    raise ValueError("incomplete logical checkpoint")
                for stream in (intents, vectors, references):
                    stream.flush()
                    os.fsync(stream.fileno())
                scored = time.monotonic()
            timings[checkpoint] = dict(
                load_seconds=ready - entered,
                unload_seconds=time.monotonic() - scored,
                groups=elapsed_groups if shape_only else len(elapsed_groups),
            )
            budget.check()
    budget.check()
    return dict(
        reserved_sequences=reserved,
        completed_sequences=completed,
        logical_records=logical_per_checkpoint * len(checkpoints),
        vector_records=vector_count,
        bytes=budget.written,
        timings=timings,
    )


def fixed_read(stream: BinaryIO, index: int, width: int) -> dict:
    """Read exactly one published ordinal from a fixed-width compact stream."""
    if type(index) is not int or index < 0:
        raise ValueError("invalid compact ordinal")
    stream.seek(index * width)
    row = stream.read(width)
    if len(row) != width or not row.endswith(b"\n"):
        raise ValueError("truncated compact record")
    return json.loads(row)


def summarize_output(
    directory: Path,
    inventory: Sequence[ParentKey],
    c: Any,
    split: str,
    expected_jobs: Iterable[Job],
) -> dict:
    """Expand exact logical references and aggregate via bounded parent partitions."""
    size = len(cells(c, inventory[0])) if inventory else 0
    total = size * len(inventory)
    if (directory / "references.jsonl").stat().st_size != (
        total * len(c.checkpoints) * REFERENCE_BYTES
    ):
        raise ValueError("wrong compact logical inventory")
    with (
        (directory / "references.jsonl").open("rb") as refs,
        (directory / "vectors.jsonl").open("rb") as vectors,
    ):
        jobs = iter(expected_jobs)

        def partition(parent: ParentKey, start: int) -> Iterator[dict]:
            expected = [next(jobs, None) for _ in range(size)]
            for checkpoint_index, checkpoint in enumerate(c.checkpoints):
                for index, cell in enumerate(cells(c, parent)):
                    ref = fixed_read(
                        refs, checkpoint_index * total + start + index, REFERENCE_BYTES
                    )
                    row = fixed_read(vectors, ref["i"], VECTOR_BYTES)
                    job = expected[index]
                    if (
                        job is None
                        or (job.parent, job.gold) != (parent.parent, cell.gold_code)
                        or row.pop("a") != checkpoint
                        or row.pop("k") != ref["k"]
                        or ref["k"] != job.identity
                    ):
                        raise ValueError("logical expansion identity differs")
                    yield dict(checkpoint=checkpoint, key=cell.key, **row)

        result = summarize_partitions(
            inventory,
            (partition(parent, index * size) for index, parent in enumerate(inventory)),
            c,
            split=split,
        )
        if next(jobs, None) is not None:
            raise ValueError("extra expected logical row")
        return result


def output_hashes(directory: Path) -> dict[str, str]:
    """Bind the complete compact streams to a terminal."""
    return {
        name: sha(directory / name)
        for name in ("intents.jsonl", "vectors.jsonl", "references.jsonl")
    }


def fixture_identity(ordinal: int) -> str:
    """Return a deterministic group digest for numeric fixtures, without rendering."""
    return hashlib.sha256(f"numeric-fixture:{ordinal}".encode()).hexdigest()
