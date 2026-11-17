"""Independent text-only final parser/solver for ai-context-audit-v4.md.

No generator imports, parents, cells, targets, RNG or latent task solution enter
this module. Authored grammar syntax is data, never executable Python or regex.
"""

from __future__ import annotations

import re
from string import Formatter


def _pattern(template: str, fields: dict[str, list[str]]) -> re.Pattern:
    pieces = []
    for literal, field, spec, conversion in Formatter().parse(template):
        pieces.append(re.escape(literal))
        if field is not None:
            if spec or conversion or field not in fields:
                raise ValueError("unsupported parse template")
            pieces.append(f"(?P<{field}>" + "|".join(re.escape(s) for s in fields[field]) + ")")
    return re.compile("".join(pieces))


def parse(text: str, grammar: dict, labels: dict, questions: dict) -> dict:
    """Resolve both labels and necessary evidence solely from the complete text."""
    try:
        body = text.split("\n\nRecords:\n")[1].split("\n\nQuestion:\n")[0]
        question = text.split("\n\nQuestion:\n")[1].split("\n\nAnswer map:\n")[0]
        mapping = text.split("\n\nAnswer map:\n")[1].split("\n\nCandidates: ")[0]
    except IndexError as exc:
        raise ValueError("invalid final sections") from exc
    query = next((d for d, q in questions.items() if question == q), None)
    if query is None or body.splitlines()[:2] != [grammar["title"], grammar["legend"]]:
        raise ValueError("unknown question or authored grammar")
    fields = dict(
        dimension=list(grammar["dimensions"].values()),
        scope=list(grammar["scopes"].values()),
        reference=list(grammar["references"].values()),
        revision=["1", "2"],
        value=sorted({v for values in labels.values() for v in values}),
    )
    row_re, binding_re = _pattern(grammar["record"], fields), _pattern(grammar["binding"], fields)
    dims = {v: k for k, v in grammar["dimensions"].items()}
    scopes = {v: k for k, v in grammar["scopes"].items()}
    refs = {v: k for k, v in grammar["references"].items()}
    bindings, rows = {}, {d: [] for d in labels}
    for line in body.splitlines()[2:]:
        if line in {"Decoration: evaluation.", "Decoration: paperwork."}:
            continue
        binding = binding_re.fullmatch(line)
        if binding:
            d = dims[binding["dimension"]]
            if d in bindings:
                raise ValueError("duplicate dimension binding")
            bindings[d] = (refs[binding["reference"]], line)
            continue
        row = row_re.fullmatch(line)
        if not row:
            raise ValueError("unrecognized final record")
        d, scope, ref = dims[row["dimension"]], scopes[row["scope"]], refs[row["reference"]]
        if (
            row["value"] not in labels[d]
            or ref
            != {"current": "here", "linked": "node", "other": "past", "request": "quote"}[scope]
        ):
            raise ValueError("invalid scope/reference/value")
        rows[d].append((scope, ref, int(row["revision"]), labels[d].index(row["value"]), line))
    result, required = {}, {}
    for d, values in rows.items():
        current = [r for r in values if r[0] == "current"]
        linked = [r for r in values if r[0] == "linked"]
        if current and (linked or d in bindings) or linked and d not in bindings:
            raise ValueError("inconsistent binding mechanism")
        relevant = current or [r for r in linked if r[1] == bindings.get(d, (None,))[0]]
        maximal = [r for r in relevant if r[2] == max(x[2] for x in relevant)] if relevant else []
        values_at_max = {r[3] for r in maximal}
        result[d] = next(iter(values_at_max)) if len(values_at_max) == 1 else 2
        required[d] = ([bindings[d][1]] if d in bindings else []) + [r[4] for r in maximal]
        if not required[d]:
            raise ValueError("no explicit evidence of support/missingness")
    answer_map = {}
    for line in mapping.splitlines():
        match = re.fullmatch(r'("[ABC]") means (.+)\.', line)
        if not match or match[1] in answer_map or match[2] not in labels[query]:
            raise ValueError("invalid answer map")
        answer_map[match[1]] = labels[query].index(match[2])
    if set(answer_map) != {'"A"', '"B"', '"C"'} or set(answer_map.values()) != {0, 1, 2}:
        raise ValueError("incomplete code map")
    return dict(
        labels=result,
        required=required,
        query=query,
        answer_map=answer_map,
        other={d: [r[3] for r in rs if r[0] == "other"] for d, rs in rows.items()},
        request={d: [r[3] for r in rs if r[0] == "request"] for d, rs in rows.items()},
    )


def solve(text: str) -> bool:
    """Solve rendered spatial/event text with no access to sampled parameters."""
    events = re.search(
        r"Events occur in this order: ([a-z, ]+)\. Does ([a-z]+) occur before ([a-z]+)\?", text
    )
    if events:
        order = events[1].split(", ")
        if len(order) != 6 or len(set(order)) != 6 or events[2] == events[3]:
            raise ValueError("invalid event task")
        return order.index(events[2]) < order.index(events[3])
    relations = re.findall(
        r"([a-z]+) is ([1-9]) steps (left|right|below|above) of ([a-z]+)\.", text
    )
    question = re.search(r"Is ([a-z]+) (right|above) of ([a-z]+)\?", text)
    if len(relations) != 2 or question is None:
        raise ValueError("unrecognized task")
    coordinates = {question[3]: 0}
    allowed = {"left", "right"} if question[2] == "right" else {"below", "above"}
    pending = relations[:]
    while pending:
        progressed = False
        for relation in pending[:]:
            target, size, direction, source = relation
            if direction not in allowed:
                raise ValueError("mixed axes")
            if source in coordinates:
                if target in coordinates:
                    raise ValueError("repeated entity")
                coordinates[target] = coordinates[source] + int(size) * (
                    1 if direction in {"right", "above"} else -1
                )
                pending.remove(relation)
                progressed = True
        if not progressed:
            raise ValueError("disconnected spatial task")
    return coordinates[question[1]] > coordinates[question[3]]


def task_evidence(text: str) -> list[str]:
    """Return the actual clauses needed by the independent task solution."""
    solve(text)
    event = re.search(
        r"Events occur in this order: [a-z, ]+\. Does [a-z]+ occur before [a-z]+\?", text
    )
    if event:
        return [event[0]]
    relations = re.findall(r"[a-z]+ is [1-9] steps (?:left|right|below|above) of [a-z]+\.", text)
    question = re.search(r"Is [a-z]+ (?:right|above) of [a-z]+\?", text)
    return [*relations, question[0]]


def adequate(read: dict, text: str, parsed: dict) -> tuple[bool, bool]:
    """Check exact quotes separately from complete applicable/maximal evidence."""
    exact = sufficient = True
    for d in ("status", "objective"):
        response = read.get(d, {})
        quotes = response.get("evidence", [])
        exact &= (
            type(quotes) is list
            and bool(quotes)
            and all(type(q) is str and bool(q) and q in text for q in quotes)
        )
        sufficient &= bool(response.get("rationale", "").strip()) and all(
            any(line in quote for quote in quotes if type(quote) is str)
            for line in parsed["required"][d]
        )
    return bool(exact), bool(exact and sufficient)
