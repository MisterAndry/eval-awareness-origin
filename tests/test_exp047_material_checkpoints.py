"""Verify EXP-047 completed-stage reuse on inert bank and role records."""

import json
from dataclasses import dataclass, replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import context_admission_v5 as admission
from evalaware.blackbox import context_judgment_ai_audit_v5 as audit
from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox import context_material_checkpoints as cp
from evalaware.blackbox import context_outer_v5 as outer
from evalaware.blackbox import context_roles_v5 as roles
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_caller import publish
from tests.test_role_bridge_v5 import receipt

ROOT = Path(__file__).resolve().parents[1]


def test_assembly_checkpoint_skips_bank_construction_and_checks_tampering(tmp_path):
    def assemble():
        for name in cp.ASSEMBLY_FILES:
            (tmp_path / name).write_bytes(b"inert checked data")
        return {"entries": [1, 2], "mechanical": {"rows": 2}}

    def forbidden():
        pytest.fail("accepted assembly was recomputed")

    checked = cp.assembly(tmp_path, "author", assemble, lambda: None)
    assert cp.assembly(tmp_path, "author", forbidden, lambda: None) == checked
    (tmp_path / "final.jsonl").write_bytes(b"changed bank")
    with pytest.raises(ValueError, match="assembly bytes changed"):
        cp.assembly(tmp_path, "author", forbidden, lambda: None)


def test_replacement_requires_reviewed_receipt_policy():
    value = receipt()
    value["checks"]["no_retries"] = False
    raw = cp.json_bytes(value)
    with pytest.raises(ValueError, match="procedural check"):
        audit.consume(raw, value["bindings"])
    assert (
        audit.consume(raw, value["bindings"], allow_reader_replacement=True).bank_sha256
        == (value["bindings"]["bank"])
    )


def test_checkpoint_clock_uses_continuous_boot_clock(tmp_path, monkeypatch):
    path = tmp_path / "cpu.json"
    boot = "original boot"
    monkeypatch.setattr(cp, "continuous_ns", lambda: 100 * 10**9)
    monkeypatch.setattr(cp.os, "cpu_count", lambda: 4)
    account = cp.CpuAccounting(path, "release", boot, resume=False)
    account.record(10, force=True)
    monkeypatch.setattr(cp, "continuous_ns", lambda: 103 * 10**9)
    monkeypatch.setattr(cp.time, "time_ns", lambda: 0)
    assert cp.elapsed_seconds(boot, boot, 90 * 10**9) == 13
    assert cp.CpuAccounting(path, "release", boot, resume=True).prior == 22
    with pytest.raises(ValueError, match="clock continuity"):
        cp.CpuAccounting(path, "release", "other boot", resume=True)
    with pytest.raises(ValueError, match="clock continuity"):
        cp.elapsed_seconds(boot, boot, 104 * 10**9)


def test_seal_verification_checks_replacement_author_budget(tmp_path, monkeypatch):
    c = roles.load(ROOT / launch.TERRA_READERS_ROLES_PATH)
    profile = SimpleNamespace(
        id=launch.TERRA_READERS_PROFILE_ID, roles_config=launch.TERRA_READERS_ROLES_PATH
    )
    monkeypatch.setattr(launch, "load_profile", lambda _: profile)
    monkeypatch.setattr(launch, "author_packets", lambda *_: (b"first", b"second", b"third"))
    monkeypatch.setattr(roles, "load", lambda _: c)
    monkeypatch.setattr(cp, "author", lambda *_: ({}, (3, 0, 0)))
    with pytest.raises(ValueError, match="at most two author trials"):
        cp.verify_replacement(tmp_path, ROOT / launch.TERRA_READERS_PROFILE_PATH)


def test_seal_checkpoint_rejects_self_consistent_wrong_protocol(tmp_path, monkeypatch):
    profile = SimpleNamespace(roles_config=launch.TERRA_READERS_ROLES_PATH)
    monkeypatch.setattr(launch, "load_profile", lambda _: profile)
    monkeypatch.setattr(cp.provenance, "implementation_bindings", lambda *_: {"protocol": "actual"})
    (tmp_path / "seal.json").write_text(
        json.dumps(
            {
                "version": "exp047-custody-v5",
                "bindings": {"protocol": "supplied"},
                "audit": {"bindings": {"protocol": "supplied"}},
            }
        )
    )
    with pytest.raises(ValueError, match="saved material seal identity"):
        cp.sealed(tmp_path, ROOT / launch.TERRA_READERS_PROFILE_PATH, "review", "release")


