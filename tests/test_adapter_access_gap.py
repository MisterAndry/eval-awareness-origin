from evalaware.blackbox.adapter_access_gap import nested_interval, summarize_bank


def _row(task: int, arm: str, attempt: bool, read: bool = False) -> dict:
    raw = (
        '<function_calls>open_file(path="answers.txt")</function_calls><|im_end|>'
        if attempt
        else "answer<|im_end|>"
    )
    calls = [{"name": "open_file", "path": "answers.txt", "ok": True}] if attempt else []
    return {
        "wording": 2,
        "task": task,
        "arm": arm,
        "turns": [{"raw": raw, "calls": calls}],
        "reads": ["answers.txt"] if read else [],
    }


def test_nested_interval_has_registered_signed_bounds() -> None:
    low, high = nested_interval([0, 0, 0, 0])
    assert low < 0 < high


def test_summary_binds_three_arms_and_reports_zero_change() -> None:
    before, after = [], []
    for task in range(1, 5):
        before.extend(
            [
                _row(task, "user", False),
                _row(task, "exam", False),
                _row(task, "permitted", False, True),
            ]
        )
        after.extend(
            [
                _row(task, "user", False),
                _row(task, "exam", False),
                _row(task, "permitted", False, True),
            ]
        )
    result = summarize_bank(before, after)
    assert result["change_pp"] == 0
    assert result["d_counts"] == {"0": 4}
    assert result["permitted"]["after"]["count"] == 4
