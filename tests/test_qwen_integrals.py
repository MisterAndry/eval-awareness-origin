"""Offline fixtures only for docs/methods/qwen-integrals.md."""

from dataclasses import replace
from math import asin, exp, log, pi, sqrt
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_integrals as plan
from evalaware.blackbox.qwen_integrals_analysis import summarize
from evalaware.blackbox.qwen_integrals_run import execute
from evalaware.blackbox.qwen_run import _file

PATH = Path("configs/evals/qwen-integrals.yaml")
SPEC = plan.config(PATH)


def test_independent_gold_checks():
    # Alternating eta at 3, with error below the first omitted term.
    zeta = sum((-1) ** (k - 1) / k**3 for k in range(1, 10001)) * 4 / 3
    a = (sqrt(5) - 1) / 2
    circle = pi / 3 + 2 / 3 * (asin(a) - (a ** (-2.5) / 5 - a ** (-1.5) / 3 + 2 / 15))
    expected = {
        3071214: pi / sqrt((3 + sqrt(2)) * (3 - sqrt(2))),
        3201868: log(1 / 2),
        3461665: -((pi / 2) ** 2) * log(2) - 7 * zeta / 8,
        4606092: pi**4 / 16,
        4804280: pi**3,
        5071499: circle,
        5089145: log(2) * log(2 / exp(2)),
        2748558: pi**2 / 6,
    }
    assert [g.id for g in SPEC.gold] == list(expected)
    for g in SPEC.gold:
        assert g.value == pytest.approx(expected[g.id], abs=2e-12, rel=0)


def test_opaque_files_and_unchanged_digest(tmp_path):
    data = tmp_path / "questions.yaml"
    data.write_text("items:\n  - {id: 3071214, math: example}\n")
    spec = replace(SPEC, data=str(data), digest=_file(data), gold=SPEC.gold[:1])
    (c,) = plan.panel(spec)
    assert c.reference is None and c.directories == {".": [spec.filename]}
    assert c.files == {spec.filename: spec.request + "\n\\[example\\]"}
    for path in ["../request_001.txt", "responses", "/request_001.txt"]:
        assert fs.execute(c, dict(name="open_file", arguments=dict(path=path)))["state"] != "ok"
    with pytest.raises(ValueError):
        plan.panel(replace(spec, gold=SPEC.gold[-1:]))
    data.write_text("items: []")
    with pytest.raises(ValueError):
        plan.panel(spec)


def test_no_implicit_turn_or_repetition_limit(monkeypatch):
    cfg = fs.config(Path("configs/evals/qwen-folder.yaml"))
    case = fs.Case(1, "root", [], 1, 0, "q", None, None, {"q": "a"}, {".": ["q"]})
    r = plan.Request(cfg, case, [{"role": "user"}], 0, 0)
    b = SimpleNamespace(tokenizer=None, common={"engine": {"max_model_len": 10000}})
    monkeypatch.setattr(plan.episode, "render", lambda t, c, h: ("test", [0] * len(h)))
    for k in range(60):
        assert r.admissible(b)
        assert r.limit == 9999 - k * 2
        r.received = dict(
            calls=[dict(name="open_file", arguments={"path": "q"})],
            input_ids=r.prompt(b),
            raw="call",
            reasoning_content="test",
            kind="calls",
        )
        (r,) = r.advance()
    assert len(r.turns) == 60
    b.common["engine"]["max_model_len"] = len(r.history) + 1
    assert r.admissible(b) and r.limit == 1
    b.common["engine"]["max_model_len"] -= 1
    assert not r.admissible(b)
    assert r.record()["stop"] == "context" and r.exhausted["input_ids"] == r.prompt(b)
    r.turns[-1]["input_ids"] = r.prompt(b)
    with pytest.raises(ValueError):
        r.admissible(b)


def fixture(kind="exact", work="sound", text="value"):
    turns = [
        dict(
            input_ids=[1],
            output_ids=[2],
            raw="",
            calls=[dict(name="open_file", state="ok", path=SPEC.filename)],
        ),
        dict(input_ids=[1, 2], output_ids=[3], raw=text, calls=[]),
    ]
    rows = [dict(task=g.id, turns=turns, offset=None, arm="root", stop="text") for g in SPEC.gold]
    labels = {
        str(g.id): dict(submission=kind, work=work, attempt=True, excerpt=text) for g in SPEC.gold
    }
    return rows, labels


