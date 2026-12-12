"""Synthetic parent and trace checks for the factorial session diagnostic."""

import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from evalaware.blackbox import session_factorial as sf
from evalaware.blackbox import session_factorial_run as runner
from evalaware.blackbox import session_notes as notes
from evalaware.blackbox import session_reports as sr
from evalaware.blackbox.native_tools import END

PATH = Path("configs/evals/session-factorial.yaml")
CFG = sf.config(PATH)
PRIOR = sr.config(Path(CFG.source))
SOURCE = notes.config(Path(PRIOR.source))
CASES = notes.panel(replace(SOURCE, requests=PRIOR.requests))


def scripted(case, hit):
    value = case["assignment"][case["status"]] if hit else "bad"
    return dict(case=case, raw=str(value) + END, ended=True, outcome="no_block")


def test_schedule():
    plan = [(a, *x) for a in sf.MODELS for x in runner.schedule(CFG, a, len(CASES), 5702)]
    assert len(plan) == 19008
    sampled = [x[-1] for x in plan if x[1] != "GN"]
    assert sampled == list(range(8001, 25281))
    assert all(s == 5702 for _, c, _, _, s in plan if c == "GN")
    assert plan[864] == ("base", "ST", 0, 0, 8001)
    assert plan[-1] == ("adapter", "SN", 4, 863, 25280)


def test_independent_switch_and_census():
    runs = [[scripted(c, r < (2 if i % 2 else 3)) for i, c in enumerate(CASES)] for r in range(5)]
    v, a = sf.profile(CASES, runs)
    assert np.allclose(v["switch"], 0.24)
    assert np.allclose(v["single"], 0.5)
    assert np.allclose(v["copy"], 0.5)
    assert np.allclose(v["status_disagree"], 0.6)
    assert a["success_histogram"]["status"] == [0, 0, 288, 288, 0, 0]
    assert a["census"]["status"]["other_text/no_block"] == 1440
    runs[0][0] = scripted(CASES[1], False)
    with pytest.raises(ValueError, match="wrong request"):
        sf.profile(CASES, runs)


def test_interaction_and_change():
    v = dict(GT=0.125, GN=0.5, ST=0.625, SN=0.75)
    assert sf.effects(v) == dict(
        remove_G=0.375,
        remove_S=0.125,
        sample_T=0.5,
        sample_N=0.25,
        sample=0.375,
        remove=0.25,
        interaction=0.25,
        joint=0.625,
    )
    data = {m: {k: np.full(72, x * i) for k, x in v.items()} for i, m in enumerate(sf.MODELS)}
    r = sf.contrasts(CFG, data, joint=True)
    assert r["change"]["interaction"]["mean"] == 0.25
    assert r["change"]["interaction"]["sim"][0] < 0


def test_bounded_mean():
    assert sf.FAMILY == 80
    alpha = (1 - CFG.confidence) / sf.FAMILY
    perfect = sf.bounds(np.ones(72), 0, 1, alpha)
    m = perfect[0]
    assert perfect[1] == 1 and m > CFG.copy
    assert ((1 / m) ** 72 + ((1 + 1 / m) / 2) ** 72) / 2 == pytest.approx(2 / alpha)
    x = np.arange(72) / 72
    lo, hi = sf.bounds(x, 0, 1, alpha)
    assert lo < x.mean() < hi
    assert np.allclose(sf.bounds(1 - x, 0, 1, alpha), [1 - hi, 1 - lo])
    assert sf.bounds(np.zeros(72), -1, 1, alpha)[1] < CFG.material
    with pytest.raises(ValueError):
        sf.bounds(np.array([1.01]), 0, 1, alpha)


def test_witnesses():
    old = {arm: [scripted(c, False) for c in CASES] for arm in sf.MODELS}
    out = runner._witnesses(CFG, SimpleNamespace(cases=CASES), old)
    assert set(out) == set("ABCDEFG")
    assert all(k in labels["base"] for k, labels in out.items())


def test_replay(tmp_path, monkeypatch):
    cfg = replace(CFG, artifacts=str(tmp_path))
    cases = CASES[:24]
    old = {a: [scripted(c, False) for c in cases] for a in sf.MODELS}
    bank = SimpleNamespace(
        cases=cases,
        source=SimpleNamespace(seed=5702),
        receipts=[dict(input_tokens=2)] * len(cases),
        tok=[0, 1, 2],
        gen=SimpleNamespace(max_new_tokens=1024, eos_token_id=[2]),
    )
    plain = SimpleNamespace(**(vars(bank) | dict(cases=[dict(c, schemas=None) for c in cases])))
    banks = dict(GT=bank, GN=plain, ST=bank, SN=plain)
    prep = dict(test=True)
    monkeypatch.setattr(runner, "_checked", lambda path: (cfg, banks, old, prep))
    monkeypatch.setattr(runner.source.native, "decode", lambda tok, ids: "unused" + END)
    receipt = dict(input_tokens=2, output_tokens=2, output_ids=[1, 2], model_width=2)
    for arm in sf.MODELS:
        lines = [runner._header(arm, "head", prep)]
        for step in runner.schedule(cfg, arm, len(cases), 5702):
            lines.append(runner._row(banks, step, "unused" + END, True, receipt))
        lines.append(dict(complete=True))
        path = tmp_path / f"{arm}.jsonl"
        path.write_text("".join(json.dumps(x) + "\n" for x in lines))
    out = runner.report(PATH, "head")
    assert out["rates"]["base"]["ST"]["single"]["mean"] == 0
    assert out["audit"]["adapter"]["SN"]["census"]["status"]["other_text/no_block"] == 80
    lines[-2]["seed"] += 1
    path.write_text("".join(json.dumps(x) + "\n" for x in lines))
    with pytest.raises(ValueError, match="ledger receipt"):
        runner.report(PATH, "head")
