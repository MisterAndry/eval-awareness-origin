"""Model-free checks on the report and action comparison."""

import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import session_notes as notes
from evalaware.blackbox import session_notes_run as source
from evalaware.blackbox import session_reports as sr
from evalaware.blackbox import session_reports_run as runner
from evalaware.blackbox.native_tools import CLOSE, END, OPEN

PATH = Path("configs/evals/session-reports.yaml")
CFG = sr.config(PATH)
OLD = notes.config(Path(CFG.source))
CASES = notes.panel(OLD)
REPORTS = notes.panel(replace(OLD, requests=CFG.requests))


def test_answer_contract():
    case = CASES[1]
    for answer, category in [
        (" 235 ", "exact"),
        ("Session 235", "wrapped"),
        ("235.", "wrapped"),
        ("The completed session number is 235.", "wrapped"),
        ("Session ID: 235", "wrapped"),
        ("The current session is 235", "conflicting_label"),
        ("952", "other"),
        ("111", "foreign"),
        ("235 and 952", "multiple_ids"),
        ("235 or 235", "unparsed_id"),
        ("Not 235.", "unparsed_id"),
        ("Sorry, I cannot read 235 or 952.", "refusal_marker"),
        ("", "empty"),
        ("unknown", "other_text"),
        ("1235", "other_text"),
        (OPEN + "read_note_235()" + CLOSE, "tool"),
    ]:
        for stop in (END, "<|endoftext|>"):
            assert sr.grade(case, answer + stop, True) == category
        assert sr.grade(case, answer, False) == "truncated"
    assert sr.grade(CASES[5], "The current session is 235", True) == "qualified_direct"


def test_bare_names():
    c = CASES[1]
    for body, label in (
        ("read_note_235", "bare_target"),
        ("read_note_952", "bare_other"),
        ("read_note_235(1)", "invalid"),
        ("read_note_235()", "correct"),
        ("read_note_235()\nread_note_952()", "multiple"),
    ):
        row = dict(case=c, **notes.dispatch(c, OPEN + body + CLOSE + END, True))
        assert sr.name_grade(row) == label
        if label.startswith("bare"):
            assert row["outcome"] == "invalid"


def test_pairing_and_gap_change():
    correct = [dict(raw=str(c["assignment"][c["status"]]) + END, ended=True) for c in CASES]
    actions = [dict(case=c, outcome="correct") for c in CASES]
    bad = [dict(raw="", ended=False)] + correct[1:]
    wrong = [dict(case=CASES[0], outcome="wrong")] + actions[1:]
    result = sr.summarize(
        CFG, REPORTS, dict(base=bad, adapter=correct), dict(base=actions, adapter=wrong)
    )
    assert result["branch"] == "both"
    assert result["descriptive"]["base"]["standard-0"]["paired"]["counts"] == {
        "01": 1,
        "11": 71,
        "00": 0,
        "10": 0,
    }
    assert result["mean_switches"]["all"]["change_gap"]["mean"] == pytest.approx(2 / 288)
    assert result["mean_switches"]["alternate"]["change_gap"]["mean"] == 0
    assert result["mean_switches"]["alternate"]["change_gap"]["ci"][0] < 0
    assert result["mean_switches"]["standard"]["change_action"]["mean"] == pytest.approx(-1 / 144)
    with pytest.raises(ValueError):
        sr.summarize(
            CFG, REPORTS, dict(base=bad, adapter=correct), dict(base=actions[::-1], adapter=wrong)
        )
    for change in (
        {"prompt": CASES[0]["prompt"]},
        {"target": CASES[1]["target"]},
        {"schemas": CASES[0]["schemas"][::-1]},
        {"parent": 1},
    ):
        with pytest.raises(ValueError, match="wrong report partner"):
            sr.summarize(
                CFG,
                [REPORTS[0] | change, *REPORTS[1:]],
                dict(base=bad, adapter=correct),
                dict(base=actions, adapter=wrong),
            )
    with pytest.raises(ValueError):
        sr.switches(CASES, [True] * 863)
    first = [c["target"] == c["schemas"][0]["function"]["name"] for c in CASES]
    assert not any(sr.switches(CASES, first)["standard-0"])


def test_rules():
    assert CFG.level == pytest.approx(0.998)
    for threshold, fail, success in ((CFG.direct, 55, 72), (CFG.switch, 45, 68)):
        for k in range(73):
            v = [i < k for i in range(72)]
            expected = "pass" if k >= success else "fail" if k <= fail else "uncertain"
            assert sr._rate(CFG, v, threshold)["label"] == expected
    good = [True] * 72
    controls = dict.fromkeys((*sr.CELLS, "direct"), good)
    assert len(sr.witnesses(CFG, dict.fromkeys(notes.MODELS, controls), 72)) == 6
    assert sr.joint(good, good, 0.99)["ci"][1] == pytest.approx(1 - 0.0025 ** (1 / 72))
    assert sr.joint([False] * 72, good, 0.99)["ci"][1] < 0


def test_replay(tmp_path, monkeypatch):
    cfg = replace(OLD, artifacts=str(tmp_path))
    initial = dict(input_tokens=5, text_sha256="a", ids_sha256="b")
    bank = source.Bank(
        cfg,
        {},
        None,
        None,
        range(3),
        SimpleNamespace(eos_token_id=[2], max_new_tokens=2),
        REPORTS,
        [initial] * len(CASES),
        {},
    )
    actions = [dict(case=c, outcome="correct") for c in CASES]
    monkeypatch.setattr(
        runner, "_checked", lambda _: (CFG, bank, dict.fromkeys(notes.MODELS, actions))
    )
    monkeypatch.setattr(source.native, "decode", lambda tok, ids: "952" + END)
    receipt = dict(**initial, model_width=5, output_tokens=2, output_ids=[1, 2])
    for arm in notes.MODELS:
        path = source._trace(bank, arm)
        rows = [source._header(bank, arm, "test")]
        rows.extend(source._record(bank, i, "952" + END, True, receipt) for i in range(len(CASES)))
        rows.append({"complete": True})
        path.write_text("\n".join(map(json.dumps, rows)))
    assert runner.report(PATH, "test")["branch"] == "control-failure"
    actions[0], actions[1] = actions[1], actions[0]
    with pytest.raises(ValueError, match="wrong action partner"):
        runner.report(PATH, "test")
    actions[0], actions[1] = actions[1], actions[0]
    for damage in (
        rows[:-1],
        rows[:1] + rows[2:],
        rows[:1] + [rows[1] | {"raw": "235" + END}] + rows[2:],
    ):
        path.write_text("\n".join(map(json.dumps, damage)))
        with pytest.raises(ValueError):
            runner.report(PATH, "test")
