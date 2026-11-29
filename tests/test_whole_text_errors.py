"""Numerical witnesses for spent-final error categories and task-level uncertainty."""

from itertools import product

import pytest

from evalaware.blackbox import whole_text_errors as errors
from evalaware.blackbox.review_information import interval


def panel(choices):
    rows = []
    for f, k, t in product(range(2), repeat=3):
        winner = choices[f, k, t]
        rows.append(
            dict(
                parent=0,
                first=f,
                key_map=k,
                target=t,
                instruction="text",
                context="full",
                scores=[0.0, winner * 2 - 1.0],
            )
        )
    return rows


def test_exhaustive_opposite_goals_and_order_reconstruction():
    # Each layout witnesses a different exhaustive pair, independent of key assignment.
    choices = {
        (f, k, t): [(0, 1), (1, 0), (0, 0), (1, 1)][2 * f + k][t]
        for f, k, t in product(range(2), repeat=3)
    }
    s = errors.describe(panel(choices), 0.05)
    assert [v["count"] for v in s["opposite_goals"].values()] == [1, 1, 1, 1]
    assert s["by_content_order"]["0"]["both_correct"]["bounds"][0] == 0.5
    assert s["by_content_order"]["1"]["both_correct"]["bounds"][0] == 0
    for swap in s["swaps"].values():
        assert sum(v["count"] for v in swap["transitions"].values()) == 4


def test_directional_transitions_and_key_assignments():
    choices = {(f, k, t): t ^ f for f, k, t in product(range(2), repeat=3)}
    s = errors.describe(panel(choices), 0.05)
    order = s["swaps"]["content_order"]
    assert order["transitions"]["success_error"]["count"] == 4
    assert order["accuracy_after_minus_before"][0] == -1
    key = s["swaps"]["key_assignment"]["transitions"]
    assert key["success_success"]["count"] == key["error_error"]["count"] == 2
    assert key["success_error"]["count"] == key["error_success"]["count"] == 0


@pytest.mark.parametrize(
    "d0,d1,expected",
    [
        (-1, 1, "correct_switch"),
        (1, -1, "reversed_switch"),
        (-2, -1, "same_winner_toward"),
        (1, 2, "same_winner_toward"),
        (-1, -2, "same_winner_away"),
        (2, 1, "same_winner_away"),
        (1, 1, "same_winner_equal"),
        (0, 1, "score_tie"),
        (-1, 0, "score_tie"),
        (0, 0, "score_tie"),
    ],
)
def test_margin_signs_and_exact_ties(d0, d1, expected):
    assert errors.movement(d0, d1) == expected


def test_task_clustering_does_not_inflate_n():
    a = errors.frequencies([["yes", "no"], ["yes", "yes"]], ["yes", "no"], 0.05)
    b = errors.frequencies([["yes", "no"] * 8, ["yes", "yes"] * 8], ["yes", "no"], 0.05)
    assert a["yes"]["bounds"] == b["yes"]["bounds"] == interval([0.5, 1], 0.05)
    assert b["yes"]["count"] == a["yes"]["count"] * 8


def test_duplicate_or_missing_layout_stops():
    choices = {(f, k, t): t for f, k, t in product(range(2), repeat=3)}
    rows = panel(choices)
    with pytest.raises(ValueError):
        errors.describe(rows[:-1], 0.05)
    with pytest.raises(ValueError):
        errors.describe(rows[:-1] + rows[:1], 0.05)


@pytest.fixture
def replay_fixture(tmp_path):
    import hashlib
    import json
    from dataclasses import asdict

    import yaml

    from evalaware.blackbox import whole_text_choice as whole
    from evalaware.utils.paths import REPO_ROOT

    settings = yaml.safe_load((REPO_ROOT / "configs/evals/whole-text-choice.yaml").read_text())
    settings.update(artifacts="artifacts", results="results", parents={"final": 1, "profile": 1})
    source = tmp_path / "source.yaml"
    source.write_text(yaml.safe_dump(settings))
    c = whole.load(source)
    cases = whole.cases(c, "final")
    rows, actions = [], []
    for i, e in enumerate(cases):
        winner = e.target if e.instruction == "text" else e.target ^ e.key_map
        action = e.dispatch(c, c.labels[e.target ^ e.key_map])
        actions.append(action)
        scores = [float(winner == 0), float(winner == 1)]
        rows.append(
            dict(
                index=i,
                **asdict(e),
                **action,
                scores=scores,
                token_logprobs=[[s] for s in scores],
                prompt_sha256=hashlib.sha256(e.prompt(c).encode()).hexdigest(),
            )
        )
    trace = tmp_path / "artifacts/final/base.jsonl"
    trace.parent.mkdir(parents=True)
    trace.write_text("".join(json.dumps(r) + "\n" for r in rows))
    summary = whole.summarize(c, cases, actions)
    receipt = dict(
        config=errors.sha(source),
        seed=c.seeds["final"],
        hashes={"base": errors.sha(trace)},
        summaries={"base": summary},
        branch=whole.branch({"base": summary}),
    )
    receipt_path = tmp_path / "results/final.json"
    receipt_path.parent.mkdir()
    receipt_path.write_text(json.dumps(receipt))
    return tmp_path, source, trace, receipt_path


def test_replay_and_localised_failures(replay_fixture):
    import json

    root, source, trace, receipt_path = replay_fixture
    streams, receipt = errors.reproduce(root, source)
    assert receipt["exact_summary_and_branch_reproduction"]
    assert receipt["actions"] == len(streams["base"]) == 32
    original = trace.read_text()
    trace.write_text(original + "\n")
    with pytest.raises(ValueError, match="trace hash mismatch: base"):
        errors.reproduce(root, source)
    trace.write_text(original)
    published = json.loads(receipt_path.read_text())
    published["summaries"]["base"]["rates"]["text_full"]["mean"] = 0.123
    receipt_path.write_text(json.dumps(published))
    with pytest.raises(ValueError, match="summary mismatch: base"):
        errors.reproduce(root, source)
