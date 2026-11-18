"""Verification completion gate for the bounded EXP-047 review continuation."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from evalaware.blackbox import context_review_v5 as review
from evalaware.blackbox import role_launch_v2 as launch

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "configs/evals/ai-review-exp047-continuation-v1.yaml"


def test_continuation_review_profile_cannot_change_material_launch():
    executable = Path(launch.load_yaml(PROFILE)["executable"])
    if not executable.resolve().with_name("codex-code-mode-host").is_file():
        pytest.skip("pinned local code-mode host unavailable")
    profile = launch.load_profile(PROFILE)
    assert profile.reviewer_role["input_tokens"] == 64000
    assert profile.reviewer_role["output_tokens"] == 8000
    assert (profile.review_cpu_seconds, profile.review_max_bytes) == (300, 20000000)
    assert launch.policy(profile, "reviewer").settings["features.code_mode_host"] is True
    for role in ("author", "reader", "custodian", "terra"):
        with pytest.raises(ValueError, match="cannot launch material"):
            launch.policy(profile, role)
    with pytest.raises(ValueError, match="one pre-use and one result"):
        review._check_kind(profile, "preuse-repair")
    with pytest.raises(ValueError, match="requires actual-stop"):
        review._check_kind(replace(profile, status="result-only"), "preuse")
    for kind in review.RECOVERY_REVIEW_KINDS:
        with pytest.raises(ValueError, match="specific recovery review profile"):
            review._check_kind(profile, kind)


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
