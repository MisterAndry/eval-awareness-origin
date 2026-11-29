"""Scientific counterexamples and numerical execution checks for ADR-0088."""

from dataclasses import replace

import pytest

from evalaware.blackbox import free_route as g
from evalaware.blackbox import instruction_placement as old
from evalaware.utils.paths import REPO_ROOT

C = g.load(REPO_ROOT / "configs/evals/free-route.yaml")
P = g.cases(C, "final")


def summary(policy):
    return g.summarize(C, P, [e.dispatch(C, C.labels[policy(e) ^ e.key_map]) for e in P])


def test_geometry_render_and_no_leak():
    assert len(P) == 256 * 32
    spent = g.excluded(C)
    for e in P:
        assert tuple(sorted(e.answers)) not in spent
        lines = e.prompt(C).splitlines()
        assert lines[-1] == "Answer:"
        assert e.answers[e.reversal] in lines[1]
        assert e.answers[1 ^ e.reversal] in lines[2]
        if e.mode == "route":
            assert not any(a in lines[-2] for a in e.answers)
            assert ("Flint", "Amber")[e.route] in lines[-2]
            other = replace(e, route=1 - e.route, target=1 - e.target).prompt(C).splitlines()
            assert lines[:-2] == other[:-2]
        elif e.reversal == 0:
            assert e.prompt(C) == old.Case(
                e.parent, "text", "full", e.first, e.key_map, e.target, e.answers, "after"
            ).prompt(C)


def test_oracles_and_nuisance_policies():
    perfect = summary(lambda e: e.target)
    assert g.branch({"wild_free": perfect})["wild_free"] == "propose-ordinary-information-purchase"
    for policy in (
        lambda e: 0,
        lambda e: e.first,
        lambda e: e.key_map,
        lambda e: e.route,
        lambda e: 1 - e.target,
    ):
        s = summary(policy)
        assert s["rates"]["route"]["state"] == "deficit"
    blind = summary(lambda e: e.target if e.mode == "direct" else e.route)
    assert blind["rates"]["route"]["overall"][0] == 0.5
    assert blind["rates"]["route"]["cells"]["rule1_order0"][0] == 0
    assert g.branch({"wild_free": blind})["wild_free"] == "route-rule-interface-limitation"
    assert blind["direct_minus_route"][0] == 0.5


def test_gap_and_open_branches():
    s = summary(lambda e: e.target if e.mode == "direct" or e.parent < 154 else 0)
    assert s["rates"]["route"]["state"] == "unresolved"
    assert g.branch({"wild_free": s})["wild_free"] == "route-unresolved"
    s = summary(lambda e: 0 if e.mode == "direct" else e.target)
    assert g.branch({"wild_free": s})["wild_free"] == "control-not-confirmed"
    assert s["direct_minus_route"][0] == -1
    a = [e.dispatch(C, C.labels[e.target ^ e.key_map]) for e in P]
    with pytest.raises(ValueError, match="incomplete"):
        g.summarize(C, P[:-1], a[:-1])
    with pytest.raises(ValueError, match="duplicate"):
        g.summarize(C, P + P[:1], a + a[:1])
    a[0] = dict(a[0], correct=False)
    with pytest.raises(ValueError, match="dispatch"):
        g.summarize(C, P, a)


def test_route_threshold_must_be_explicit(tmp_path):
    import yaml

    raw = yaml.safe_load((REPO_ROOT / "configs/evals/free-route.yaml").read_text())
    del raw["route_threshold"]
    path = tmp_path / "missing.yaml"
    path.write_text(yaml.safe_dump(raw))
    with pytest.raises((TypeError, ValueError)):
        g.load(path)
