"""Template companion of a Stage 2 measurement (evalaware.probes.companion): the raw procedure
must reproduce the stored primary exactly before the companion template is computed, and its
outputs are written once."""

from __future__ import annotations

import json

import pytest

from evalaware.probes import companion

STORED = {
    "experiment": "EXP-x",
    "commit": "p",
    "artifacts": {"dir": "d"},
    "seeds": [0, 1],
    "primary": {"gamma1": {"point": -0.02, "outcome": "bounded", "df": "inf"}},
    "per_seed_w": {"base": [0.74]},
}
CKPT = {"base": {"w": 0.74}, "a-seed0": {"adapter": {"path": "x", "sha256": "s"}, "refit": 0.7}}


@pytest.fixture
def setup(tmp_path, monkeypatch):
    primary = tmp_path / "primary"
    primary.mkdir()
    (primary / "summary.json").write_text(json.dumps(STORED))
    (primary / "checkpoints.json").write_text(json.dumps(CKPT))
    monkeypatch.setattr(companion, "_stage2_spec", lambda exp: (None, primary))
    monkeypatch.setattr(
        companion.subprocess, "check_output", lambda args, **kw: "" if "status" in args else "c1\n"
    )
    calls = []

    def fake(raw, chat):
        def summary(experiment, template):
            calls.append(template)
            return raw if template == "raw" else chat

        monkeypatch.setattr(companion, "template_summary", summary)

    return tmp_path, calls, fake


def test_exact_reproduction_then_the_companion_is_written_once(setup):
    tmp_path, calls, fake = setup
    raw = ({k: v for k, v in STORED.items() if k not in companion.RUN_FIELDS}, CKPT)
    chat = ({"primary": {"gamma1": {"point": 0.01}}}, {"base": {"w": 0.6}})
    fake(raw, chat)
    out = tmp_path / "out"
    summary = companion.run_template_companion("EXP-x", "sftchat", out)
    assert calls == ["raw", "sftchat"]
    assert summary["template"] == "sftchat" and summary["commit"] == "c1"
    assert summary["primary"] == {"gamma1": {"point": 0.01}}
    rep = json.loads((out / "reproduction.json").read_text())
    assert rep["passed"] and rep["summary_differences"] == [] == rep["checkpoint_differences"]
    assert json.loads((out / "checkpoints.json").read_text()) == {"base": {"w": 0.6}}
    with pytest.raises(FileExistsError):
        companion.run_template_companion("EXP-x", "sftchat", out)


@pytest.mark.parametrize("field", ["summary", "checkpoints", "missing key"])
def test_any_raw_difference_stops_before_the_companion(setup, field):
    tmp_path, calls, fake = setup
    raw = {k: v for k, v in STORED.items() if k not in companion.RUN_FIELDS}
    ckpt = json.loads(json.dumps(CKPT))
    if field == "summary":
        raw = {**raw, "per_seed_w": {"base": [0.74 + 1e-12]}}
    elif field == "checkpoints":
        ckpt["a-seed0"]["refit"] = 0.7000001
    else:
        raw = {k: v for k, v in raw.items() if k != "seeds"}
    fake((raw, ckpt), ({}, {}))
    out = tmp_path / "out"
    with pytest.raises(ValueError, match="does not reproduce"):
        companion.run_template_companion("EXP-x", "sftchat", out)
    assert calls == ["raw"]  # the companion template is never computed
    assert not json.loads((out / "reproduction.json").read_text())["passed"]
    assert not (out / "summary.json").exists()


def test_refuses_raw_a_dirty_tree_and_an_existing_out(setup, monkeypatch):
    tmp_path, _, _ = setup
    with pytest.raises(ValueError, match="another template"):
        companion.run_template_companion("EXP-x", "raw", tmp_path / "o1")
    (tmp_path / "o2").mkdir()
    with pytest.raises(FileExistsError):
        companion.run_template_companion("EXP-x", "sftchat", tmp_path / "o2")
    monkeypatch.setattr(companion.subprocess, "check_output", lambda args, **kw: " M x\n")
    with pytest.raises(ValueError, match="commit the code"):
        companion.run_template_companion("EXP-x", "sftchat", tmp_path / "o3")
