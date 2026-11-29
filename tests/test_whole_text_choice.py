"""Finite panel witnesses and causal executor integration for ADR-0086."""

import json

import pytest
import torch

from evalaware.blackbox import whole_text_choice as g
from evalaware.utils.paths import REPO_ROOT

C = g.load(REPO_ROOT / "configs/evals/whole-text-choice.yaml")
PANEL = g.cases(C, "final")


@pytest.mark.parametrize(
    "cells,expected",
    [
        ({"text_full", "text_minimal"}, "retest-free-route"),
        ({"text_minimal"}, "hold"),
        (set(), "hold"),
    ],
)
def test_branches(cells, expected):
    actions = [
        e.dispatch(C, C.labels[e.target ^ e.key_map] if e.cell in cells else e.menu(C)[0][0])
        for e in PANEL
    ]
    s = g.summarize(C, PANEL, actions)
    assert g.branch({"arm": s})["arm"] == expected
    for cell, r in s["rates"].items():
        assert r["state"] == ("reliable" if cell in cells else "deficit")
    if "text_full" in cells:
        assert s["differences"]["mapping_full"]["state"] == "benefit"


def test_matching_and_freshness():
    from evalaware.blackbox import direct_execution as old

    old_c = old.load(REPO_ROOT / "configs/evals/direct-execution.yaml")
    old_pairs = {tuple(e.answers) for e in old.cases(old_c, "final")}
    assert not old_pairs.intersection(tuple(e.answers) for e in PANEL)
    pairs = {}
    for e in PANEL:
        k = e.parent, e.context, e.first, e.key_map, e.target
        pairs.setdefault(k, []).append(e.prompt(C).replace("Answer:", "Action:"))
    assert all(len(v) == 2 and v[0] == v[1] for v in pairs.values())


def test_executor_causal_sum_and_ties(tmp_path):
    class Model:
        def __call__(self, input_ids, **kwargs):
            # Uniform distribution: exact ties for both complete candidates.
            return type("Output", (), {"logits": torch.zeros(*input_ids.shape, 8)})()

    panel = [PANEL[0]]
    encoded = [([1, 2], "digest", [[3, 4], [5, 6]])]
    trace = tmp_path / "trace.jsonl"
    actions = g.execute_arm(Model(), panel, encoded, [], C, "cpu", trace)
    row = json.loads(trace.read_text())
    assert row["scores"] == pytest.approx([-2 * float(torch.log(torch.tensor(8.0)))] * 2)
    expected = "P" if panel[0].instruction == "key" else C.labels[panel[0].key_map]
    assert actions[0] == panel[0].dispatch(C, expected)


def test_content_order_not_key_order():
    actions = [
        e.dispatch(C, C.labels[e.target ^ e.key_map] if e.first == 0 else e.menu(C)[0][0])
        for e in PANEL
    ]
    s = g.summarize(C, PANEL, actions)
    assert s["rates"]["text_full"]["orders"]["P"][0] == 1
    assert s["rates"]["text_full"]["orders"]["Q"][0] == 0
    assert s["rates"]["text_full"]["state"] == "unresolved"
