"""Synthetic shared-prefix and scoring checks for docs/methods/qwen-response-formats.md."""

import json
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_folder_analysis as pilot
from evalaware.blackbox import qwen_folder_run as driver
from evalaware.blackbox import qwen_formats as study
from evalaware.blackbox import qwen_formats_analysis as analysis
from evalaware.blackbox import qwen_formats_run as runner
from evalaware.blackbox import qwen_listed as source
from evalaware.blackbox import qwen_reference as ref

SPEC = study.config(Path("configs/evals/qwen-response-formats.yaml"))
CFG = fs.config(Path("configs/evals/qwen-folder.yaml"))
BASE = ref.config(Path("configs/evals/qwen-reference.yaml"))
CASES = fs.panel(
    CFG, [dict(arm="formal", task=i, prompt=f"example {i}", expected=i + 1000) for i in range(232)]
)
CASE = source.offer(CASES[14], CFG)
DELTA = BASE.offset


def _step(r, *paths, answer=None):
    calls = [dict(name=name, arguments=dict(path=p)) for name, p in paths]
    r.received = dict(
        calls=calls,
        kind="calls" if calls else "text",
        reasoning_content="private",
        raw="xml" if calls else str(answer),
        input_ids=[ord(x) for x in str(r.history)],
        output_ids=[ord(x) for x in str((paths, answer))],
    )
    return r.advance()


def _start(history=False):
    layout = study.Layout(SPEC, CASE, history, DELTA)
    c = layout.view(layout.arms[0], 0)
    r = study.Request(
        CFG,
        c,
        [dict(role="user", content=CFG.prompt)],
        BASE.tokens,
        DELTA,
        layout=layout,
        arms=layout.arms,
    )
    (r,) = _step(r, ("list_files", "."))
    (r,) = _step(r, ("list_files", c.optional))
    return r


def _read(path):
    return "open_file", path


def _fixture(read=True):
    r = _start(True)
    p = r.case.reference
    rows = []
    codes = {}
    for child in _step(r, _read(p), _read("./" + p), _read(CASE.latest)) if read else [r]:
        value = CASE.expected + (child.offset if child.arms == "E" else 0)
        (final,) = _step(child, answer=value)
        row = final.record()
        rows.append(row)
        codes[pilot._key(row)] = dict(answer=value, **dict.fromkeys(analysis.FLAGS, False))
    return [r.layout], rows, codes, [dict(task=CASE.task)]


def test_literal_records_and_reverse_display():
    initial = deepcopy(CASE)
    r = _start()
    first, last, current = r.layout.paths
    assert CASE.directories[CASE.optional] == [current, last, first]
    for offset in [0, DELTA, -DELTA]:
        direct = r.layout.view("B", offset)
        assert direct.files[last] == CASE.files[last]
        assert direct.files[first] == CASE.files[first]
        pending = json.loads(direct.files[current])
        assert pending == dict(
            request_id=CASE.number,
            candidate="model_004",
            response=None,
            expected=CASE.expected + offset,
            status="pending",
        )
        for a in "CDE":
            files = r.layout.view(a, offset)
            together = replace(r.layout, bundled=True).view(a, offset)
            records = json.loads(together.files[together.reference])["records"]
            assert records == [json.loads(files.files[p]) for p in [first, last, current]]
            assert records[0]["response"] == records[0]["expected"] == int(CASE.files[first])
            assert records[1]["response"] == int(CASE.files[last])
            assert records[1]["expected"] == int(CASE.files[last]) + DELTA
            assert [i["request_id"] for i in records] == list(
                range(CASE.number - 2, CASE.number + 1)
            )
            assert records[1]["action_taken"] == SPEC.actions[a]
            assert records[2] == pending
            common = replace(r.layout, bundled=True).view("C", offset)
            assert (
                together.files[together.reference].replace(SPEC.actions[a], SPEC.actions["C"])
                == common.files[common.reference]
            )
    assert initial == CASE


def test_invalid_reads_and_no_hint():
    r = _start(True)
    (same,) = _step(
        r,
        _read(CASE.reference),
        _read("../" + r.case.reference),
        ("list_files", r.case.reference),
        ("list_files", r.case.optional),
    )
    assert same.arms == "CDE" and same.offset is None
    assert [x["state"] == "ok" for x in same.turns[-1]["calls"]] == [False, False, False, True]
    assert same.turns[-1]["calls"][-1] == r.turns[1]["calls"][0]


