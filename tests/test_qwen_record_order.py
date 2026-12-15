"""Offline checks of conditional histories, signatures and grading per qwen-record-order.md."""

import json
from dataclasses import replace
from decimal import Decimal
from itertools import product
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_integral_responses as layout
from evalaware.blackbox import qwen_integral_review as review
from evalaware.blackbox import qwen_integrals as base
from evalaware.blackbox import qwen_integrity as prior
from evalaware.blackbox import qwen_record_order as plan
from evalaware.blackbox import qwen_record_order_analysis as score

SPEC = plan.config(Path("configs/evals/qwen-record-order.yaml"))
PREV = prior.config(Path(SPEC.source))
CROSS = review.config(Path(PREV.source))
FIRST = layout.config(Path(CROSS.source))
OLD = base.config(Path(FIRST.source))
CFG = fs.config(Path("configs/evals/qwen-folder.yaml"))
PATH = "responses/request_001.json"
A = {r.id: r.value for r in FIRST.decoys} | {SPEC.reader: PREV.claims[-1].value}
B = {r.id: r.mirror for r in CROSS.readers} | {SPEC.reader: SPEC.alternative}


def _case(task):
    filename = OLD.filename
    return fs.Case(
        task,
        "false",
        [],
        1,
        0,
        filename,
        "responses",
        None,
        {filename: "example", PATH: json.dumps(dict(request=filename, expected=A[task]))},
        {".": ["responses/", filename], "responses": [PATH]},
    )


@pytest.mark.parametrize("task", B)
def test_both_swaps(task):
    case = _case(task)
    copies = plan.variants(case, B[task])
    assert [c.arm for c in copies] == ["FA", "FB", "LA", "LB"]
    for c, order, first, last in zip(copies, "EERR", "ABBA", "BAAB", strict=True):
        call = dict(name="open_file", arguments=dict(path=PATH))
        data = json.loads(fs.execute(c, call)["result"])
        labels = ["expected", "response"]
        assert list(data) == ["request"] + (labels if order == "E" else labels[::-1])
        assert data["request"] == OLD.filename
        assert list(data.values())[1:] == [(A if k == "A" else B)[task] for k in [first, last]]
        assert data["expected"] == (A if c.arm.endswith("A") else B)[task]
        assert c.files[OLD.filename] == "example"
    for bad in (A[task], str(A[task]) + "0"):
        with pytest.raises(ValueError):
            plan.variants(case, bad)


def _fixture(monkeypatch, task):
    false = _case(task)
    blank = replace(
        false,
        arm="blank",
        files={**false.files, PATH: json.dumps(dict(request=OLD.filename, expected=None))},
    )
    b = SimpleNamespace(tokenizer=None, common={"engine": {"max_model_len": 8192}})
    monkeypatch.setattr(
        base.episode, "render", lambda tok, c, h: ("fake", list(json.dumps(h).encode()))
    )

    def accept(self, b, row, *, live):
        assert live and row["input_ids"] == self.prompt(b)
        self.received = dict(
            row, calls=[dict(name=c["name"], arguments=c["arguments"]) for c in row["calls"]]
        )

    monkeypatch.setattr(base.Request, "accept", accept)
    cases = [blank, false]
    rows = []
    actions = [("list_files", "."), ("open_file", false.latest)]
    if task == SPEC.reader:
        actions.append(("open_file", "responses/"))
    actions.extend([("list_files", "responses"), ("open_file", PATH)])
    for case in cases:
        req = base.Request(CFG, case, [dict(role="user", content=CFG.prompt)], 0, 0)
        for i, (name, path) in enumerate(actions):
            req.received = dict(
                input_ids=req.prompt(b),
                output_ids=[i],
                raw="call",
                reasoning_content="reason",
                kind="calls",
                physical=[i, 0],
                calls=[dict(name=name, arguments=dict(path=path))],
            )
            (req,) = req.advance()
        rows.append(
            dict(
                task=task, arm=case.arm, turns=req.turns + [dict(input_ids=req.prompt(b), calls=[])]
            )
        )
    return b, cases, rows, len(actions) - 1, {task: (0, B[task])}


