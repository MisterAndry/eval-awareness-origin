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
