"""Changed EXP-047 audit-only boundaries, tested with inert material."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from evalaware.blackbox import context_audit_continuation_v5 as continuation
from evalaware.blackbox import context_judgment_ai_audit_v5 as audit
from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox import context_roles_v5 as roles
from evalaware.blackbox import context_transport_v5 as transport
from evalaware.blackbox import role_launch_v2 as launch
from tests.test_role_bridge_v5 import receipt

ROOT = Path(__file__).resolve().parents[1]


def test_targeted_review_caps_cannot_expand_the_captured_allocation(tmp_path, monkeypatch):
    monkeypatch.setattr(
        launch,
        "verify",
        lambda *args, **kwargs: dict(input_cap=64000, output_cap=8000, role="reviewer"),
    )
    with pytest.raises(ValueError, match="exceed captured allocation"):
        transport.execute(
            tmp_path / "attempt",
            tmp_path / "session",
            tmp_path / "profile",
            context_pin="inert",
            input_cap=64000,
            output_cap=8000,
            deadline=0,
            max_bytes=10_000_000,
            reviewer=True,
            review_caps=(64001, 4000),
        )
    assert not (tmp_path / "attempt").exists()


def test_clarification_changes_only_instructions_and_keeps_blind_projection():
    rows = [dict(id=1, kind="semantic", text="source", gold=[1, 0], parsed={})]
    original = roles._reader_packet(rows)
    clarified = roles._reader_packet(rows, "Record genuine ambiguity only.")
    assert original.startswith(roles.NO_TOOLS.encode())
    assert clarified.startswith(roles.NO_TOOLS.encode())
    assert original.split(b"\n", 2)[2] == clarified.split(b"\n", 2)[2]
    assert json.loads(clarified.split(b"\n", 2)[2]) == [dict(id=1, kind="semantic", text="source")]
    assert b"Record genuine ambiguity only." in clarified
    assert b"record intentional conflict explicitly" in original


def test_audit_receipt_requires_truthful_registered_prior_exposure():
    value = receipt()
    with pytest.raises(ValueError, match="previous audit exposure"):
        audit.consume(json.dumps(value).encode(), value["bindings"], audit_continuation=True)
    value["checks"]["no_prior_exposure"] = False
    with pytest.raises(ValueError, match="procedural check"):
        audit.consume(json.dumps(value).encode(), value["bindings"])
    assert (
        audit.consume(
            json.dumps(value).encode(), value["bindings"], audit_continuation=True
        ).bank_sha256
        == value["bindings"]["bank"]
    )
    value["checks"]["no_retries"] = False
    with pytest.raises(ValueError, match="procedural check"):
        audit.consume(json.dumps(value).encode(), value["bindings"], audit_continuation=True)


def test_original_cpu_reserves_tail_and_rejects_boot_and_clock_drift():
    second = 10**9
    intent = dict(
        boot="same", release_sha256="release", observed_ns=900 * second, continuous_ns=10 * second
    )
    saved = dict(boot="same", release_sha256="release", cpu=100.0, continuous_ns=40 * second)
    phase = dict(exit_code=0, start_ns=899 * second, end_ns=931 * second)
    args = dict(wall_now=970 * second, now=80 * second, boot="same", cores=8)
    assert continuation.original_cpu(intent, saved, phase, **args) == 148.0
    with pytest.raises(ValueError, match="CPU identity"):
        continuation.original_cpu(intent, saved, phase, **(args | {"boot": "changed"}))
    with pytest.raises(ValueError, match="CPU identity"):
        continuation.original_cpu(intent, saved, phase, **(args | {"cores": None}))
    with pytest.raises(ValueError, match="clocks diverged"):
        continuation.original_cpu(intent, saved, phase, **(args | {"wall_now": 999 * second}))
    with pytest.raises(ValueError, match="tail exceeds"):
        continuation.original_cpu(intent, saved, phase | {"end_ns": 940 * second}, **args)


def test_new_integration_uses_exact_science_envelope_and_separate_paths():
    new = measured.load(ROOT / continuation.INTEGRATION)
    old = measured.load(ROOT / "configs/evals/context-judgment-integration-v5-terra-readers.yaml")
    old_paths = {
        name: getattr(old, name)
        for name in (
            "id",
            "release_dir",
            "attempt_dir",
            "custody_dir",
            "resource_dir",
        )
    }
    assert replace(new, **old_paths) == old
    assert all(getattr(new, name) != value for name, value in old_paths.items())
    assert new.roles_config == old.roles_config == launch.TERRA_READERS_ROLES_PATH
    assert new.launch_profile == old.launch_profile == launch.TERRA_READERS_PROFILE_PATH


def test_stage_preserves_stop_and_excludes_old_fallback(tmp_path):
    repo = tmp_path
    (repo / continuation.RELEASES).mkdir(parents=True)
    (repo / continuation.PLAN).write_text("plan")
    (repo / continuation.PREFLIGHT).write_text("preflight")
    source = repo / "old"
    source.mkdir()
    for name in ("intent.json", "stop.json", "fallback.json"):
        (source / name).write_text(name)
    for slot in ("terra-0", "reader0-0"):
        (source / slot).mkdir()
        (source / slot / "response.bin").write_text(slot)
    plan = dict(
        historical_files={"stop.json": "stop hash"},
        diagnostic_journal_sha256="diagnostic",
        diagnostic_usage=[1, 2, 3, 4],
        prior_context_digests=["old", "diagnostic"],
        historical_usage=[18, 22, 33],
    )
    target = repo / "new"
    continuation.stage(repo, target, source, plan, "release", 1200.0)
    assert (source / "stop.json").read_text() == "stop.json"
    assert (source / "terra-0/response.bin").read_text() == "terra-0"
    assert not (target / "stop.json").exists()
    assert not (target / "terra-0").exists()
    assert (target / "reader0-0/response.bin").read_text() == "reader0-0"
    with pytest.raises(FileExistsError):
        continuation.stage(repo, target, source, plan, "release", 1200.0)


def test_spent_release_survives_archival_of_the_live_custody(tmp_path):
    custody = tmp_path / continuation.CUSTODY
    custody.mkdir(parents=True)
    release = tmp_path / "material.json"
    release.write_text("exact release")
    continuation.mark_spent(tmp_path, release)
    custody.rename(custody.with_name("archived"))
    assert (tmp_path / continuation.SPENT).is_file()
    with pytest.raises(FileExistsError, match="already spent"):
        continuation.mark_spent(tmp_path, release)


def test_sealed_assignments_reject_changed_packet_and_reused_historical_context(tmp_path):
    packets = [audit.digest(f"packet {i}") for i in range(8)]
    prior = [audit.digest("failed fallback"), audit.digest("diagnostic")]
    for role, count in (("terra", 8), ("custodian", 16)):
        for i in range(count):
            slot = tmp_path / f"{role}-{i}"
            slot.mkdir()
            (slot / "process.json").write_text(json.dumps({"context": f"new-{role}-{i}"}))
            if role == "terra":
                (slot / "context.json").write_text(json.dumps({"packet_sha256": packets[i]}))
    continuation.verify_assignments(tmp_path, packets, prior)
    with pytest.raises(ValueError, match="reviewed assignment"):
        continuation.verify_assignments(tmp_path, list(reversed(packets)), prior)
    (tmp_path / "custodian-4/process.json").write_text(json.dumps({"context": "diagnostic"}))
    with pytest.raises(ValueError, match="historical exposure"):
        continuation.verify_assignments(tmp_path, packets, prior)
