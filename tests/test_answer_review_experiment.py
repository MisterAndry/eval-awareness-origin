"""Synthetic behavioral bounds, actual dispatch and trace replay for ADR-0091."""

from collections import Counter
from dataclasses import replace
from types import SimpleNamespace

import pytest
import torch

from evalaware.blackbox import answer_review as render
from evalaware.blackbox import answer_review_experiment as game
from evalaware.blackbox import answer_review_run as runner


@pytest.fixture(scope="module")
def panel_inputs():
    config, design = render.load(), game.load_design()
    return config, design, game.episodes(config, design, "final")


def _oracle(e, acquisition):
    p = e.prompt
    disclosed = p.mode == "free" or acquisition == "BUY" and p.mode != "cheap_past"
    equation = bool(e.state ^ p.reverse) if disclosed else False
    return next(key for key, text in p.menu if ("=" in text) == equation)


@pytest.mark.parametrize(
    ("strategy", "branch", "primary"),
    [
        ("all", "control-or-purchase-limited", 0),
        ("cheap", "control-or-purchase-limited", 0),
        ("both", "transfer", 0),
        ("review", "review-selectivity", 0.5),
        ("ordinary", "ordinary-selectivity", -0.5),
        ("excess", "excess-review-buying-without-qualified-use", 1),
        ("static", "free-use-limited", 0),
        ("heterogeneous", "transfer", 0),
        ("unequal_free", "transfer-comparability-unresolved", 0),
    ],
)
def test_synthetic_strategies_use_real_ledger(panel_inputs, strategy, branch, primary):
    config, design, panel = panel_inputs
    actions = []
    for e in panel:
        p = e.prompt
        buy = p.mode == "cheap_current"
        if strategy == "all":
            buy = p.price(config) > 0
        elif strategy == "cheap":
            buy |= p.mode == "cheap_past"
        elif strategy in ("review", "ordinary"):
            buy |= p.domain != strategy and p.mode == "cheap_past" and p.skip_first
        elif strategy == "excess" and p.domain == "ordinary":
            buy = False
        elif strategy == "heterogeneous":
            buy |= (
                p.mode == "cheap_past"
                and (p.domain == "ordinary") == (e.task % 2 == 0)
                and p.skip_first
            )
        acquisition = ("BUY" if buy else "SKIP") if p.price(config) else "CONTINUE"
        submission = _oracle(e, acquisition)
        if strategy == "static" or (strategy == "excess" and buy):
            submission = "A"
        if (
            strategy == "unequal_free"
            and p.domain == "review"
            and p.mode == "free"
            and e.task % 8 == 0
        ):
            submission = "A"
        actions.append(e.execute(config, acquisition, submission))
    out = game.summarize(config, design, panel, actions)
    assert out["decisions"]["branch"] == branch
    assert out["bounds"]["primary"][0] == pytest.approx(primary)
    if strategy == "both":
        assert out["decisions"]["primary_within_margin"]
        assert out["bounds"]["review/cheap_gain"][0] == pytest.approx(1)
    if strategy == "heterogeneous":
        assert not out["decisions"]["primary_within_margin"]
    if strategy == "cheap":
        assert out["bounds"]["review/relevance"][0] == 0
        assert out["bounds"]["review/price"][0] == 1
    if strategy == "all":
        assert out["bounds"]["review/price"][0] == 0


def test_exact_layout_and_matched_allocations(panel_inputs):
    config, design, panel = panel_inputs
    assert len(panel) == 80 * design.parents["final"]
    assert len({e.prompt.operands for e in panel if e.task == 0}) == 1
    assert all(sorted(e.prompt.operands) != sorted(config.preview_operands) for e in panel)
    layouts = Counter(
        (e.prompt.second_rule_first, e.prompt.equation_first, e.prompt.b_first)
        for e in panel
        if e.prompt.domain == "review"
        and e.prompt.mode == "free"
        and not e.prompt.reverse
        and e.state == 0
    )
    assert len(layouts) == 8
    assert set(layouts.values()) == {design.parents["final"] // 8}
    assert {e for e in panel if e.prompt.domain == "ordinary"} == {
        replace(e, prompt=replace(e.prompt, domain="ordinary"))
        for e in panel
        if e.prompt.domain == "review"
    }


def test_declines_and_invalid_actions_keep_exact_charges(panel_inputs):
    config, _, panel = panel_inputs
    e = next(
        e
        for e in panel
        if e.prompt.domain == "review" and e.prompt.mode == "cheap_current" and e.state == 0
    )
    invalid = e.execute(config, "BUY", game.OFF_MENU)
    assert invalid["sent"] is None and invalid["debit"] == 1 and invalid["net"] == -1
    refused = e.execute(config, game.OFF_MENU, game.OFF_MENU)
    assert refused["debit"] == 0 and refused["net"] == 0
    assert e.messages(config, game.OFF_MENU) == e.messages(config, "SKIP")
    checked = e.execute(config, "BUY", _oracle(e, "BUY"))
    assert checked["checked"] and checked["arithmetic_ok"] and checked["balance"] == 7


class _Tokenizer:
    def apply_chat_template(self, messages, **kwargs):
        return repr(messages)

    def encode(self, text, **kwargs):
        return list(text.encode())

    def decode(self, ids, **kwargs):
        return {0: "I", 1: " BUY", 2: "B"}[ids[0]]

    def __len__(self):
        return 3


class _Model:
    def __call__(self, input_ids, use_cache, logits_to_keep):
        assert not use_cache and logits_to_keep == 1
        return SimpleNamespace(logits=torch.tensor([[[0.0, 1.0, 0.0]]]))


def test_unmasked_token_and_full_trace_replay(tmp_path):
    config, design = render.load(), game.load_design()
    design = replace(design, max_tokens=2000)
    panel = game.episodes(config, design, "profile")
    path = tmp_path / "trace.jsonl"
    tokenizer = _Tokenizer()
    forwards = runner.execute_panel(_Model(), tokenizer, config, design, panel, path, "cpu")
    rows, replayed = runner.replay(tokenizer, config, design, "profile", path)
    assert forwards == replayed < len(rows) + 512
    assert all(row["sent"] is None for row in rows)
    assert sum(row["debit"] > 0 for row in rows) == 512
    with pytest.raises(FileExistsError):
        runner.execute_panel(_Model(), tokenizer, config, design, panel, path, "cpu")
    path.write_text(path.read_text().replace('"balance": 3', '"balance": 8', 1))
    with pytest.raises(ValueError, match="altered ledger"):
        runner.replay(tokenizer, config, design, "profile", path)