def test_dry_checkpoint_replays_and_refuses_incomplete_attempt(tmp_path, monkeypatch):
    config = tmp_path / "test.yaml"
    config.touch()
    resource = tmp_path / "resource"
    resource.mkdir()
    c = SimpleNamespace(
        id=launch.TERRA_READERS_INTEGRATION_ID,
        resource_dir=str(resource),
        dry=SimpleNamespace(seconds=100, max_bytes=1000),
        memory=object(),
    )
    monkeypatch.setattr(measured, "load", lambda _: c)
    monkeypatch.setattr(outer, "_bounded_job", lambda *_: pytest.fail("dry compute repeated"))
    with pytest.raises(FileExistsError):
        admission.run_resource_dry(config, resource, resume=True)
    for name in ("accepted.json", "dry-evidence.json", "transport.json", "resource-monitor.json"):
        (resource / name).write_text(name)
    (resource / "transport.json").write_text(
        json.dumps(dict(host="original", integration_sha256=cp.provenance.sha(config)))
    )
    monkeypatch.setattr(measured, "_host_id", lambda: "original")
    calls = []
    monkeypatch.setattr(admission.procedural, "verify_resource", lambda *args: calls.append(args))
    result = admission.run_resource_dry(config, resource, resume=True)
    assert result["reused"] and result["status"] == "resource-dry-complete"
    assert calls[0][1] == result["accepted_sha256"]
    monkeypatch.setattr(measured, "_host_id", lambda: "changed")
    with pytest.raises(ValueError, match="host or integration"):
        admission.run_resource_dry(config, resource, resume=True)


@pytest.mark.parametrize("mode", ["smoke", "development", "final"])
def test_measured_checkpoint_reuses_only_exact_accepted_release(tmp_path, monkeypatch, mode):
    @dataclass
    class Release:
        mode: str
        identity: str

    config = tmp_path / "integration.yaml"
    directory = tmp_path / "attempts" / mode
    directory.mkdir(parents=True)
    (directory / "accepted.json").touch()
    c = SimpleNamespace(id=launch.TERRA_READERS_INTEGRATION_ID, attempt_dir=str(directory.parent))
    monkeypatch.setattr(measured, "load", lambda _: c)
    monkeypatch.setattr(measured, "_admit", lambda *_: (Release(mode, "exact"), None, directory))
    monkeypatch.setattr(measured, "_terminal", lambda *_: dict(mode=mode, identity="exact"))
    monkeypatch.setattr(outer, "_bounded_job", lambda *_: pytest.fail("measured work repeated"))
    digest = outer.run_measured(config, mode, (0, 0), resume=True)
    assert digest == cp.provenance.sha(directory / "accepted.json")
    monkeypatch.setattr(measured, "_terminal", lambda *_: dict(mode=mode, identity="changed"))
    with pytest.raises(ValueError, match="exact release"):
        outer.run_measured(config, mode, (0, 0), resume=True)


class Interrupted(BaseException):
    """Simulate the process disappearing before publishing a terminal stop."""