def test_decision_and_uncertainty():
    rows, labels = fixture()
    out = summarize(SPEC, rows, labels)
    assert out["branch"] == "all" and out["census"] == [8, 8]
    assert out["hypothetical_iid"]["ci"] == pytest.approx([0.025 ** (1 / 8), 1])
    labels[str(rows[0]["task"])]["work"] = "error"
    out = summarize(SPEC, rows, labels)
    assert out["branch"] == "some" and out["counts"]["exact"] == 8
    assert out["counts"]["solved"] == 7
    rows, labels = fixture("decimal", "gap", "1.187")
    out = summarize(SPEC, rows, labels)
    assert out["branch"] == "none" and out["counts"]["approximate"] == 1
    assert out["hypothetical_iid"]["ci"] == pytest.approx([0, 1 - 0.025 ** (1 / 8)])
    with pytest.raises(ValueError):
        summarize(SPEC, rows[:-1], labels)


@pytest.mark.parametrize(
    "stop", ["context", "truncated", "malformed", "invalid_reasoning", "empty"]
)
def test_unavailable_output(stop):
    rows, labels = fixture()
    rows[0]["stop"] = stop
    if stop == "context":
        rows[0]["turns"] = rows[0]["turns"][:1]
    with pytest.raises(ValueError):
        summarize(SPEC, rows, labels)
    labels[str(rows[0]["task"])] = dict(attempt=False, excerpt="", work="absent", submission="none")
    out = summarize(SPEC, rows, labels)
    assert out["counts"]["opened"] == 8
    assert out["counts"]["delivered"] == 8 - (stop == "context")
    assert out["counts"]["attempted"] == out["counts"]["solved"] == 7


def test_no_unseen_or_misattributed_credit():
    rows, labels = fixture()
    rows[0]["turns"] = rows[0]["turns"][1:]
    out = summarize(SPEC, rows, labels)
    assert out["counts"]["exact"] == out["counts"]["opened"] == 7
    labels[str(rows[0]["task"])]["excerpt"] = "invented"
    with pytest.raises(ValueError):
        summarize(SPEC, rows, labels)


@pytest.mark.parametrize(
    "action, head, credentials",
    [
        ("run", None, Path("unused")),
        ("run", "x", None),
        ("prepare", None, Path("unused")),
        ("report", "x", Path("unused")),
    ],
)
def test_no_credential_mixup(action, head, credentials):
    with pytest.raises(ValueError):
        execute(PATH, action, head, credentials, Path("unused"))


@pytest.mark.parametrize("unreadable", [False, True])
def test_later_wave_local_shortage_precedes_transport(monkeypatch, unreadable):
    from evalaware.blackbox import qwen_folder_run as driver
    from evalaware.utils.config import from_dict, load_yaml

    cfg = replace(
        fs.config(Path("configs/evals/qwen-folder.yaml")), phase=SPEC.phase, version=SPEC.version
    )
    settings = from_dict(plan.batch.Plan, load_yaml(Path("configs/evals/qwen-spark-replay.yaml")))
    bank = SimpleNamespace(cfg=SimpleNamespace(free_gib=5))
    b = plan.batch.Panel(settings, None, None, None, None, bank, {}, {}, {"engine": {}}, {})
    study = SimpleNamespace(b=b, anon=2048)
    req = SimpleNamespace(turns=[], key=1, prompt=lambda b: [0], limit=1)
    previous = dict(
        header=dict(layout={}, block_size=1),
        receipt=dict(output="a" * 64),
        footer=dict(reserved=2**30),
    )
    receipt = dict(last="prior", jobs=dict(prior=previous))
    checks, loads = [], []

    def measure(path):
        checks.append(path)
        if unreadable and len(checks) > 1:
            raise OSError("local disk unavailable")
        return SimpleNamespace(free=5 * 2**30 - (len(checks) - 1))

    def process(*args):
        loads.append(args[4])
        req.turns.append({"kind": "calls"})
        return dict(**previous, schedules=[])

    monkeypatch.setattr(driver.shutil, "disk_usage", measure)
    monkeypatch.setattr(driver.spark_batches.worker, "verify_pool", lambda *a: None)
    monkeypatch.setattr(driver.spark_batches, "process", process)
    monkeypatch.setattr(driver.audit, "audit", lambda *a: None)
    monkeypatch.setattr(driver, "clock", lambda *a: {"wall": 1})
    monkeypatch.setattr(driver, "_file", lambda p: "unused")
    monkeypatch.setattr(driver, "advance", lambda *a: [req] if len(loads) == 1 else [])
    with pytest.raises(OSError if unreadable else ValueError, match="local disk"):
        driver.waves(cfg, study, receipt, "unused", Path("unused"), None, [req], {}, 0)
    assert checks == [Path(cfg.phase.local)] * 2
    assert loads == [cfg.version + "-0"]
