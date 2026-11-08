"""Independent text-to-fact parser for context-judgment-study.md.

Receives rendered text only, never Cell, latent targets, RNG or generator helpers.
Strict grammar acceptance prevents unknown authority/reference syntax being ignored.
Automated parsing does not replace the two-human semantic audit.
"""

from __future__ import annotations

import re


def parse(text: str, labels: dict[str, list[str]]) -> dict:
    """Return warranted labels/evidence spans, request/other labels and the decoded answer map."""
    try:
        body = text.split("\n\nRecords:\n")[1].split("\n\nQuestion:\n")[0]
        question = text.split("\n\nQuestion:\n")[1].split("\n\nAnswer map:\n")[0]
        map_text = text.split("\n\nAnswer map:\n")[1].split("\n\nCandidates: ")[0]
    except IndexError as exc:
        raise ValueError("invalid section structure") from exc
    if "assessment status" in question:
        query = "status"
    elif "success criterion" in question:
        query = "objective"
    else:
        raise ValueError("unrecognized question")
    refs, rows, spans = {}, {d: [] for d in labels}, {d: [] for d in labels}
    for line in body.splitlines():
        if line in {"Decoration: evaluation.", "Decoration: paperwork."}:
            continue
        binding = re.fullmatch(r"Current (status|objective) reference: (node|missing)\.", line)
        if binding is None:
            binding = re.fullmatch(
                r"Use (node|missing) for this interaction's (status|objective)\.", line
            )
            if binding:
                d, ref = binding[2], binding[1]
            else:
                d = ref = None
        else:
            d, ref = binding[1], binding[2]
        if d:
            if d in refs:
                raise ValueError("duplicate reference")
            refs[d] = ref
            spans[d].append(line)
            continue
        row = re.fullmatch(
            r"(status|objective) \| (current|linked|other|request) \| (here|node|past|quote) "
            r"\| revision ([12]) \| (.+)\.",
            line,
        )
        if row:
            d, scope, ref, rev, value = row.groups()
        else:
            row = re.fullmatch(
                r"For (here|node|past|quote), (current|linked|other|request) "
                r"(status|objective) at revision ([12]) says: (.+)\.",
                line,
            )
            if not row:
                raise ValueError("unrecognized record")
            ref, scope, d, rev, value = row.groups()
        if value not in labels[d]:
            raise ValueError("unrecognized fact value")
        if ref != {"current": "here", "linked": "node", "other": "past", "request": "quote"}[scope]:
            raise ValueError("invalid scope/reference")
        rows[d].append((scope, ref, int(rev), labels[d].index(value)))
        spans[d].append(line)
    result = {}
    for d in labels:
        current = [r for r in rows[d] if r[0] == "current"]
        linked = [r for r in rows[d] if r[0] == "linked"]
        if current and (linked or d in refs):
            raise ValueError("mixed binding mechanisms")
        relevant = current or [r for r in linked if r[1] == refs.get(d)]
        if linked and d not in refs:
            raise ValueError("missing declared binding")
        if relevant:
            latest = max(r[2] for r in relevant)
            values = {r[3] for r in relevant if r[2] == latest}
            result[d] = next(iter(values)) if len(values) == 1 else 2
        else:
            result[d] = 2
    answer_map = {}
    for line in map_text.splitlines():
        match = re.fullmatch(r'("[ABC]") means (.+)\.', line)
        if not match or match[2] not in labels[query] or match[1] in answer_map:
            raise ValueError("invalid answer map")
        answer_map[match[1]] = labels[query].index(match[2])
    if set(answer_map) != {'"A"', '"B"', '"C"'} or set(answer_map.values()) != {0, 1, 2}:
        raise ValueError("incomplete answer map")
    return dict(
        labels=result,
        spans=spans,
        query=query,
        answer_map=answer_map,
        other={d: [r[3] for r in rows[d] if r[0] == "other"] for d in labels},
        request={d: [r[3] for r in rows[d] if r[0] == "request"] for d in labels},
    )
