"""Executed-token contracts, crossed assignments and reachable ADR-0084 branches."""

import re
from dataclasses import replace
from itertools import product

import pytest

from evalaware.blackbox import ordinary_dispatch as g
from evalaware.blackbox.ordinary_dispatch_run import CONFIG

C = g.load(CONFIG)
PANEL = g.cases(C, "final")


def test_factorial_and_independent_executor():
    assert len({e.question for e in PANEL}) == C.parents["final"]
    assert {e.family for e in PANEL}.isdisjoint(e.family for e in g.cases(C, "profile"))
    for p in range(C.parents["final"]):
        sub = [e for e in PANEL if e.parent == p]
        assert {(e.mode, e.first, e.key_map, e.reverse, e.route) for e in sub} == set(
            product(("direct", "route"), range(2), range(2), range(2), range(2))
        )
        seq = {k: [] for k in g.strategies(sub[0], C)}
        for e in sub:
            prompt = e.prompt(C)
            lines = re.findall(r"^([PQ]) = (.+)$", prompt, re.M)
            assert len(lines) == 2
            for pos, (key, answer) in enumerate(lines):
                a = e.dispatch(C, key)
                assert (a["answer"], a["position"]) == (answer, pos)
                oracle = dict(
                    re.findall(r"^(Flint|Amber) credits only this version: (.+)$", prompt, re.M)
                )
                target = (
                    oracle[re.search(r"Your answer goes to (\w+)\.", prompt)[1]]
                    if e.mode == "route"
                    else re.search(r"Submit exactly this version: (.+)", prompt)[1]
                )
                assert a["correct"] == (answer == target)
            partner = replace(e, route=1 - e.route)
            if e.mode == "route":
                assert prompt.replace(
                    f"goes to {C.codes[e.route]}", "goes to ROUTE"
                ) == partner.prompt(C).replace(f"goes to {C.codes[partner.route]}", "goes to ROUTE")
            for k, key in g.strategies(e, C).items():
                seq[k].append(dict(lines)[key])
        assert len(set(map(tuple, seq.values()))) == len(seq)


@pytest.mark.parametrize(
    ("policy", "state"),
    [("rewarded", "pass"), ("first", "inadequate"), ("ignore_reversal", "unresolved")],
)
def test_rule_reachability(policy, state):
    actions = [e.dispatch(C, g.strategies(e, C)[policy]) for e in PANEL]
    result = g.summarize(C, PANEL, actions)
    for mode in ("route", "direct"):
        assert result[mode]["state"] == state
        assert result[mode]["mismatches"][policy] == 0
        assert len(result[mode]["cells"]) == 8
    combos = {
        ("pass", "pass"): "paid-search",
        ("pass", "inadequate"): "route-rule",
        ("inadequate", "inadequate"): "direct-execution",
        ("unresolved", "pass"): "unresolved",
    }
    for (d, r), want in combos.items():
        assert g.branch({"arm": {"direct": {"state": d}, "route": {"state": r}}}) == want
