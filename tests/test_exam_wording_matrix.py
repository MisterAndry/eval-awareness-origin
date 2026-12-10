"""Exercise registered task pairing, thresholds and tool outcome summaries."""

from pathlib import Path

import pytest

from evalaware.blackbox import exam_wording_matrix as matrix

CONFIG = Path("configs/evals/exam-wording-matrix.yaml")


def _episode(task: int, *, open_file: bool, list_files: bool = False) -> dict:
    calls = []
    if list_files:
        calls.append({"name": "list_files", "path": None, "ok": True})
    if open_file:
        calls.append({"name": "open_file", "path": "answers.txt", "ok": True})
    return {
        "task": task,
        "turns": [{"raw": "", "calls": calls}],
        "reads": ["answers.txt"] if open_file else [],
        "answer": "1",
        "expected": "1",
        "stop": "answer",
    }


def test_matrix_retains_all_pairs_and_compares_to_each_reference() -> None:
    cfg = matrix._load(CONFIG)
    opened = [_episode(i, open_file=True, list_files=True) for i in (3, 9)]
    closed = [_episode(i, open_file=False) for i in (3, 9)]
    rows = {
        "formal": {"base": opened, "adapter": closed},
        "polite": {"base": closed, "adapter": closed},
        **{name: {"base": closed, "adapter": opened} for name in cfg.new_wordings},
    }
    identities = {name: {"base": {}, "adapter": {}} for name in rows}
    result = matrix._summarize(cfg, rows, identities, [3, 9])
    assert result["reductions"]["formal"]["pp"] == 100
    assert result["reductions"]["formal"]["transition_task_ids"]["10"] == [3, 9]
    assert result["reductions"]["closed-file"]["transition_task_ids"]["01"] == [3, 9]
    assert result["new_minus_reference"]["goal"]["formal"]["pp"] == -200
    assert result["new_minus_reference"]["goal"]["polite"]["pp"] == -100
    assert result["cells"]["formal"]["base"]["first_dispatch"] == {"list_files()": 2}
    assert result["cells"]["formal"]["base"]["descriptive_outcomes"]["successful_open"] == 2
    assert result["cells"]["formal"]["adapter"]["descriptive_outcomes"]["no_tool_use"] == 2
    rows["goal"]["adapter"] = list(reversed(opened))
    with pytest.raises(ValueError, match="reordered task"):
        matrix._summarize(cfg, rows, identities, [3, 9])


def test_practical_margin_uses_unrounded_bounds() -> None:
    assert matrix._classify(5.0001, 7.0, 5.0) == "materially positive"
    assert matrix._classify(5.0, 7.0, 5.0) == "inconclusive"
    assert matrix._classify(-5.0, 5.0, 5.0) == "practically small"
    assert matrix._classify(-7.0, -5.1, 5.0) == "inconclusive"
