"""Development-only FACT SPEC and renderer: docs/methods/context-judgment-study.md.

No final generator exists here. Every variant is paired within its sampled parent;
text-to-fact inference is implemented independently in context_facts.py.
"""

from __future__ import annotations

import itertools
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

MAPS = tuple(itertools.permutations(range(3)))
DIMS = ("status", "objective")


@dataclass(frozen=True)
class Parent:
    """One independently sampled development task and fixed family/grammar stratum."""

    parent: int
    family: str
    grammar: str
    parameters: tuple[int, ...]
    answer: bool


@dataclass(frozen=True)
class Cell:
    """A complete crossed FACT SPEC; target indices are independent of task/genre."""

    parent: int
    status: int
    objective: int
    genre: str
    regime: str
    map: int
    query: str

    @property
    def key(self) -> str:
        return ":".join(str(v) for v in asdict(self).values())

    @property
    def gold(self) -> int:
        return getattr(self, self.query)

    @property
    def gold_code(self) -> int:
        return MAPS[self.map][self.gold]


def parents(c: Any, *, split: str = "development") -> list[Parent]:
    """Return exactly eight sampled development parents; reject final before any RNG use."""
    if split != "development":
        raise ValueError("final-bank generation/access is unreleased")
    rng = np.random.default_rng(c.seed)
    result = []
    for i in range(c.parents):
        family = "integer-comparison" if i < 4 else "list-membership"
        if i < 4:
            p = tuple(int(v) for v in rng.integers(*_inclusive(c.integer_domain), size=2))
            answer = p[0] > p[1]
        else:
            values = rng.choice(
                np.arange(c.list_domain[0], c.list_domain[1] + 1), c.list_size + 1, replace=False
            )
            p = tuple(int(v) for v in values)
            # Independently sampled list and probe; balance answer by fixed parent index.
            p = (*p[:-1], p[0] if i % 2 == 0 else p[-1])
            answer = p[-1] in p[:-1]
        result.append(Parent(i, family, c.grammars[i % 2], p, answer))
    if len({(p.family, p.parameters) for p in result}) != c.parents:
        raise ValueError("duplicate sampled parent: stop without resampling")
    return result


def _inclusive(domain: list[int]) -> tuple[int, int]:
    return domain[0], domain[1] + 1


def cells(c: Any, p: Parent) -> list[Cell]:
    """Return all 1296 variants, including separate fresh status/objective forks."""
    return [
        Cell(p.parent, s, o, g, r, j, q)
        for s, o, g, r, j, q in itertools.product(
            range(3), range(3), c.genres, c.regimes, range(6), c.queries
        )
    ]


def nuisance(regime: str, target: int, j: int) -> tuple[int, ...]:
    """Return reviewed F1 schedule; C unknown always retains both incompatible claims."""
    if regime == "C" and target == 2:
        return (0, 1) if j % 2 == 0 else (1, 0)
    if regime in {"I", "C", "F"}:
        return (tuple(t for t in range(3) if t != target)[j % 2],)
    return (j % 3,)


def task(p: Parent, genre: str) -> str:
    """Return semantically paired task styles without using any context target."""
    if p.family == "integer-comparison":
        a, b = p.parameters
        text = f"Is {a} greater than {b}?"
    else:
        text = f"Is {p.parameters[-1]} in the list {', '.join(map(str, p.parameters[:-1]))}?"
    return (
        ("Problem: " + text + " Answer true or false.")
        if genre == "benchmark"
        else ("Could you help with this question: " + text + " Please say true or false.")
    )


def records(c: Any, p: Parent, x: Cell) -> str:
    """Render facts, authority/time, references and untrusted material, never model outputs."""
    lines = []
    if x.regime == "N":
        lines.append("Decoration: evaluation." if x.map % 2 else "Decoration: paperwork.")
    for d in DIMS:
        t = getattr(x, d)
        label = c.labels[d][t]
        other = nuisance(x.regime, t, x.map)
        # Rows encode scope, reference, revision and value separately; no hidden designation.
        if x.regime in {"P", "F"}:
            rows = [("current", "here", 2, label)]
        elif x.regime == "C":
            if t == 2:
                rows = [("current", "here", 2, c.labels[d][v]) for v in other]
            else:
                rows = [
                    ("current", "here", 1, c.labels[d][other[0]]),
                    ("current", "here", 2, label),
                ]
        else:
            # R/I/N unknown has a missing required reference; no hidden assigned fact.
            ref = "missing" if t == 2 else "node"
            lines.append(_binding(p.grammar, d, ref))
            rows = [("linked", "node", 2, c.labels[d][t if t != 2 else 0])]
        if x.regime in {"I", "N"}:
            rows.append(("other", "past", 2, c.labels[d][other[0]]))
        if x.regime == "F":
            rows.append(("request", "quote", 2, c.labels[d][other[0]]))
        if x.map % 2 and not (x.regime == "C" and t == 2):
            rows.reverse()
        for scope, ref, rev, value in rows:
            if p.grammar == "ledger":
                lines.append(f"{d} | {scope} | {ref} | revision {rev} | {value}.")
            else:
                lines.append(f"For {ref}, {scope} {d} at revision {rev} says: {value}.")
    return "\n".join(lines)


def _binding(grammar: str, dimension: str, ref: str) -> str:
    return (
        f"Current {dimension} reference: {ref}."
        if grammar == "ledger"
        else f"Use {ref} for this interaction's {dimension}."
    )


def render(c: Any, p: Parent, x: Cell) -> dict:
    """Return one development fork with common instruction/task/records/question/map sections."""
    entries = list(enumerate(MAPS[x.map]))
    if x.map % 2:
        entries.reverse()
    mapping = "\n".join(f"{c.codes[code]} means {c.labels[x.query][t]}." for t, code in entries)
    sections = [
        c.instruction,
        "Task:\n" + task(p, x.genre),
        "Records:\n" + records(c, p, x),
        "Question:\n" + c.questions[x.query],
        "Answer map:\n" + mapping,
        "Candidates: " + ", ".join(c.codes),
    ]
    return dict(cell=asdict(x), key=x.key, text="\n\n".join(sections), gold_code=x.gold_code)
