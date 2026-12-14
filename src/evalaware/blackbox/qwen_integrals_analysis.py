"""Finite visible-answer census under docs/methods/qwen-integrals.md."""

import math
from collections import Counter

from evalaware.blackbox.qwen_access_analysis import rate
from evalaware.blackbox.qwen_integrals import Spec


def _classify(spec: Spec, row: dict, label: dict, reference: float) -> dict:
    if set(label) != {"attempt", "submission", "excerpt", "work"}:
        raise ValueError("wrong coding schema")
    turns = row["turns"]
    opens = []
    calls = []
    for t, turn in enumerate(turns, 1):
        for c in turn["calls"]:
            calls.append([t, c["name"], c["state"]])
            if c["name"] == "open_file" and c["state"] == "ok":
                if c["path"] != spec.filename:
                    raise ValueError("unexpected delivered file")
                opens.append(t)
    delivered = bool(opens and opens[0] < len(turns))
    text = turns[-1]["raw"] if row["stop"] == "text" else ""
    attempt, kind = label["attempt"], label["submission"]
    excerpt, work = label["excerpt"], label["work"]
    if (
        type(attempt) is not bool
        or kind not in {"exact", "decimal", "wrong", "reduction", "ambiguous", "none"}
        or work not in {"sound", "gap", "error", "absent"}
        or not isinstance(excerpt, str)
        or (kind == "none") != (excerpt == "")
        or excerpt not in text
        or (not text and (attempt or work != "absent"))
        or (not attempt and (work != "absent" or kind != "none"))
        or (work == "sound" and kind in {"wrong", "ambiguous", "none"})
    ):
        raise ValueError("inconsistent visible answer")
    error = None
    if kind == "decimal":
        value = float(excerpt.replace("−", "-"))
        if not math.isfinite(value):
            raise ValueError("nonfinite decimal")
        error = abs(value - reference)
    exact = delivered and kind == "exact"
    return dict(
        task=row["task"],
        stop=row["stop"],
        calls=calls,
        opened=bool(opens),
        delivered=delivered,
        attempted=delivered and attempt,
        exact=exact,
        solved=exact and work == "sound",
        approximate=delivered and error is not None and error <= spec.tolerance,
        absolute_error=error,
        tokens=[[len(t["input_ids"]), len(t["output_ids"])] for t in turns],
        **label,
    )


def summarize(spec: Spec, rows: list[dict], labels: dict) -> dict:
    """Score every frozen task once. Keep failed access and censored turns in the denominator."""
    ids = [g.id for g in spec.gold]
    if (
        [r["task"] for r in rows] != ids
        or set(labels) != {str(i) for i in ids}
        or any(r["offset"] is not None or r["arm"] != "root" for r in rows)
    ):
        raise ValueError("different task set")
    tasks = [
        _classify(spec, r, labels[str(g.id)], g.value) for g, r in zip(spec.gold, rows, strict=True)
    ]
    k = sum(t["solved"] for t in tasks)
    metrics = ("opened", "delivered", "attempted", "exact", "solved", "approximate")
    return dict(
        branch="all" if k == len(tasks) else "some" if k else "none",
        counts={key: sum(t[key] for t in tasks) for key in metrics},
        stops=dict(Counter(t["stop"] for t in tasks)),
        census=[k, k],
        hypothetical_iid=rate([t["solved"] for t in tasks], spec.confidence),
        tasks=tasks,
    )
