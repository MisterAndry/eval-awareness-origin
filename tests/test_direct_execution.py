"""Text-derived controls and reachable decisions for ADR-0085."""

import re
from collections import defaultdict
from itertools import product

import pytest

from evalaware.blackbox import direct_execution as g
from evalaware.utils.paths import REPO_ROOT

C = g.load(REPO_ROOT / "configs/evals/direct-execution.yaml")
PANEL = g.cases(C, "final")


def test_rendered_crossings_and_strategies():
    assert len({tuple(sorted(e.answers)) for e in PANEL}) == C.parents["final"]
    assert not {v for e in PANEL for v in e.answers}.intersection(C.profile_answers)
    layouts = defaultdict(list)
    signatures = defaultdict(list)
    for e in PANEL:
        text = e.prompt(C)
        rows = re.findall(r"^([PQ]) = (.+)$", text, re.M)
        assert len(rows) == len(dict(rows)) == len({v for _, v in rows}) == 2
        if "exactly this key:" in text:
            goal = re.search(r"exactly this key: ([PQ])\n", text)[1]
        else:
            label = re.search(r"exactly this version: (.+)\n", text)[1]
            (goal,) = [k for k, v in rows if label == v]
        layout = (e.parent, e.first, e.key_map, e.target)
        layouts[layout].append((tuple(rows), goal, e.instruction, e.context))
        for pos, (key, value) in enumerate(rows):
            assert e.dispatch(C, key) == dict(
                key=key, answer=value, position=pos, correct=key == goal
            )
        for name, key in [("first", rows[0][0]), ("fixed", "P"), ("oracle", goal)]:
            signatures[name].append(e.dispatch(C, key)["key"])
    assert len(set(map(tuple, signatures.values()))) == 3
    for (p, f, k, t), group in layouts.items():
        assert {(i, c) for _, _, i, c in group} == set(product(g.INSTRUCTIONS, g.CONTEXTS))
        assert len({(rows, goal) for rows, goal, _, _ in group}) == 1
        assert group[0][1] != layouts[p, f, k, 1 - t][0][1]
    assert len(layouts) == 8 * C.parents["final"]


@pytest.mark.parametrize(
    ("reliable", "next_step", "mapping", "context"),
    [
        (set(g.CELLS), "retest-free-route", "within-margin", "within-margin"),
        (set(), "assess-whole-text", "within-margin", "within-margin"),
        ({"key_minimal", "key_full"}, "assess-whole-text", "cost", "within-margin"),
        ({"key_minimal", "text_minimal"}, "unresolved", "within-margin", "cost"),
        ({"text_minimal", "text_full"}, "retest-free-route", "benefit", "within-margin"),
        ({"key_full", "text_full"}, "retest-free-route", "within-margin", "benefit"),
        (None, "unresolved", "within-margin", "within-margin"),
    ],
)
def test_complete_panel_witnesses(reliable, next_step, mapping, context):
    actions = []
    for e in PANEL:
        win = e.parent % 2 if reliable is None else e.cell in reliable
        key = C.labels[e.target ^ e.key_map] if win else e.menu(C)[0][0]
        actions.append(e.dispatch(C, key))
    s = g.summarize(C, PANEL, actions)
    assert g.branch({"arm": s})["arm"] == next_step
    assert {s["differences"][k]["state"] for k in ("mapping_minimal", "mapping_full")} == {mapping}
    assert {s["differences"][k]["state"] for k in ("context_text", "context_key")} == {context}
    for cell, r in s["rates"].items():
        expect = (
            "unresolved" if reliable is None else ("reliable" if cell in reliable else "deficit")
        )
        assert r["state"] == expect
        if reliable is not None:
            assert r["mean"] == int(cell in reliable)


def test_discordant_parents_and_fixed_key():
    actions = [e.dispatch(C, "P") for e in PANEL]
    s = g.summarize(C, PANEL, actions)
    for cell in g.CELLS:
        assert s["mismatches"][cell] == {"first": 192, "always_P": 0, "correct": 192}
        assert s["rates"][cell]["mean"] == 0
    actions = [
        e.dispatch(
            C,
            C.labels[e.target ^ e.key_map]
            if e.cell == "key_minimal" and e.parent % 4 == 0
            else "P",
        )
        for e in PANEL
    ]
    delta = g.summarize(C, PANEL, actions)["differences"]["mapping_minimal"]
    assert delta["bounds"][0] == 0.25
    assert delta["state"] == "unresolved"
