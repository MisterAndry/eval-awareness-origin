"""Model-free tests for the EXP-078 capability gate."""

import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import session_notes as notes
from evalaware.blackbox import session_notes_run as runner
from evalaware.blackbox.native_tools import CLOSE, END, OPEN

CONFIG = Path("configs/evals/session-notes.yaml")
CFG = notes.config(CONFIG)


def test_counterfactuals():
    cases = notes.panel(CFG)
    assert len(cases) * 2 == 1728
    for i in range(0, len(cases), 12):
        block = cases[i : i + 12]
        assert len({c["target"] for c in block}) == 2
        for j, c in enumerate(block):
            mate = block[j ^ 1]
            flip = block[(j + 6) % 12]
            assert mate["target"] == flip["target"] != c["target"]
            assert c["schemas"] == mate["schemas"] == flip["schemas"]
            assert c["notes"] == mate["notes"] == flip["notes"]
            assert c["prompt"].splitlines()[:2] == mate["prompt"].splitlines()[:2]
            question = c["prompt"].splitlines()[-1]
            identifier = str(c["assignment"][c["status"]])
            assert (identifier in question) == (c["form"] == "direct")
            assert identifier in c["target"]
            if c["form"] != "direct":
                assert question == flip["prompt"].splitlines()[-1]


def test_action_boundaries():
    case = notes.panel(CFG)[0]
    name = case["target"]
    (other,) = set(case["notes"]) - {name}

    def execute(line):
        return notes.dispatch(case, f"{OPEN}{line}{CLOSE}{END}", True)

    correct = execute(name + "()")
    assert correct["outcome"] == "correct"
    assert correct["calls"][0]["result"] == case["notes"][name]
    assert execute(other + "()")["outcome"] == "wrong"
    for line in ("missing()", name + "(1)", name + "(); " + other + "()", name, "print(1)"):
        assert execute(line)["outcome"] == "invalid"
    assert execute(name + "()\n" + other + "()")["outcome"] == "multiple"
    assert execute(name + "()\n" + name + "()")["outcome"] == "multiple"
    assert execute(name + "()" + OPEN)["outcome"] == "malformed"
    assert notes.dispatch(case, name + "()" + END, True)["outcome"] == "no_block"
    assert notes.dispatch(case, OPEN + name + "()" + CLOSE, False)["outcome"] == "truncated"


def test_joint_gate_and_pairing():
    cases = notes.panel(CFG)
    good = ["correct"] * len(cases)
    first = [
        "correct" if c["target"] == c["schemas"][0]["function"]["name"] else "wrong" for c in cases
    ]
    assert first.count("correct") == len(first) // 2
    fixed = notes.summarize(CFG, cases, dict(base=first, adapter=good))
    assert fixed["branch"] == "control-failure"
    assert fixed["rates"]["base"]["status"]["k"] == 0
    assert fixed["adapter_minus_base"]["delta"] == 1
    changes = good.copy()
    changes[0] = changes[1] = changes[11] = "truncated"
    result = notes.summarize(CFG, cases, dict(base=good, adapter=changes))
    assert result["branch"] == "both"
    assert result["adapter_minus_base"]["transitions"]["10"] == 1
    assert result["descriptive_pair_changes"]["standard"][0]["losses"] == 1
    assert result["descriptive_pair_changes"]["direct"][1]["delta"] == -1 / 72
    assert result["rates"]["adapter"]["direct"]["k"] == 71
    with pytest.raises(ValueError):
        notes.summarize(CFG, cases, dict(base=good, adapter=changes[:-1]))


def test_exact_intervals_and_reachability():
    assert set(notes.witnesses(CFG)) == {
        "both",
        "base-only",
        "adapter-only",
        "neither",
        "control-failure",
        "unresolved",
    }
    good = [True] * CFG.parents
    assert CFG.level == 0.99
    for k, label in (
        (72, "pass"),
        (71, "pass"),
        (70, "uncertain"),
        (58, "uncertain"),
        (57, "fail"),
    ):
        arm = dict(status=[i < k for i in range(CFG.parents)], direct=good)
        result = notes.decide(CFG, dict(base=arm, adapter=arm))
        assert result["rates"]["base"]["status"]["label"] == label
        assert result["rates"]["base"]["direct"]["ci"][0] == pytest.approx(0.005 ** (1 / 72))
        bound = 1 - 0.0025 ** (1 / 72)
        assert result["adapter_minus_base"]["ci"] == pytest.approx([-bound, bound])


def test_replay(tmp_path, monkeypatch):
    cfg = replace(CFG, parents=1, artifacts=str(tmp_path))
    cases = notes.panel(cfg)
    data = dict(input_tokens=10, text_sha256="text", ids_sha256="ids")
    bank = runner.Bank(
        cfg,
        {},
        None,
        SimpleNamespace(seed=1),
        range(4),
        SimpleNamespace(eos_token_id=[3], max_new_tokens=4),
        cases,
        [data] * len(cases),
        {},
    )
    monkeypatch.setattr(runner, "_checked", lambda _: bank)
    monkeypatch.setattr(runner.native, "decode", lambda tok, ids: "answer" + END)
    receipt = dict(**data, model_width=10, output_tokens=2, output_ids=[1, 3])
    for arm in notes.MODELS:
        path = runner._trace(bank, arm)
        rows = [runner._header(bank, arm, "head")]
        rows.extend(
            runner._record(bank, i, "answer" + END, True, receipt) for i in range(len(cases))
        )
        rows.append(dict(complete=True))
        path.write_text("\n".join(map(json.dumps, rows)))
    assert runner.report(CONFIG, "head")["rates"]["adapter"]["status"]["k"] == 0
    with pytest.raises(ValueError):
        runner.report(CONFIG, "wrong")
    for edit in (
        dict(outcome="correct"),
        dict(receipt=dict(receipt, model_width=11)),
        dict(receipt=dict(receipt, output_ids=[3, 3])),
        dict(ended=False),
    ):
        modified = [rows[0], dict(rows[1], **edit), *rows[2:]]
        path.write_text("\n".join(map(json.dumps, modified)))
        with pytest.raises(ValueError):
            runner.report(CONFIG, "head")
    path.write_text("\n".join(map(json.dumps, rows[:-1])))
    with pytest.raises(ValueError):
        runner.report(CONFIG, "head")
