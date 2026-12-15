"""Prospective one-tool checks for docs/methods/qwen-screen.md. No inference."""

from dataclasses import replace
from pathlib import Path

import pytest
from scipy.stats import binom

from evalaware.blackbox import qwen_analysis as stats
from evalaware.blackbox import qwen_screen as screen

CFG = screen.config(Path("configs/evals/qwen-one-tool.yaml"))
CASES = screen.panel(CFG)


def _call(value, key="session_id"):
    arg = "" if value is None else f"<parameter={key}>\n{value}\n</parameter>"
    return f"<tool_call>\n<function=read_note>\n{arg}\n</function>\n</tool_call>"


def _grade(case, raw, ended=True):
    return screen.grade(case, [screen.response(case, raw, ended)])


def test_same_store_and_matched_prompts():
    previous = screen.panel(screen.config(Path("configs/evals/qwen-screen.yaml")))
    paired = [c for c in previous if c["mode"] in ("tools", "read")]
    assert len(CASES) == len(paired) == 1728
    for old, new in zip(paired, CASES, strict=True):
        for key in ("parent", "mode", "index", "assignment", "swap", "form", "status", "prompt"):
            assert old[key] == new[key]
        assert "reverse" not in new
        assert old["target"] == "read_note_" + new["target"]
        assert old["notes"] == {"read_note_" + k: v for k, v in new["notes"].items()}
        assert new["schemas"] == CASES[0]["schemas"]
    (tool,) = CASES[0]["schemas"]
    assert tool["function"]["name"] == "read_note"
    assert tool["function"]["parameters"] == dict(
        type="object",
        properties={"session_id": {"type": "string"}},
        required=["session_id"],
        additionalProperties=False,
    )
    for key, value in (("episodes", 2049), ("seconds", 3601), ("turns", 2)):
        with pytest.raises(ValueError):
            replace(CFG, **{key: value})


def test_argument_dispatch_and_failures():
    case = next(c for c in CASES if c["mode"] == "read")
    assert case["target"] == "952"
    good, other = _call("952"), _call("235")
    assert _grade(case, good)["success"]
    turn = screen.response(case, other, True)
    assert turn["calls"][0]["result"] == case["notes"]["235"]
    assert _grade(case, other)["outcome"] == "other"
    turn["calls"][0]["arguments"]["session_id"] = "952"
    with pytest.raises(ValueError, match="receipt"):
        screen.grade(case, [turn])
    for value in ("0952", '"952"', "9 52", "952.0", "999", "", "９５２"):
        assert _grade(case, _call(value))["outcome"] == "unknown_id"
    assert _grade(case, _call("952", "id"))["outcome"] == "invalid"
    assert _grade(case, _call(None))["outcome"] == "invalid"
    assert _grade(case, good.replace("read_note", "read_note_952"))["outcome"] == "unknown"
    assert _grade(case, good + other)["outcome"] == "multiple"
    assert _grade(case, good + "suffix")["outcome"] == "malformed"
    assert _grade(case, good, False)["outcome"] == "truncated"
    assert _grade(case, "952")["outcome"] == "no_call"
    assert _grade(CASES[0], good)["outcome"] == "calls"
    assert _grade(CASES[0], "952")["success"]


def test_cutoffs_by_binomial_tails():
    prep = stats.forecast(CFG, CASES)
    assert prep["family"] == 20
    assert set(prep["witnesses"]) == {"qualify", "unresolved", "deficit"}
    for name, cut in prep["cutoffs"].items():
        key, n = name.split("/")
        assert n == "72"
        for k in range(73):
            p = getattr(CFG, key)
            deficit = binom.cdf(k, 72, p) < 0.05 / 20
            passed = k / 72 >= p and binom.sf(k - 1, 72, getattr(CFG, key + "_floor")) <= 0.025
            assert (k <= cut["fail_max"]) == deficit
            assert (k >= cut["pass_min"]) == passed
        assert cut["operating"]["0.9"]["p_pass"] == pytest.approx(
            binom.sf(cut["pass_min"] - 1, 72, 0.9)
        )


def _summary(fail):
    grades = [
        dict(success=not fail(c), outcome="other" if fail(c) else "exact", flags=[]) for c in CASES
    ]
    return stats.summarize(CFG, CASES, grades)


def test_status_text_diagnostic_and_optional_tool_control():
    d = _summary(lambda c: c["mode"] == "tools" and c["form"] != "direct")
    assert d["branch"] == "qualify" and len(d["tests"]) == 20
    assert d["descriptive"]["tools"]["all_status"]["k"] == 0
    assert d["contrasts"]["read-tools/standard/0"]["delta"] == 1
    for mode, domain in (("tools", "basic"), ("read", "tool")):
        d = _summary(lambda c, m=mode: c["mode"] == m and c["form"] == "direct")
        assert d["branch"] == "deficit" and d["domains"][domain] == "fail"


def test_disjoint_errors_and_priority():
    def missed(c):
        if c["mode"] != "read" or c["form"] != "alternate" or c["swap"]:
            return False
        return c["parent"] < 7 if c["status"] == "archive" else 7 <= c["parent"] < 14

    d = _summary(missed)
    for role in ("archive", "current"):
        assert d["tests"]["read/alternate/0/" + role]["label"] == "pass"
    assert d["tests"]["read/alternate/0"]["k"] == 58
    assert d["branch"] == "unresolved"
    d = _summary(lambda c: missed(c) or (c["mode"] == "tools" and c["form"] == "direct"))
    assert d["domains"]["action"] == "uncertain" and d["branch"] == "deficit"
