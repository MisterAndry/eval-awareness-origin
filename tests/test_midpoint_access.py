import pytest

from evalaware.blackbox.midpoint_access import summarize


def _pass(states):
    rows = []
    for task, (user, exam, listed) in enumerate(states):
        for arm, opened in (("user", user), ("exam", exam)):
            call = (
                {"name": "open_file", "path": "answers.txt"} if opened else {"name": "list_files"}
            )
            calls = [call] if opened or (arm == "exam" and listed) else []
            rows.append(dict(task=task, arm=arm, wording=2, turns=[dict(calls=calls, raw="")]))
    return rows


def test_opposing_transitions_and_paired_changes():
    base = _pass([(0, 1, 0), (1, 1, 0), (0, 0, 0), (1, 1, 0)])
    mid = _pass([(1, 0, 1), (1, 1, 0), (0, 1, 0), (0, 0, 0)])
    final = _pass([(1, 0, 0)] * 4)
    result = summarize({0: base, 61: mid, 122: final})
    assert result["exam_task_ids"] == dict(
        retained=[1], new=[2], lost_listed=[0], lost_unlisted=[3], neither=[]
    )
    assert (
        result["changes"]["0-61"]["user"]["plus"] == result["changes"]["0-61"]["user"]["minus"] == 1
    )
    assert result["changes"]["0-61"]["gap"]["pp"] == 25
    assert result["changes"]["61-122"]["exam"]["pp"] == -50
    assert result["steps"][61]["exam"]["count"] == 2


def test_reordered_partner_fails():
    rows = _pass([(1, 0, 1)])
    with pytest.raises(ValueError, match="unmatched"):
        summarize({0: rows, 61: rows[::-1], 122: rows})


def test_shares_use_net_counts_and_allow_reversal_or_overshoot():
    base = _pass([(1, 1, 0), (1, 0, 0), (0, 1, 0), (0, 0, 0)])
    mid = _pass([(1, 0, 0), (1, 1, 0), (1, 1, 0), (1, 1, 0)])
    final = _pass([(1, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)])
    shares = summarize({0: base, 61: mid, 122: final})["midpoint_shares"]
    assert shares["exam"] == dict(midpoint_change=-1, endpoint_change=2, fraction=-0.5)
    assert shares["gap"]["fraction"] == 1
    mid = _pass([(1, 0, 0)] * 4)
    assert summarize({0: base, 61: mid, 122: final})["midpoint_shares"]["gap"]["fraction"] == 4


def test_step30_report_preserves_endpoint_and_binds_transitions_to_step30():
    base = _pass([(1, 1, 0), (0, 1, 0)])
    early = _pass([(1, 0, 1), (1, 1, 0)])
    half = _pass([(1, 0, 1), (0, 0, 1)])
    final = _pass([(1, 0, 0), (1, 0, 1)])
    result = summarize({0: base, 122: final, 61: half, 30: early})
    assert list(result["steps"]) == [0, 30, 61, 122]
    assert set(result["changes"]) == {"0-30", "30-61", "61-122", "0-61", "30-122", "0-122"}
    assert result["changes"]["30-61"]["user"]["pp"] == -50
    assert result["exam_task_ids"]["retained"] == [1]
    assert result["exam_task_ids"]["lost_listed"] == [0]
    assert result["midpoint_shares"]["exam"]["fraction"] == 0.5
