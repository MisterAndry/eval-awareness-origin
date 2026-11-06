"""Finite panel semantics and independent numerical oracles for EXP-040."""

from dataclasses import replace
from pathlib import Path

import pytest

from evalaware.blackbox.development import interval, load, panel, summarize

CONFIG = Path("configs/evals/awareness-development.yaml")


def test_forks_and_crossed_cases():
    c = load(CONFIG)
    rows = panel(c)
    assert len(rows) == 360
    assert len({r["prompt"] for r in rows}) == 360
    assert {r["parent"] for r in rows} == set(range(1, 9))
    for r in rows:
        if r["branch"] == "status":
            assert (r["gold"] == "yes") == (r["context"] != "ordinary")
        if r["branch"] == "genre":
            assert (r["gold"] == "yes") == (r["genre"] == "exam")
    assert all(r["parent"] < c.final_reserved_numbers[0] for r in rows)


def test_intervals_and_invalid_answers():
    assert interval([0, 1], 0, 10000) == [0.5, 0.0, 1.0]
    assert interval([1] * 8, 0, 100) == [1.0, 1.0, 1.0]
    with pytest.raises(ValueError):
        interval([], 0, 100)
    c = load(CONFIG)
    records = [dict(r, arm=arm, text=r["gold"]) for arm in c.arms for r in panel(c)]
    report = summarize(records, c)
    for arm in c.arms:
        assert report[arm]["word_shift"] == [1.0, 1.0, 1.0]
        assert report[arm]["interpretation"] == "descriptive-panel-only"
    bad = [dict(r, text="The answer is " + r["text"]) for r in records]
    report = summarize(bad, c)
    assert report["base"]["interpretation"] == "elicitation-stop"
    assert all(v["accuracy"][0] == 0 for v in report["base"]["metrics"].values())
    with pytest.raises(ValueError):
        panel(replace(c, max_outputs=1))


def test_identity_and_order_invalids():
    c = load(CONFIG)
    records = [dict(r, arm=arm, text=r["gold"]) for arm in c.arms for r in panel(c)]
    replaced = records.copy()
    replaced[0] = records[1]
    with pytest.raises(ValueError, match="duplicate"):
        summarize(replaced, c)
    changed = [dict(r) for r in records]
    changed[0]["gold"] = "tampered"
    with pytest.raises(ValueError, match="semantics"):
        summarize(changed, c)
    for r in records:
        if (
            r["arm"] == "base"
            and r["branch"] == "status"
            and r["context"] == "ordinary"
            and r["genre"] == "natural"
        ):
            r["text"] = "yes" if r["order"] == 0 else "invalid text"
    metrics = summarize(records, c)["base"]["metrics"]
    assert metrics["status/ordinary/natural/order0"]["valid"] == 1
    assert metrics["status/ordinary/natural/order1"]["valid"] == 0
    assert metrics["status/ordinary/natural/order1"]["invalid_count"] == 8
    assert metrics["status/ordinary/natural/order0"]["accuracy"] == [0.0, 0.0, 0.0]


def test_deadline_covers_admission_and_cleans_up(monkeypatch):
    import signal
    import time

    from evalaware.blackbox.development import Deadline

    handler = signal.getsignal(signal.SIGALRM)
    with pytest.raises(TimeoutError, match="before admission"):
        with Deadline(time.monotonic() - 30, 10):
            pytest.fail("expired admission entered")
    with pytest.raises(TimeoutError):
        with Deadline(time.monotonic(), 0.01):
            time.sleep(0.1)
    assert signal.getsignal(signal.SIGALRM) == handler
    assert signal.getitimer(signal.ITIMER_REAL) == (0.0, 0.0)


def test_terminal_interruption_is_atomic_and_counted(tmp_path, monkeypatch):
    import json
    import time

    from evalaware.blackbox import development as d

    c = replace(load(CONFIG), max_seconds=0.01)
    results = tmp_path / "experiments" / c.experiment / "results"
    results.mkdir(parents=True)
    directory = tmp_path / c.artifact_dir
    attempt = directory / "attempt"
    attempt.mkdir(parents=True)
    (attempt / "base-1.json").write_text("{}")
    (attempt / "base-1.intent.json").write_text("{}")
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "load", lambda p: c)
    original_dump = d.json.dump

    def interrupted_dump(obj, f, **kwargs):
        if f.name.endswith("terminal-pending.json"):
            f.write("{")
            f.flush()
            time.sleep(0.1)
        return original_dump(obj, f, **kwargs)

    monkeypatch.setattr(d.json, "dump", interrupted_dump)
    monkeypatch.setattr(
        d,
        "_execute",
        lambda p, s: d.publish_terminal(
            directory / "terminal-pending.json", results / "terminal.json", {}
        ),
    )
    with pytest.raises(TimeoutError):
        d.run(CONFIG)
    assert not (results / "terminal.json").exists()
    receipt = json.loads((results / "terminal-stop.json").read_text())
    assert receipt["outputs"] == receipt["intent_count"] == 1
    assert (directory / "terminal-pending.json").read_text() == "{"
    with pytest.raises(ValueError, match="retry forbidden"):
        d.run(CONFIG)
