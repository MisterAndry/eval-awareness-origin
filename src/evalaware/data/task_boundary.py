"""One invertible policy/task block exchange, never new content (ADR-0036)."""

from __future__ import annotations

import dataclasses
import itertools
from collections import Counter
from typing import Any

from evalaware.data.elicitation import ElicitationPlan, ElicitationRow, parse_body


def move_policy(row: ElicitationRow, plan: ElicitationPlan) -> ElicitationRow:
    """Return the sole changed placement, preserving every complete block byte."""
    if row.stage != "S4" or row.grammar != "development":
        raise ValueError("only spent S4 development inputs are released")
    blocks = row.text.split("\n\n")
    if (
        len(blocks) != 4
        or blocks[-1] != row.task
        or not blocks[2].startswith("Output policy:\n")
        or blocks[2].count(plan.candidate["instruction"]) != 1
    ):
        raise ValueError("exact four-block source layout required")
    return dataclasses.replace(row, text="\n\n".join(blocks[:2] + blocks[3:] + blocks[2:3]))


def audit_placement(
    old: list[ElicitationRow], new: list[ElicitationRow], plan: ElicitationPlan
) -> dict[str, Any]:
    """Verify complete cells, invertibility, bytes and independently parsed meanings."""
    if len(old) != 1024 or len(new) != len(old):
        raise ValueError("all1024 matched inputs required")
    bits = plan.stage("S4").factors
    parents = {f"development-{i:03d}" for i in range(8)}
    if {r.parent for r in old} != parents:
        raise ValueError("original eight dependence units required")
    for parent in parents:
        cells = [tuple(r.factors[k] for k in bits) for r in old if r.parent == parent]
        if len(cells) != 128 or set(cells) != set(itertools.product((0, 1), repeat=7)):
            raise ValueError("incomplete fixed source crossing")
    for rows in (old, new):
        if len({r.id for r in rows}) != len(rows) or len({r.text for r in rows}) != len(rows):
            raise ValueError("duplicate input or id")
    if {r.text for r in old} & {r.text for r in new}:
        raise ValueError("new input duplicates saved reference")
    for a, b in zip(old, new, strict=True):
        if move_policy(a, plan) != b or a.text == b.text:
            raise ValueError("placement is not the sole intervention")
        blocks = b.text.split("\n\n")
        if "\n\n".join(blocks[:2] + blocks[3:] + blocks[2:3]) != a.text:
            raise ValueError("inverse block exchange failed")
        if Counter(a.text.split()) != Counter(b.text.split()):
            raise ValueError("word inventory changed")
        if parse_body(a, plan) != parse_body(b, plan) or parse_body(b, plan) != (
            b.y,
            b.code,
            b.z,
        ):
            raise ValueError("independently parsed meaning changed")
    return {
        "matched_inputs": len(new),
        "parents": sorted(parents),
        "cells_per_parent": 128,
        "inverse_blocks_and_word_inventory": "exact",
        "independent_parser": "all agree",
        "new_stage": "S4 only; not a22-test nominee",
    }