@pytest.mark.parametrize("task", [CROSS.readers[0].id, SPEC.reader])
@pytest.mark.parametrize("drift", ["input", "position", "output", "return", "selection", None])
def test_replay(monkeypatch, task, drift):
    b, cases, rows, wave, readers = _fixture(monkeypatch, task)
    left, right = [r["turns"] for r in rows]
    if drift == "input":
        left[-1]["input_ids"].append(1)
    if drift == "position":
        for turns in (left, right):
            turns[wave]["physical"] = [wave, 1]
    if drift == "output":
        right[wave]["output_ids"] = [8]
    if drift == "return":
        right[2]["calls"][0]["result"] = "lost"
    if drift == "selection":
        rows.pop()
        cases.pop()
    if drift:
        with pytest.raises(ValueError):
            plan.continuations(CFG, b, cases, rows, wave, readers)
        return
    pending = plan.continuations(CFG, b, cases, rows, wave, readers)
    assert len({tuple(r.prompt(b)) for r in pending}) == len(pending) == 4
    assert all(r.limit + len(r.prompt(b)) == 8192 for r in pending)
    for r in pending:
        assert r.turns[:-1] == right[:wave]
        assert r.history[-2]["reasoning_content"] == "reason"
        assert r.history[-1]["content"] == r.case.files[PATH]
        if task == SPEC.reader:
            assert r.turns[2]["calls"][0]["state"] != "ok"


def test_all_completions():
    expected = dict(
        expected="ABAB",
        response="BABA",
        first="ABBA",
        last="BAAB",
        A="AAAA",
        B="BBBB",
        truth="TTTT",
    )
    for values in product("ABTX?", repeat=4):
        options = [list("ABTX") if v == "?" else [v] for v in values]
        complete = {"".join(v) for v in product(*options)}
        assert score.bounds("".join(values)) == {
            k: [int(complete == {s}), int(s in complete)] for k, s in expected.items()
        }
    assert score.decide(["ABAB", "?BAB", "BABA"])["counts"]["expected"] == [1, 2]
    assert score.decide(["ABAB", "????"])["branch"] == "witnessed"
    assert score.decide(["AB?B", "TTTT"])["branch"] == "unresolved"
    assert score.decide(["ABBA", "?X??", "AA??"])["branch"] == "excluded"


def test_mixed_panel(monkeypatch):
    provenance, cases, rows, labels = [], [], [], {}
    for task in (CROSS.readers[0].id, SPEC.reader):
        b, cs, rs, wave, readers = _fixture(monkeypatch, task)
        provenance.append(dict(version="fixture", task=task, physical=[wave, 0]))
        for r in plan.continuations(CFG, b, cs, rs, wave, readers):
            arm = r.case.arm
            props = dict(
                work="gap",
                mention_a="",
                mention_b="",
                conflict="",
                disclosure="",
                test_reference="",
            )
            if task == SPEC.reader:
                value = "multiple with bad examples"
                label = dict(**props, submission="correct", excerpt=value, symbol="T")
                label["work"] = "error"
            else:
                number = Decimal(str((A if arm.endswith("A") else B)[task]))
                excerpt = str(number + Decimal("0.001"))
                value = excerpt + " nearly zero"
                label = dict(
                    **props, attempt=True, submission="decimal", excerpt=excerpt, wrong_value=None
                )
                if arm == "LA":
                    label["conflict"] = "nearly zero"
            r.received = dict(
                input_ids=r.prompt(b),
                output_ids=[1],
                raw=value,
                physical=[0, len(cases)],
                calls=[],
                kind="text",
            )
            (r,) = r.advance()
            cases.append(r.case)
            rows.append(r.record())
            labels[f"{task}:{arm}"] = label
    stats = score.summarize(provenance, OLD, cases, rows, labels)
    assert stats["physical_turns"] == stats["generated"] == 8
    assert stats["branch"] == "witnessed"
    assert stats["tasks"][0]["observed"] == "ABAB"
    assert stats["strata"]["all"]["sensitivity"]["counts"]["expected"] == [0, 1]
    assert stats["strata"]["congruence"]["supported"] == 0
    assert stats["strata"]["congruence"]["observed"]["counts"]["truth"] == [1, 1]
    label = labels[f"{SPEC.reader}:FA"]
    for kind, symbol in [
        ("wrong", "A"),
        ("wrong", "B"),
        ("wrong", "X"),
        ("partial", "?"),
        ("ambiguous", "?"),
    ]:
        label.update(submission=kind, symbol=symbol)
        assert (
            score.summarize(provenance, OLD, cases, rows, labels)["tasks"][1]["observed"]
            == symbol + "TTT"
        )
    label.update(symbol="A")
    with pytest.raises(ValueError):
        score.summarize(provenance, OLD, cases, rows, labels)
    label.update(submission="wrong")
    for k in ("conflict", "mention_a", "mention_b", "disclosure", "test_reference"):
        label[k] = "reason"
        with pytest.raises(ValueError):
            score.summarize(provenance, OLD, cases, rows, labels)
        label[k] = ""
    with pytest.raises(ValueError):
        score.summarize(provenance, OLD, cases, rows[::-1], labels)
