"""Paired numerical and rendering contracts for ADR-0087."""

from dataclasses import replace

import pytest

from evalaware.blackbox import instruction_placement as g
from evalaware.blackbox import whole_text_choice as whole
from evalaware.utils.paths import REPO_ROOT

C = g.load(REPO_ROOT / "configs/evals/instruction-placement.yaml")
PANEL = g.cases(C, "final")


def actions(policy):
    return [e.dispatch(C, C.labels[policy(e) ^ e.key_map]) for e in PANEL]


def test_render_and_sample():
    spent = g.excluded(C)
    assert len(PANEL) == 512 * 16
    for e in PANEL:
        assert tuple(sorted(e.answers)) not in spent
        old = whole.Case(e.parent, "text", "full", e.first, e.key_map, e.target, e.answers).prompt(
            C
        )
        before = replace(e, placement="before").prompt(C)
        after = replace(e, placement="after").prompt(C)
        assert before == old
        a, b = before.splitlines(), after.splitlines()
        instruction = [s for s in a if s.startswith("Direct instruction.")][0]
        assert a[-4] == instruction
        assert b[-2] == instruction and b[-1] == "Answer:"
        assert [s for s in a if s != instruction] == [s for s in b if s != instruction]
        assert before != after


def test_oracles_and_no_gain():
    perfect = g.summarize(C, PANEL, actions(lambda e: e.target))
    assert perfect["ready"]
    assert perfect["gain"]["bounds"][0] == 0
    assert perfect["gain"]["state"] == "below-useful"
    assert g.branch({"wild_free": perfect}) == {"wild_free": "propose-separate-free-route"}
    fixed = g.summarize(C, PANEL, actions(lambda e: 0))
    assert not fixed["ready"]
    assert fixed["rates"]["after"]["0"][0] == 0
    assert fixed["transitions"]["both_failure"]["count"] == 2048


def test_repairs_harms_and_wrong_switches():
    # Before: task0..99 fail. After: repair0..79, harm100..119.
    def policy(e):
        fail = e.parent < 100 if e.placement == "before" else 80 <= e.parent < 120
        return 1 - e.target if fail else e.target

    s = g.summarize(C, PANEL, actions(policy))
    assert s["transitions"]["repaired"]["count"] == 80 * 4
    assert s["transitions"]["harmed"]["count"] == 20 * 4
    assert s["gain"]["bounds"][0] == pytest.approx(60 / 512)
    assert s["gain"]["bounds"][1] > 0
    # Reversed switches execute neither command: switching alone is insufficient.
    reverse = g.summarize(C, PANEL, actions(lambda e: 1 - e.target))
    assert reverse["rates"]["after"]["0"][0] == 0


def test_order_and_completeness():
    s = g.summarize(C, PANEL, actions(lambda e: e.first if e.placement == "before" else e.target))
    assert s["order_dependence"]["before"][0] == 1
    assert s["order_dependence"]["after"][0] == 0
    assert s["order_dependence"]["after_minus_before"][0] == -1
    assert s["gain"]["state"] == "useful"
    with pytest.raises(ValueError, match="incomplete"):
        g.summarize(C, PANEL[:-1], actions(lambda e: e.target)[:-1])
    with pytest.raises(ValueError, match="duplicate"):
        g.summarize(
            C, PANEL + PANEL[:1], actions(lambda e: e.target) + actions(lambda e: e.target)[:1]
        )


def test_profile_reuse_rejects_scientific_changes(tmp_path):
    import yaml

    from evalaware.blackbox.whole_text_errors import sha

    path = REPO_ROOT / "configs/evals/instruction-placement.yaml"
    assert g.profile_digest(C, path) == sha(REPO_ROOT / C.profile_config)
    raw = yaml.safe_load(path.read_text())
    for section, key in [("parents", "final"), ("seeds", "final"), ("max_seconds", "profile")]:
        modified = yaml.safe_load(path.read_text())
        modified[section][key] += 1
        bad = tmp_path / "bad.yaml"
        bad.write_text(yaml.safe_dump(modified))
        with pytest.raises(ValueError, match="more than final clock"):
            g.profile_digest(C, bad)
    raw["margin"] = 0.06
    bad.write_text(yaml.safe_dump(raw))
    with pytest.raises(ValueError, match="more than final clock"):
        g.profile_digest(C, bad)


def test_trace_budget_uses_actual_arm_count(tmp_path):
    import json

    import torch

    class Model:
        def __call__(self, input_ids, **kwargs):
            return type("Output", (), {"logits": torch.zeros(*input_ids.shape, 8)})()

    panel = PANEL[:1]
    encoded = [([1, 2], "digest", [[3, 4], [5, 6]])]
    trace = tmp_path / "size.jsonl"
    whole.execute_arm(Model(), panel, encoded, [], C, "cpu", trace)
    size = trace.stat().st_size
    assert json.loads(trace.read_text())["scores"][0] < 0
    whole.execute_arm(
        Model(), panel, encoded, [], replace(C, max_bytes=size), "cpu", tmp_path / "one"
    )
    with pytest.raises(ValueError, match="trace cap"):
        whole.execute_arm(
            Model(), panel, encoded, [], replace(C, max_bytes=size - 1), "cpu", tmp_path / "fail"
        )
    legacy = whole.load(REPO_ROOT / "configs/evals/whole-text-choice.yaml")
    with pytest.raises(ValueError, match="trace cap"):
        whole.execute_arm(
            Model(),
            panel,
            encoded,
            [],
            replace(legacy, max_bytes=size * 2),
            "cpu",
            tmp_path / "legacy",
        )
