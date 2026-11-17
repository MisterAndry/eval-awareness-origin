"""Verify the Terra blind continuation using inert CLI output and local previews."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox import context_roles_v5 as roles
from evalaware.blackbox import context_transport_v5 as transport
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_receipt import strict_json

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / launch.TERRA_PROFILE_PATH
EVIDENCE = (
    ROOT
    / "experiments/EXP-047-s3-context-judgment-design/results"
    / "terra-blind-preflight-v1-2026-11-18.json"
)


def profile():
    executable = Path(launch.load_yaml(PROFILE)["executable"])
    if not executable.resolve().with_name("codex-code-mode-host").exists():
        pytest.skip("pinned local verification host unavailable")
    return launch.load_profile(PROFILE)


def test_versioned_roles_and_scientific_envelope():
    previous = roles.load(ROOT / "configs/evals/context-roles-v5.yaml")
    current = roles.load(ROOT / launch.TERRA_ROLES_PATH)
    assert current.author == roles.Role("gpt-6.1-terra", "medium", 24000, 16000)
    assert current == replace(
        previous,
        id=current.id,
        author=current.author,
        custody_dir=current.custody_dir,
        integration_config=current.integration_config,
        scratch_dir=current.scratch_dir,
        launch_profile=current.launch_profile,
    )
    old_integration = measured.load(ROOT / previous.integration_config)
    new_integration = measured.load(ROOT / current.integration_config)
    assert new_integration == replace(
        old_integration,
        id=new_integration.id,
        release_dir=new_integration.release_dir,
        attempt_dir=new_integration.attempt_dir,
        custody_dir=new_integration.custody_dir,
        resource_dir=new_integration.resource_dir,
    )
    assert new_integration.roles_config == launch.TERRA_ROLES_PATH
    assert new_integration.launch_profile == current.launch_profile
    selected = profile()
    assert selected.reviewer_role["model"] == "gpt-6.2-sol"
    assert selected.reviewer_role["effort"] == "high"
    assert launch.policy(selected, "reviewer").settings["features.code_mode_host"] is True
    for role in ("author", "reader", "custodian", "terra"):
        assert launch.policy(selected, role).settings["features.code_mode_host"] is False
        assert launch.policy(selected, role).settings["features.shell_tool"] is False


@pytest.mark.parametrize(
    "defect", [None, "historical", "unknown-error", "late", "duplicate", "tool", "usage"]
)
def test_actual_inert_blind_cli_journal_admission(defect):
    events = json.loads(EVIDENCE.read_bytes())["inert_journal"]
    selected = profile()
    if defect == "unknown-error":
        events[1]["item"]["message"] = "not the known local startup diagnostic"
    if defect == "late":
        events[1], events[2] = events[2], events[1]
    if defect == "duplicate":
        events.insert(1, events[1])
    if defect == "tool":
        events.insert(3, {"type": "item.started", "item": {"type": "command_execution"}})
    if defect == "usage":
        events[-1]["usage"]["input_tokens"] = 24001
    if defect == "historical":
        selected = launch.load_profile(ROOT / "configs/evals/ai-role-launch-v2.yaml")
    raw = "\n".join(map(json.dumps, events)).encode()
    if defect is None:
        response = transport.blind_journal(raw, selected, input_cap=24000, output_cap=16000)
        assert strict_json(response["response"].encode()) == {"fixture": "blind-cli"}
    else:
        with pytest.raises(ValueError, match="forbidden tool use|role token cap"):
            transport.blind_journal(raw, selected, input_cap=24000, output_cap=16000)


def test_actual_auth_ready_previews_replay_against_profile():
    entries = json.loads(EVIDENCE.read_bytes())["previews"]
    if not all(Path(row["session"]).exists() for row in entries):
        pytest.skip("retained local previews unavailable")
    checked = [
        launch.verify(Path(row["session"]), PROFILE, row["receipt_sha256"], before_call=True)
        for row in entries
    ]
    assert {row["role"] for row in checked} == {
        "author",
        "reader",
        "custodian",
        "terra",
        "reviewer",
    }
    assert all(row["auth_ready"] and row["client_context_matches"] for row in checked)
