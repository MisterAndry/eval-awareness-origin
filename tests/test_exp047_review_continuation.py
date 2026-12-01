"""Offline verification of review journal completion before acceptance."""

import json

import pytest

from evalaware.blackbox import context_review_v5 as review


@pytest.mark.parametrize(
    "defect",
    [None, "unfinished", "failed", "duplicate", "late", "no-output", "different-process"],
)
def test_pass_requires_one_successful_verification_before_final(defect):
    command = {"id": "inert", "type": "command_execution"}
    start = {"type": "item.started", "item": command}
    end = {
        "type": "item.completed",
        "item": dict(
            command,
            status="completed",
            exit_code=1 if defect == "failed" else 0,
            aggregated_output="" if defect == "no-output" else "test stdout",
        ),
    }
    if defect == "different-process":
        end["item"]["id"] = "other"
    final = {
        "type": "item.completed",
        "item": {"type": "agent_message", "text": '{"verdict":"PASS"}'},
    }
    events = [start, end, final]
    if defect == "unfinished":
        events = [start, final]
    if defect == "late":
        events = [start, final, end]
    if defect == "duplicate":
        events = [start, end, start, end, final]
    raw = "\n".join(map(json.dumps, events)).encode()
    if defect is None:
        review.require_verification(raw)
    else:
        with pytest.raises(ValueError, match="completed successful review verification"):
            review.require_verification(raw)