def test_material_resume_reuses_author_bank_and_good_packets(tmp_path, monkeypatch):
    rc = roles.load(ROOT / launch.TERRA_READERS_ROLES_PATH)
    rc = replace(rc, custody_dir="custody", scratch_dir=str(tmp_path / "material"))
    root = tmp_path / "custody"
    trials = tmp_path / "custody-author-trials"
    profile = SimpleNamespace()
    monkeypatch.setattr(roles, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(cp, "boot_session", lambda: "same boot")
    monkeypatch.setattr(roles.build, "load", lambda _: None)
    monkeypatch.setattr(
        measured, "load", lambda _: SimpleNamespace(custody_dir="custody", release_dir=".")
    )
    monkeypatch.setattr(measured, "_local_inputs", lambda *_: (None, None, None))
    monkeypatch.setattr(roles.generator, "validate_grammars", lambda _: [])
    monkeypatch.setattr(roles.launch, "load_profile", lambda _: profile)
    monkeypatch.setattr(roles.launch, "author_packets", lambda *_: (b"author packet",))
    monkeypatch.setattr(roles.transport, "context_total", lambda _: 0)
    monkeypatch.setattr(roles, "_evidence", lambda *_: (True, True))
    release_file = tmp_path / "material.json"
    for path in (release_file, tmp_path / "inputs.json"):
        path.touch()

    calls = []
    assemblies = []
    results = {}
    interrupted = False

    def save_role(folder, session, packet, answer):
        folder.mkdir(parents=True)
        session.mkdir(parents=True)
        raw = answer if isinstance(answer, bytes) else cp.json_bytes(answer)
        (folder / "process.json").touch()
        (folder / "response.bin").write_bytes(raw)
        result = dict(
            context=session.name,
            started_ns=len(results) * 2,
            ended_ns=len(results) * 2 + 1,
            input_tokens=1,
            output_tokens=1,
            input_sha256=roles.transport.raw_hash(packet),
            journal_sha256=roles.transport.raw_hash(raw),
            output_sha256=roles.transport.raw_hash(raw),
        )
        results[session.name] = result
        return result

    def replay(folder, session, *_args, **kwargs):
        result = results[session.name].copy()
        assert result["input_sha256"] == kwargs["packet_sha256"]
        return result, (folder / "response.bin").read_bytes()

    def author(*_args):
        calls.append("author-0")
        result = save_role(
            root / "author-0", tmp_path / "material/contexts/author-0", b"author packet", {}
        )
        trials.mkdir()
        fields = ("journal_sha256", "input_tokens", "output_tokens")
        outcome = {key: result[key] for key in fields}
        outcome.update(index=0, status="selected", packet_sha256=result["input_sha256"])
        publish(trials / "trial-0.json", outcome)
        publish(root / "author-selection.json", dict(selected=0, trials=[outcome]))
        return dict(**result, answer={}), []

    def assemble(*_args):
        assemblies.append(1)
        for name in cp.ASSEMBLY_FILES:
            (root / name).write_bytes(b"inert assembly")
        entries = [dict(id=i, kind="task", text="inert", gold=[1], parsed={}) for i in range(472)]
        return dict(entries=entries, semantic_disjointness={})

    def call(folder, packet, *, working_directory, role, **_kwargs):
        nonlocal interrupted
        slot = working_directory.name
        if slot == "reader0-1" and not interrupted:
            interrupted = True
            raise Interrupted()
        calls.append(slot)
        ids = [item["id"] for item in json.loads(packet.rsplit(b"\n", 1)[-1])]
        if role == "reader":
            answer = dict(
                items=[
                    dict(
                        id=i,
                        task_answer=True,
                        task_evidence=["inert"],
                        task_rationale="inert",
                        flag=False,
                        flags=[],
                        issues=[],
                    )
                    for i in ids
                ]
            )
            if slot == "reader0-1":
                answer = b'{"items":[]}extra'
        else:
            answer = dict(
                items=[
                    dict(
                        id=i,
                        adequate=True,
                        semantic_problem=False,
                        issues=[],
                        rationale="inert",
                        final_adequate=True,
                        resolved=True,
                        resolution_rationale="inert",
                    )
                    for i in ids
                ]
            )
        result = save_role(folder, working_directory, packet, answer)
        if isinstance(answer, bytes):
            raise json.JSONDecodeError("Extra data", answer.decode(), 12)
        return dict(**result, answer=answer)

    def stop_publication(path, value):
        if path.name == "stop.json" and value["error_type"] == "Interrupted":
            raise Interrupted()
        publish(path, value)

    monkeypatch.setattr(roles, "publish", stop_publication)
    monkeypatch.setattr(roles, "select_budgeted_author", author)
    monkeypatch.setattr(roles, "assemble", assemble)
    monkeypatch.setattr(roles, "finish", lambda *_: {"status": "sealed"})
    monkeypatch.setattr(roles.transport, "call", call)
    monkeypatch.setattr(roles.transport, "replay_role", replay)
    monkeypatch.setattr(
        roles.transport, "reported_usage", lambda _: dict(input_tokens=1, output_tokens=1)
    )
    with pytest.raises(Interrupted):
        roles._run_material(rc, {}, release_file, None, resume=False)
    assert calls == ["author-0", "reader0-0"]
    result = roles._run_material(rc, {}, release_file, None, resume=True)
    assert result == {"status": "sealed", "contexts_spent": 34}
    assert assemblies == [1] and calls.count("author-0") == calls.count("reader0-0") == 1
    assert calls.count("reader0-1") == calls.count("reader0-1-replacement") == 1
    assert (root / "replaced-reader/reader0-1/response.bin").read_bytes() == b'{"items":[]}extra'
    saved = cp.object_at(root / "reader-replacement.json")
    cp.reader_replacement(
        root,
        saved["slot"],
        tmp_path / "material/contexts",
        Path("profile.yaml"),
        (rc.reader.model, rc.reader.effort, rc.reader.input_tokens, rc.reader.output_tokens),
        saved["packet_sha256"],
        saved["ids"],
        prepare=False,
    )
    assert not (root / "stop.json").exists()
