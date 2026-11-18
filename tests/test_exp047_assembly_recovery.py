"""Check recovery of unexposed author/partial assembly identities."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import context_material_recovery as r


@pytest.fixture
def interrupted(tmp_path, monkeypatch):
    root = tmp_path / "custody"
    author = root / "author-0"
    author.mkdir(parents=True)
    context = tmp_path / "material/contexts/author-0"
    context.mkdir(parents=True)
    initial = tmp_path / "material.json"
    initial.write_text("{}")
    response = b'{"grammars":[]}'
    journal = b"exact inert journal"
    selection = {
        "selected": 0,
        "trials": [
            {
                "status": "selected",
                "packet_sha256": "b" * 64,
                "journal_sha256": r.transport.raw_hash(journal),
                "input_tokens": 10,
                "output_tokens": 3,
            }
        ],
    }
    intent = {"release_sha256": r.provenance.sha(initial), "observed_ns": 1}
    for name, value in (
        ("intent.json", intent),
        ("author-selection.json", selection),
        ("grammars.json", json.loads(response)),
        ("disjointness.json", {}),
        ("final-parents.json", {}),
    ):
        (root / name).write_text(json.dumps(value))
    (root / "final.jsonl").write_bytes(b"private inert partial bank")
    (author / "attempt.json").write_text("{}")
    (author / "context.json").write_text(json.dumps({"receipt_sha256": "e" * 64}))
    (author / "process.json").write_text(
        json.dumps({"context": "inert", "started_ns": 3, "ended_ns": 4, "pid": 42})
    )
    (author / "journal.jsonl").write_bytes(journal)
    (author / "response.bin").write_bytes(response)
    (author / "stderr.bin").write_bytes(b"")
    plan = {
        "intent_sha256": r.provenance.sha(root / "intent.json"),
        "selection_sha256": r.provenance.sha(root / "author-selection.json"),
        "partial_bytes": (root / "final.jsonl").stat().st_size,
    }
    monkeypatch.setattr(r.launch, "load_profile", lambda _: SimpleNamespace(scratch_root=tmp_path))
    monkeypatch.setattr(r.transport, "verify_contexts", lambda *_: None)
    monkeypatch.setattr(
        r.launch,
        "verify",
        lambda *_: dict(role="author", packet_sha256="b" * 64, input_cap=24, output_cap=16),
    )
    monkeypatch.setattr(
        r.transport,
        "blind_journal",
        lambda *_a, **_kw: dict(
            context="inert", response=response.decode(), input_tokens=10, output_tokens=3
        ),
    )
    return root, plan, initial, context


def test_recovery_archives_partial_without_copying_it_into_live_root(interrupted):
    root, plan, original, _ = interrupted
    recovered, intent, selection = r.reproduce_author(root, plan, original, original)
    assert recovered["context"] == "inert" and recovered["input_tokens"] == 10
    assert recovered["process"] == "42/3"
    archive = r.archive_partial(root, selection, intent, plan)
    assert (archive / "final.jsonl").read_bytes() == b"private inert partial bank"
    assert not (root / "final.jsonl").exists()
    assert (root / "author-0/response.bin").read_bytes() == (
        archive / "author-0/response.bin"
    ).read_bytes()
    with pytest.raises(FileExistsError, match="already used"):
        r.archive_partial(root, selection, intent, plan)


@pytest.mark.parametrize("change", ["reader", "context", "response", "bank-size", "stop"])
def test_recovery_refuses_exposure_stop_or_changed_identity(interrupted, change):
    root, plan, original, context = interrupted
    if change == "reader":
        (root / "reader0-0").mkdir()
    elif change == "context":
        context.with_name("reader0-0").mkdir()
    elif change == "response":
        (root / "author-0/response.bin").write_text("tampered")
    elif change == "bank-size":
        (root / "final.jsonl").write_bytes(b"changed")
    else:
        (root / "stop.json").write_text("{}")
    with pytest.raises(ValueError):
        r.reproduce_author(root, plan, original, original)
    assert root.exists() and not root.with_name(root.name + "-interrupted").exists()


def test_standalone_resolution_keeps_the_retained_release(tmp_path):
    releases = tmp_path / "releases"
    old = releases / "0.169.0-platform/bin/codex"
    new = releases / "0.170.0-platform/bin/codex"
    for executable in (old, new):
        executable.parent.mkdir(parents=True)
        executable.touch()
    alias = tmp_path / "codex"
    alias.symlink_to(new)
    p = SimpleNamespace(executable=alias, cli_version="codex-cli 0.169.0")
    assert r.launch.installed_executable(p) == Path(old).resolve()


@pytest.mark.parametrize(
    "change", [None, "later-plan", "later-release", "prior-release", "release-link", "plan-link"]
)
def test_plan_and_original_release_match_reviewed_git_objects(tmp_path, monkeypatch, change):
    adr = "docs/decisions/ADR-0059-interrupted-assembly-recovery.md"
    (tmp_path / adr).parent.mkdir(parents=True)
    (tmp_path / adr).write_bytes(b"**Status:** accepted")
    plan = dict(
        version="exp047-interrupted-assembly-v1",
        original_head="original",
        intent_sha256="a" * 64,
        selection_sha256="b" * 64,
        partial_bytes=123,
    )
    reviewed = json.dumps(plan).encode()
    plan_path = tmp_path / "assembly-recovery.json"
    plan_path.write_bytes(reviewed if change != "later-plan" else reviewed + b"\n")
    (tmp_path / "material.json").write_bytes(
        b"original-release" if change != "later-release" else b"replacement"
    )
    if change in {"release-link", "plan-link"}:
        path = tmp_path / "material.json" if change == "release-link" else plan_path
        alternative = path.with_name(f"other-{path.name}")
        path.rename(alternative)
        path.symlink_to(alternative)
    objects = {
        f"reviewed:{adr}": b"**Status:** accepted",
        "reviewed:assembly-recovery.json": reviewed,
        "reviewed:material.json": b"original-release",
        "original:material.json": b"original-release" if change != "prior-release" else b"other",
        "reviewed:other-assembly-recovery.json": reviewed,
        "reviewed:other-material.json": b"original-release",
        "original:other-material.json": b"original-release",
    }
    monkeypatch.setattr(r.subprocess, "check_output", lambda args, **_kwargs: objects[args[-1]])
    if change is None:
        assert r.load_plan(tmp_path, plan_path, "reviewed") == plan
    else:
        with pytest.raises(
            ValueError, match="reviewed exact recovery plan|authorized material|without symlinks"
        ):
            r.load_plan(tmp_path, plan_path, "reviewed")


@pytest.mark.parametrize("starts", [True, False])
def test_worker_publishes_exit_after_success_or_startup_error(tmp_path, starts):
    command = ["/usr/bin/true" if starts else str(tmp_path / "does-not-exist")]
    r.record_completion(tmp_path, command)
    result = json.loads((tmp_path / "exit.json").read_bytes())
    assert result["exit_code"] == (0 if starts else 127)
    assert result["end_ns"] >= result["start_ns"]
    assert (tmp_path / "stdout.json").read_bytes() == b""
    assert (b"Command startup failed" in (tmp_path / "stderr.log").read_bytes()) is not starts