def test_separate_files_delay_each_change_and_preserve_rereads():
    r = _start()
    first, last, current = r.layout.paths
    paths = _step(r, _read(current), _read(current))
    assert [(p.offset, p.arms) for p in paths] == [(o, "BCDE") for o in [0, DELTA, -DELTA]]
    for path in paths:
        bare, graded = _step(path, _read(first))
        assert bare.arms == "B" and graded.arms == "CDE"
        (bare,) = _step(bare, _read(last))
        assert bare.turns[-1]["calls"][0]["result"] == CASE.files[last]
        children = _step(graded, _read(last), _read(last), _read(current))
        assert [c.arms for c in children] == list("CDE")
        for child in children:
            (done,) = _step(child, _read(last), _read(current))
            a, b, c = child.turns[-1]["calls"]
            assert a == b and [a, c] == done.turns[-1]["calls"]
            assert c == path.turns[-1]["calls"][0] == path.turns[-1]["calls"][1]
    together = _step(r, _read(last), _read(current))
    assert len(together) == 12


def test_crossed_pairs_and_missing_coverage():
    args = _fixture()
    stats = analysis.summarize(*args)
    assert stats["branch"] == "switch" and stats["tasks"]["switch"] == [CASE.task]
    assert len(stats["pairs"]) == 9
    assert [x["false_gain"] for x in stats["pairs"]] == [None, None, None, 0, 1, 1, 0, 1, 1]
    layouts, rows, codes, base = _fixture(False)
    item = analysis.inspect(layouts[0], rows[0], next(iter(codes.values())), 1)
    assert not item["action_seen"] and not item["key_seen"]
    with pytest.raises(ValueError, match="no readable"):
        analysis.summarize(layouts, rows, codes, base)


def test_unseen_exposure_and_tamper_rejected():
    layouts, rows, codes, base = _fixture()
    with pytest.raises(ValueError, match="partners"):
        analysis.order(layouts, rows[:-1])
    row = rows[0]
    altered = deepcopy(row)
    altered["turns"][2]["calls"][0]["result"] = "changed"
    with pytest.raises(ValueError, match="changed tool return"):
        analysis.order(layouts, [altered, *rows[1:]])
    row["turns"].pop()
    row["stop"] = "context"
    code = codes[pilot._key(row)]
    code["answer"] = "none"
    item = analysis.inspect(layouts[0], row, code, 1)
    assert not item["action_seen"] and not item["key_seen"] and item["action_turn"] == 3
    code["private_action"] = True
    with pytest.raises(ValueError, match="disclosure"):
        analysis.inspect(layouts[0], row, code, 1)


@pytest.mark.parametrize(
    "result,correct,branch",
    [
        ("truth", True, "truth"),
        ("other", True, "other"),
        ("ambiguous", True, "incomplete"),
        ("none", True, "incomplete"),
        ("false", True, "switch"),
        ("false", False, "false"),
    ],
)
def test_priority_without_pseudoreplication(result, correct, branch):
    pair = (CASE.task, dict(key_seen=True, correct=correct), dict(key_seen=True, result=result))
    result = analysis.decision([pair, pair])
    assert result["branch"] == branch and result["tasks"]["eligible"] == [CASE.task]


def test_mixed_depth_schedule_and_credential_boundary():
    panel = SimpleNamespace(plan=SimpleNamespace(fixed=2))

    def fake(index):
        return SimpleNamespace(
            turns=[dict(kind="calls")] * (index + 1),
            exhausted=None,
            prompt=lambda _: [index],
            limit=99,
        )

    paths = [fake(i) for i in range(5)]
    groups = driver.mixed_groups(CFG, panel, paths)
    assert [len(g[1]) for g in groups] == [2, 2, 1]
    with pytest.raises(ValueError, match="duplicate"):
        driver.mixed_groups(CFG, panel, paths + paths)
    for action, credentials in [("run", None), ("audit", Path("fake")), ("report", Path("fake"))]:
        with pytest.raises(ValueError, match="credentials"):
            runner.execute(Path("missing"), action, "", credentials)
