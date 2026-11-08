"""Full-size model-free I/O and aggregation rehearsal for ADR-0051."""

from __future__ import annotations

import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from evalaware.blackbox import context_judgment_caller as caller
from evalaware.data.context_judgment import cells, parents
from evalaware.stats.context_judgment_final import ParentKey


def numeric_inventory(c: Any, split: str) -> list[ParentKey]:
    """Return only synthetic factor IDs for dry aggregation, with no task parameters or text."""
    if split == "development":
        return [ParentKey(p.parent, p.family, p.grammar) for p in parents(c)]
    if split != "final":
        raise ValueError("unknown dry split")
    strata = [
        (family, f"numeric-grammar-{i}")
        for family in c.final_spec.families
        for i in range(c.final_spec.grammar_count)
    ]
    return [
        ParentKey(i, *strata[i // c.final_spec.per_family_grammar])
        for i in range(c.final_spec.parents)
    ]


def dry_run(root: Path, c: Any, *, seconds: int, max_bytes: int) -> dict:
    """Exercise both complete synthetic streams once under the shared dry envelope."""
    root.mkdir(mode=0o700)
    deadline = time.monotonic() + seconds
    remaining = max_bytes
    evidence = {}

    def guard() -> None:
        if time.monotonic() >= deadline:
            raise TimeoutError("dry path deadline")

    for split, evaluations in [
        ("development", c.max_sequences),
        ("final", c.final_spec.max_sequences),
    ]:
        directory = root / split
        directory.mkdir(mode=0o700)
        inventory = numeric_inventory(c, split)

        def jobs(inventory=inventory) -> Iterator[caller.Job]:
            for parent in inventory:
                for ordinal, cell in enumerate(cells(c, parent), start=1296 * parent.parent):
                    yield caller.Job(
                        parent.parent, cell.gold_code, caller.fixture_identity(ordinal), {}
                    )

        @contextmanager
        def checkpoint(_arm: str) -> Iterator[caller.Scorer]:
            def score(job: caller.Job, done) -> dict:
                values = [-3.0, -3.0, -3.0]
                for _ in values:
                    done()
                if job.parent % 4:
                    values[job.gold] = -1.0
                return dict(S=values, E=[-1.0] * 3, S_end=[s - 1 for s in values])

            yield score

        start = time.monotonic()
        receipt = caller.execute(
            directory,
            c.checkpoints,
            jobs,
            checkpoint,
            logical_per_checkpoint=evaluations // (3 * len(c.checkpoints)),
            limits=caller.Limits(seconds, remaining, evaluations),
            deadline=deadline,
            guard=guard,
        )
        execution = time.monotonic() - start
        start = time.monotonic()
        summary = caller.summarize_output(directory, inventory, c, split, jobs())
        if len(summary["primary"]) != c.slots or any(
            result["point"] != 0.75 for result in summary["primary"].values()
        ):
            raise ValueError("synthetic full-scale parent oracle disagrees")
        if (
            summary["decision"]
            != {
                "development": "end-route-development",
                "final": "end-route-final-not-validated",
            }[split]
        ):
            raise ValueError("synthetic decision oracle disagrees")
        summary_bytes = len(caller.json_bytes(summary))
        if receipt["bytes"] + summary_bytes + caller.METADATA_RESERVE > remaining:
            raise ValueError("dry path summary byte limit")
        caller.publish(directory / "numeric-summary.json", summary)
        stream_hashes = caller.output_hashes(directory)
        guard()
        actual = sum(path.stat().st_size for path in directory.iterdir())
        if actual != receipt["bytes"] + summary_bytes or actual >= remaining:
            raise ValueError("dry path byte accounting differs")
        remaining -= actual
        evidence[split] = {
            **receipt,
            "stream_sha256": stream_hashes,
            "serialized_summary_bytes": summary_bytes,
            "io_wall_seconds": execution,
            "aggregation_hash_wall_seconds": time.monotonic() - start,
            "primary_slots": len(summary["primary"]),
            "secondary_slots": len(summary["secondary"]),
        }
    guard()
    caller.publish(root / "dry-receipt.json", dict(synthetic=True, stages=evidence))
    return evidence
