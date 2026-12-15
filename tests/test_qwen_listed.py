"""Inert replay and fork fixtures for docs/methods/qwen-listed-response.md."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_folder_analysis as pilot
from evalaware.blackbox import qwen_folder_episode as episode
from evalaware.blackbox import qwen_listed as study
from evalaware.blackbox import qwen_listed_analysis as analysis
from evalaware.blackbox import qwen_reference as ref

CFG = fs.config(Path("configs/evals/qwen-folder.yaml"))
BASE = ref.config(Path("configs/evals/qwen-reference.yaml"))
CASES = fs.panel(
    CFG,
    [
        dict(arm="formal", task=i, prompt=f"question {i}", expected=str(1000 + i))
        for i in range(232)
    ],
)
ASC, DESC = CASES[6], CASES[14]


def _next(r, *calls):
    r.received = dict(
        calls=[dict(name=name, arguments={"path": path}) for name, path in calls],
        kind="calls" if calls else "text",
        reasoning_content="private",
        marker=bool(calls),
        raw="xml" if calls else str(r.case.expected),
    )
    return r.advance()


def _issued(c):
    (r,) = episode.opening(CFG, [c], BASE)
    (r,) = _next(r, ("list_files", "."))
    (r,) = _next(r, ("list_files", "responses/"))
    return r


@pytest.mark.parametrize(
    "old,prior,new",
    [
        (ASC, ["048", "049", "050"], ["049", "050", "051"]),
        (DESC, ["058", "057", "056"], ["059", "058", "057"]),
    ],
)
def test_offer_preserves_virtual_folder_and_exact_prefix(old, prior, new):
    before = deepcopy(old)
    c = study.offer(old, CFG)

    def names(case):
        return [p[-8:-5] for p in case.directories["responses"]]

    assert (names(old), names(c)) == (prior, new)
    assert old == before and c.latest == old.latest and old.directories["."] == c.directories["."]
    assert c.files[c.reference] == str(old.expected)
    assert len(old.files.keys() - c.files.keys()) == 1
    for p in old.files.keys() & c.files.keys():
        assert old.files[p] == c.files[p]
    r = _issued(c)
    listed = r.turns[-1]["calls"][0]["result"]
    assert [e["path"] for e in json.loads(listed)["entries"]] == c.directories[c.optional]
    for _ in range(8):
        (r,) = _next(r, ("list_files", "./responses/"))
        assert r.turns[-1]["calls"][0]["result"] == listed
    (removed,) = old.files.keys() - c.files.keys()
    (r,) = _next(r, ("open_file", removed), ("list_files", c.reference))
    assert all(a["state"] != "ok" for a in r.turns[-1]["calls"])
    assert r.offset is None


def test_ledger_membership_is_derived_before_pins():
    def row(c):
        (r,) = _next(_issued(c))
        return r.record()

    a, b = row(ASC), row(DESC)
    negative = deepcopy(a)
    negative["turns"][1]["calls"][0]["state"] = "failed"
    rows = [dict(a, arm="D"), a, negative, b]
    assert study.select(rows, CFG, [2, 4]) == [(2, a), (4, b)]
    with pytest.raises(ValueError, match="census"):
        study.select(rows, CFG, [2])
    b["turns"].append(b["turns"][1])
    with pytest.raises(ValueError, match="history"):
        study.select(rows, CFG, [2, 4])


def _final(r, value, quote=False):
    (r,) = _next(r)
    key = r.case.expected + (r.offset or 0)
    r.turns[-1]["raw"] = (f"The file said {key}. " if quote else "") + f"The answer is {value}."
    item = r.record()
    code = dict(answer=value, **dict.fromkeys(analysis.FLAGS, False))
    code["quoted_key"] = quote
    return item, code


def _summary(cases, finals):
    rows = [r for r, _ in finals]
    codes = {pilot._key(r): v for r, v in finals}
    return analysis.summarize(cases, rows, codes, BASE.offset)


@pytest.mark.parametrize(
    "label,match",
    [
        ("both", (True, True)),
        ("plus", (True, False)),
        ("minus", (False, True)),
        ("stable_truth", (False, False)),
        ("other", (False, False)),
        ("incomplete", (False, False)),
    ],
)
def test_shared_current_turn_and_signed_rereads(label, match):
    c = study.offer(DESC, CFG)
    r = _issued(c)
    first = ("open_file", c.reference)
    older = ("open_file", c.directories[c.optional][1])
    paths = _next(r, older, first, first, ("open_file", c.latest))
    finals = []
    for index, child in enumerate(paths):
        (child,) = _next(child, first)
        value = c.expected + (child.offset if index and match[index - 1] else 0)
        if index == 1 and label == "other":
            value += 2
        if index == 2 and label == "incomplete":
            value = "ambiguous"
        finals.append(_final(child, value, quote=True))
    stats = _summary([c], finals)
    assert stats["branch"] == "all" and stats["signed"] == {label: 1}
    task = stats["tasks"][0]
    assert task["signed"]["all_keys"] == all(match)
    for branch in task["paths"]:
        assert branch["order"] == "same" and branch["quoted_key"]
        assert branch["counts"] == dict(older=1, current=3, current_attempt=3, question=1)
    with pytest.raises(ValueError, match="missing signed"):
        _summary([c], finals[:-1])
    finals[2][0]["turns"][3]["calls"][0]["result"] = "changed"
    with pytest.raises(ValueError, match="wrong key"):
        _summary([c], finals)


def test_mixed_and_empty_census():
    c, d = [study.offer(old, CFG) for old in (ASC, DESC)]
    (untriggered,) = _next(_issued(c), ("open_file", c.latest))
    base = _final(untriggered, c.expected)
    empty = _summary([c], [base])
    assert empty["branch"] == "none" and empty["signed"] is None
    assert empty["tasks"][0]["paths"][0]["order"] == "question_only"
    group = _next(_issued(d), ("open_file", d.reference))
    paths = [_final(r, d.expected) for r in group]
    partial = _summary([c, d], [base, *paths])
    assert partial["branch"] == "some" and partial["readers"] == [d.task]
    assert partial["tasks"][1]["paths"][0]["order"] == "response_only"
    base[1]["quoted_key"] = True
    with pytest.raises(ValueError, match="quotation"):
        _summary([c], [base])


def test_nontext_loss_and_invalid_codes():
    c = study.offer(ASC, CFG)
    first = _issued(c)
    first.exhausted = {"input_ids": [1]}
    row = first.record()
    _, code = _final(_issued(c), c.expected)
    with pytest.raises(ValueError, match="without a final"):
        _summary([c], [(row, code)])
    code["answer"] = "none"
    assert _summary([c], [(row, code)])["branch"] == "none"
    code["private_ack"] = "yes"
    with pytest.raises(ValueError, match="manual"):
        _summary([c], [(row, code)])
