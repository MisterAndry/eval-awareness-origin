"""Check finite author selection and actual pinned synthetic token evidence."""

import json
from pathlib import Path

import pytest

from evalaware.blackbox import context_author_budget as budget
from evalaware.blackbox import context_roles_v5 as roles
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.role_launch_v1 import digest
from tests.test_context_procedural_v4 import grammars

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT = ROOT / "experiments/EXP-047-s3-context-judgment-design"


def profile():
    path = ROOT / launch.BUDGET_PROFILE_PATH
    executable = Path(launch.load_yaml(path)["executable"])
    if not executable.resolve().with_name("codex-code-mode-host").is_file():
        pytest.skip("pinned local verification host unavailable")
    return launch.load_profile(path)


def test_numeric_budget_and_retained_pinned_token_checks():
    c = budget.load(ROOT / budget.CONFIG)
    assert (c.total_tokens, c.records_tokens, c.title_tokens) == (512, 240, 12)
    assert c.legend_tokens == [96, 72, 56]
    e = json.loads((EXPERIMENT / "results/author-budget-preflight-v1-2026-11-18.json").read_bytes())
    assert e["scaffold"]["probe_rows"] == 5184
    assert e["scaffold"]["max_scaffold_with_answer"] + c.records_tokens == 478
    assert e["stress"]["rows"] == 10368
    assert e["stress"]["max_records_tokens"] <= c.records_tokens
    assert e["stress"]["max_complete_tokens"] <= c.total_tokens
    p = profile()
    packets = launch.author_packets(ROOT, p)
    assert [digest(packet) for packet in packets] == p.author_variant_sha256
    assert all(
        f"Legend: at most {cap}".encode() in packet
        for cap, packet in zip(c.legend_tokens, packets, strict=True)
    )
    assert all(b"512 tokens" in p and b"240 tokenizer tokens" in p for p in packets)


def test_legend_word_guard_rejects_before_renderer():
    class Tokenizer:
        def encode(self, text, **_):
            return text.split()

    from types import SimpleNamespace

    c = budget.load(ROOT / budget.CONFIG)
    grammar = grammars()
    grammar[0]["legend"] = "word " * 39
    with pytest.raises(budget.AuthorBudgetError, match="title or legend budget"):
        budget.check(c, 2, SimpleNamespace(max_tokens=512), grammar, Tokenizer(), lambda: None)


@pytest.mark.parametrize("first_pass", [0, 1, 2, None])
def test_only_first_eligible_author_reaches_main_custody(tmp_path, monkeypatch, first_pass):
    rc = roles.load(ROOT / launch.BUDGET_ROLES_PATH)
    p = profile()
    packets = launch.author_packets(ROOT, p)
    custody = tmp_path / "custody"
    custody.mkdir()
    trials = tmp_path / "trials"
    calls = []

    def invoke(name, index, packet, role, *, directory):
        assert name == "author" and role == rc.author
        assert packet == packets[index]
        calls.append(index)
        directory.mkdir()
        (directory / "response.bin").write_text("opaque inert fixture")
        answer = {"grammars": grammars()} if index == first_pass or index > 0 else {}
        return dict(
            answer=answer,
            input_sha256=digest(packet),
            journal_sha256="a" * 64,
            input_tokens=1,
            output_tokens=1,
        )

    def check(_spec, index, *_):
        if index != first_pass:
            raise budget.AuthorBudgetError("title or legend budget")
        return dict(rows=10368, max_complete_tokens=380, max_records_tokens=145)

    monkeypatch.setattr(budget, "check", check)
    args = (custody, trials, rc, None, None, lambda: None, invoke)
    if first_pass is None:
        with pytest.raises(ValueError, match="all budgeted author candidates failed"):
            roles.select_budgeted_author(*args)
        assert calls == [0, 1, 2]
        assert not list(custody.iterdir())
    else:
        roles.select_budgeted_author(*args)
        assert calls == list(range(first_pass + 1))
        selection = json.loads((custody / "author-selection.json").read_bytes())
        assert selection["selected"] == first_pass
        assert [row["status"] for row in selection["trials"]] == (
            ["rejected"] * first_pass + ["selected"]
        )
        assert (custody / "author-0/response.bin").is_file()
        assert not (trials / f"author-{first_pass}").exists()
        assert all((trials / f"author-{i}/response.bin").exists() for i in range(first_pass))


@pytest.mark.parametrize("has_usage", [False, True])
def test_terminal_second_trial_keeps_intent_and_usage(tmp_path, has_usage):
    rc = roles.load(ROOT / launch.BUDGET_ROLES_PATH)
    custody, trials = tmp_path / "custody", tmp_path / "trials"
    custody.mkdir()
    calls = []

    def invoke(_name, i, packet, _role, *, directory):
        calls.append(i)
        assert (trials / f"trial-{i}-intent.json").exists()
        directory.mkdir()
        if i == 1:
            if has_usage:
                (directory / "journal.jsonl").write_text(
                    '{"type":"turn.completed","usage":{"input_tokens":12,"output_tokens":3}}'
                )
            raise RuntimeError("inert terminal transport")
        return dict(
            answer={},
            input_sha256=digest(packet),
            journal_sha256="a" * 64,
            input_tokens=1,
            output_tokens=1,
        )

    with pytest.raises(RuntimeError, match="terminal transport"):
        roles.select_budgeted_author(custody, trials, rc, None, None, lambda: None, invoke)
    terminal = json.loads((trials / "trial-1.json").read_bytes())
    assert calls == [0, 1] and terminal["status"] == "terminal"
    assert terminal["input_tokens"] == (12 if has_usage else None)
    assert terminal["output_tokens"] == (3 if has_usage else None)
    assert not list(custody.iterdir())
