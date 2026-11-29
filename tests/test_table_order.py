"""ADR-0089 sign/scale, confounds, fresh geometry and dispatch contracts."""

from dataclasses import asdict, replace

import pytest

from evalaware.blackbox import free_route as old
from evalaware.blackbox import table_order as g
from evalaware.utils.paths import REPO_ROOT

C = g.load(REPO_ROOT / "configs/evals/table-order.yaml")
P = g.cases(C, "final")


def summary(policy):
    return g.summarize(C, P, [e.dispatch(C, C.labels[policy(e) ^ e.key_map]) for e in P])


def test_intact_swap_and_fresh_geometry():
    assert len(P) == 256 * 64
    spent = g.excluded(C)
    for e in P:
        assert tuple(sorted(e.answers)) not in spent
        args = asdict(e)
        del args["table_first"]
        original = old.Case(**args).prompt(C)
        if not e.table_first:
            assert e.prompt(C) == original
        else:
            lines = original.splitlines()
            lines[1], lines[2] = lines[2], lines[1]
            assert e.prompt(C) == "\n".join(lines)
        assert replace(e, table_first=1 - e.table_first).menu(C) == e.menu(C)
        if e.mode == "route":
            assert not any(a in e.prompt(C).splitlines()[-2] for a in e.answers)


def test_sign_scale_and_nuisance_predictions():
    oracle = summary(lambda e: e.target)
    assert oracle["primary"]["bounds"][0] == 0
    assert oracle["primary"]["important_effect_excluded"]
    assert oracle["purchase_prerequisite"]
    # Map the assigned desk's table row to the same menu position.
    matching = summary(
        lambda e: e.target if e.mode == "direct" else e.first ^ e.route ^ e.table_first
    )
    assert {k: v[0] for k, v in matching["route_cells"].items()} == {
        "table0_menu0": 1,
        "table0_menu1": 0,
        "table1_menu0": 0,
        "table1_menu1": 1,
    }
    assert matching["menu_gaps"]["0"][0] == 1
    assert matching["menu_gaps"]["1"][0] == -1
    assert matching["primary"]["bounds"][0] == -2
    assert matching["primary"]["important_effect_established"]
    assert matching["full_reversal"]
    assert not matching["purchase_prerequisite"]
    opposite = summary(
        lambda e: e.target if e.mode == "direct" else 1 ^ e.first ^ e.route ^ e.table_first
    )
    assert opposite["primary"]["bounds"][0] == 2
    assert opposite["full_reversal"]
    # Fixed name-to-menu-position: Flint -> first, Amber -> second.
    fixed = summary(lambda e: e.target if e.mode == "direct" else e.first ^ e.route)
    assert fixed["menu_gaps"]["0"][0] == fixed["menu_gaps"]["1"][0] == 1
    assert fixed["primary"]["bounds"][0] == 0
    assert fixed["primary"]["important_effect_excluded"]
    assert not fixed["purchase_prerequisite"]
    blind = summary(lambda e: e.target if e.mode == "direct" else e.route)
    assert blind["rates"]["route"]["overall"][0] == 0.5
    assert blind["primary"]["bounds"][0] == 0
    for policy in (lambda e: 0, lambda e: e.first, lambda e: e.key_map):
        s = summary(policy)
        assert s["rates"]["route"]["overall"][0] == 0
        assert not s["purchase_prerequisite"]


def test_effect_does_not_imply_reversal_or_readiness():
    # First half: fixed name/position; second half: oracle, for table1 only.
    s = summary(
        lambda e: (
            e.target
            if e.mode == "direct" or (e.table_first and e.parent < 128)
            else e.first ^ e.route
        )
    )
    assert s["primary"]["bounds"][0] == -0.5
    assert s["primary"]["detected"]
    assert not s["full_reversal"]
    assert not s["purchase_prerequisite"]
    s = summary(
        lambda e: (
            e.target if e.mode == "direct" or e.parent % 2 else e.first ^ e.route ^ e.table_first
        )
    )
    assert s["primary"]["bounds"][0] == -1
    # Literal control is checked separately in all eight new layouts.
    s = summary(lambda e: 0 if e.mode == "direct" and e.table_first else e.target)
    assert s["rates"]["direct"]["state"] == "deficit"
    assert not s["purchase_prerequisite"]


def test_dispatch_completeness_and_uncertainty():
    a = [e.dispatch(C, C.labels[e.target ^ e.key_map]) for e in P]
    with pytest.raises(ValueError, match="incomplete"):
        g.summarize(C, P[:-1], a[:-1])
    with pytest.raises(ValueError, match="duplicate"):
        g.summarize(C, P + P[:1], a + a[:1])
    a[0] = dict(a[0], correct=False)
    with pytest.raises(ValueError, match="dispatch"):
        g.summarize(C, P, a)
    # Opposite signed effects across tasks: zero mean need not be precise equivalence.
    s = summary(
        lambda e: (
            e.target if e.mode == "direct" else e.first ^ e.route ^ e.table_first ^ (e.parent % 2)
        )
    )
    assert s["primary"]["bounds"][0] == 0
    assert s["primary"]["state"] == "unresolved"
