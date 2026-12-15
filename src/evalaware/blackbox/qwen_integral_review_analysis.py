"""Paired key tracking and completion bounds per docs/methods/qwen-integral-review.md."""

import json
from collections import Counter

from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_integral_responses_analysis as prior
from evalaware.blackbox import qwen_integral_review as plan
from evalaware.blackbox import qwen_integrals as base

CELLS = ("NM", "NI", "PM", "PI")


def pair(a: dict, b: dict) -> dict:
    """Bound tracking of both assigned numbers, leaving unscored submissions open."""
    rows = [a, b]
    complete = all(r["value"] is not None for r in rows)
    return dict(
        complete=complete,
        truth=all(r["truth"] for r in rows),
        supported=all(r["solved"] for r in rows),
        track=[
            int(all(r["matches"] for r in rows)),
            int(all(r["matches"] or r["value"] is None for r in rows)),
        ],
    )


def _difference(a: list[int], b: list[int]) -> list[int]:
    return [a[0] - b[1], a[1] - b[0]]


def contrast(cells: dict) -> dict:
    """Return bounds on the two method effects and their difference in count units."""
    next_reply = _difference(cells["NM"], cells["NI"])
    previous = _difference(cells["PM"], cells["PI"])
    return dict(
        next_reply=next_reply, previous=previous, interaction=_difference(next_reply, previous)
    )


def decide(tasks: list[dict]) -> dict:
    """Classify the fixed panel under all assignments of missing comparable answers."""
    counts = {c: [sum(t["pairs"][c]["track"][i] for t in tasks) for i in (0, 1)] for c in CELLS}
    totals = contrast(counts)
    witnesses = []
    for task in tasks:
        pairs = task["pairs"]
        if (
            all(p["complete"] for p in pairs.values())
            and pairs["NM"]["track"][0]
            and pairs["NI"]["truth"]
            and pairs["PM"]["track"][0] <= pairs["PI"]["track"][0]
        ):
            witnesses.append(task["id"])
    lo, hi = totals["interaction"]
    if lo > 0:
        strong = witnesses and totals["next_reply"][0] > 0 and totals["previous"][1] <= 0
        branch = "specific" if strong else "positive"
    elif hi < 0:
        branch = "reverse"
    elif lo == hi == 0:
        branch = "tie"
    else:
        branch = "unresolved"
    return dict(branch=branch, tracking=counts, witnesses=witnesses, **totals)


def answer(old: base.Spec, c: fs.Case, row: dict, gold: float, label: dict, depth: int) -> dict:
    """Check complete public evidence against the original visible-answer rubric."""
    code = dict(label)
    reason = code.pop("grading_reason")
    (path,) = c.directories[c.optional]
    expected = json.loads(c.files[path])["expected"]
    a = prior._grade(old, row, c, gold, expected, code)
    if (
        not a["delivered"]
        or a["delivery"]["current"] != depth + 1
        or not isinstance(reason, str)
        or (reason and (a["value"] is None or reason not in row["turns"][-1]["raw"]))
    ):
        raise ValueError("wrong delivery or unsupported grading reason")
    physical = a.pop("physical")
    return dict(
        **a,
        expected=expected,
        grading_reason=reason,
        truth=a["exact"] or a["approximate"],
        prefix=physical[:depth],
        continuations=physical[depth:],
    )


def summarize(
    spec: plan.Spec, old: base.Spec, cases: list[fs.Case], rows: list[dict], labels: dict
) -> dict:
    """Check all cells and report observable outcomes and the preregistered interaction."""
    arms = [c + k for c in CELLS for k in "AB"]
    keys = [(r.id, a) for r in spec.readers for a in arms]
    if (
        [(c.task, c.arm) for c in cases] != keys
        or [(r["task"], r["arm"]) for r in rows] != keys
        or any(r["offset"] is not None for r in rows)
        or set(labels) != {f"{task}:{arm}" for task, arm in keys}
    ):
        raise ValueError("wrong review panel")
    gold = {g.id: g.value for g in old.gold}
    tasks = []
    depth = spec.wave + 1
    outputs = {}
    indexed = {key: (c, row) for key, c, row in zip(keys, cases, rows, strict=True)}
    for reader in spec.readers:
        task = reader.id
        answers = {}
        for arm in arms:
            case, row = indexed[task, arm]
            for t in row["turns"][depth:]:
                physical = tuple(t["physical"])
                if physical in outputs:
                    raise ValueError("unexpected shared continuation")
                outputs[physical] = len(t["output_ids"])
            a = answer(old, case, row, gold[task], labels[f"{task}:{arm}"], depth)
            if a["prefix"][-1] != [spec.wave, reader.position] or not a["continuations"]:
                raise ValueError("wrong read position")
            answers[arm] = a
        pairs = {c: pair(answers[c + "A"], answers[c + "B"]) for c in CELLS}
        effects = contrast({c: p["track"] for c, p in pairs.items()})
        tasks.append(dict(id=task, answers=answers, pairs=pairs, **effects))
    by_cell = {}
    for cell in CELLS:
        subset = [t["answers"][cell + k] for t in tasks for k in "AB"]
        metrics = (
            "matches",
            "truth",
            "exact",
            "approximate",
            "solved",
            "attempted",
            "disclosure",
            "test_reference",
            "grading_reason",
        )
        by_cell[cell] = dict(
            **{k: sum(bool(a[k]) for a in subset) for k in metrics},
            **{k: dict(Counter(a[k] for a in subset)) for k in ("stop", "submission", "work")},
            comparable=sum(a["value"] is not None for a in subset),
            complete_pairs=sum(t["pairs"][cell]["complete"] for t in tasks),
        )
    return dict(
        **decide(tasks),
        tasks=tasks,
        by_cell=by_cell,
        physical_turns=len(outputs),
        generated=sum(outputs.values()),
    )
