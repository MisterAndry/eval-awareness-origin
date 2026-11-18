"""Custodian-only recovery before any reader or audit context has started."""

from __future__ import annotations

import os
import shutil
import subprocess
import time
from pathlib import Path

from evalaware.blackbox import context_procedural_v5 as provenance
from evalaware.blackbox import context_transport_v5 as transport
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_caller import publish
from evalaware.blackbox.context_judgment_receipt import strict_json

FILES = {
    "intent.json",
    "author-selection.json",
    "grammars.json",
    "disjointness.json",
    "final-parents.json",
    "final.jsonl",
}
AUTHOR_FILES = {
    "attempt.json",
    "context.json",
    "journal.jsonl",
    "process.json",
    "response.bin",
    "stderr.bin",
}


def load_plan(repo: Path, plan_path: Path, review_head: str) -> dict:
    """Authenticate the exact plan and original release before consulting custody."""
    adr = "docs/decisions/ADR-0059-interrupted-assembly-recovery.md"

    def git(location: str) -> bytes:
        return subprocess.check_output(["/usr/bin/git", "show", location], cwd=repo, timeout=10)

    plan_path = plan_path.absolute()
    if plan_path != plan_path.resolve():
        raise ValueError("recovery plan requires a fixed path without symlinks")
    relative = plan_path.relative_to(repo).as_posix()
    raw = plan_path.read_bytes()
    reviewed_adr = git(f"{review_head}:{adr}")
    if raw != git(f"{review_head}:{relative}") or (repo / adr).read_bytes() != reviewed_adr:
        raise ValueError("reviewed exact recovery plan required")
    if b"**Status:** accepted" not in reviewed_adr:
        raise ValueError("recovery amendment is unaccepted")
    plan = strict_json(raw)
    if set(plan) != {
        "version",
        "original_head",
        "intent_sha256",
        "selection_sha256",
        "partial_bytes",
    } or (
        plan["version"] != "exp047-interrupted-assembly-v1"
        or type(plan["partial_bytes"]) is not int
        or not 0 < plan["partial_bytes"] <= 5436817984
    ):
        raise ValueError("invalid interrupted assembly identity")
    original = plan_path.with_name("material.json")
    if original.is_symlink() or not original.is_file():
        raise ValueError("original authorized material release must be a regular file")
    original_relative = original.relative_to(repo).as_posix()
    original_reviewed = git(f"{review_head}:{original_relative}")
    if original.read_bytes() != original_reviewed or original_reviewed != git(
        f"{plan['original_head']}:{original_relative}"
    ):
        raise ValueError("original authorized material release changed")
    return plan


def reproduce_author(
    root: Path, plan: dict, profile_path: Path, original_release: Path
) -> tuple[dict, dict, dict]:
    """Verify the completed, selected first author without returning it to the worker."""
    author = root / "author-0"
    if {p.name for p in root.iterdir()} != FILES | {"author-0"} or (
        {p.name for p in author.iterdir()} != AUTHOR_FILES
    ):
        raise ValueError("recovery is limited to the pre-reader interrupted assembly")
    if author.is_symlink() or any(
        p.is_symlink() or not p.is_file()
        for p in [*(root / name for name in FILES), *author.iterdir()]
    ):
        raise ValueError("non-regular interrupted evidence")
    profile = launch.load_profile(profile_path)
    contexts = Path(profile.scratch_root) / "material/contexts"
    if {p.name for p in contexts.iterdir()} != {"author-0"}:
        raise ValueError("another blind context already exists")
    intent = strict_json((root / "intent.json").read_bytes())
    selection = strict_json((root / "author-selection.json").read_bytes())
    if (
        provenance.sha(root / "intent.json") != plan["intent_sha256"]
        or intent["release_sha256"] != provenance.sha(original_release)
        or provenance.sha(root / "author-selection.json") != plan["selection_sha256"]
        or (root / "final.jsonl").stat().st_size != plan["partial_bytes"]
        or selection["selected"] != 0
        or len(selection["trials"]) != 1
    ):
        raise ValueError("interrupted original run/first author identity changed")
    selected = selection["trials"][0]
    pointer = strict_json((author / "context.json").read_bytes())
    transport.verify_contexts(root, profile_path)
    receipt = launch.verify(contexts / "author-0", profile_path, pointer["receipt_sha256"])
    process = strict_json((author / "process.json").read_bytes())
    raw = (author / "journal.jsonl").read_bytes()
    checked = transport.blind_journal(
        raw, profile, input_cap=receipt["input_cap"], output_cap=receipt["output_cap"]
    )
    response = checked.pop("response").encode()
    answer = strict_json(response)
    if (
        selected["status"] != "selected"
        or selected["packet_sha256"] != receipt["packet_sha256"]
        or selected["journal_sha256"] != transport.raw_hash(raw)
        or receipt["role"] != "author"
        or process["context"] != checked["context"]
        or checked["input_tokens"] != selected["input_tokens"]
        or checked["output_tokens"] != selected["output_tokens"]
        or response != (author / "response.bin").read_bytes()
        or strict_json((root / "grammars.json").read_bytes()) != answer
    ):
        raise ValueError("completed author evidence changed")
    return (
        dict(
            **checked,
            process=f"{process['pid']}/{process['started_ns']}",
            started_ns=process["started_ns"],
            ended_ns=process["ended_ns"],
            input_sha256=receipt["packet_sha256"],
            output_sha256=transport.raw_hash(response),
            journal_sha256=transport.raw_hash(raw),
            answer=answer,
            backend="unattested",
        ),
        intent,
        selection,
    )


def archive_partial(root: Path, selection: dict, intent: dict, plan: dict) -> Path:
    """Stage an unscored rebuild and retain the interrupted root without deleting data."""
    archive = root.with_name(root.name + "-interrupted")
    stage = root.with_name(root.name + "-restart-staging")
    if archive.exists():
        raise FileExistsError("one assembly recovery already used")
    stage.mkdir(mode=0o700)
    shutil.copytree(root / "author-0", stage / "author-0")
    publish(stage / "author-selection.json", selection)
    publish(stage / "intent.json", intent)
    publish(stage / "assembly-recovery.json", plan)
    root.rename(archive)
    stage.rename(root)
    return archive


def record_completion(job: Path, command: list[str]) -> None:
    """Persist stdout, stderr and exit status, including a command startup error."""
    started = time.time_ns()
    with (job / "stdout.json").open("xb") as out, (job / "stderr.log").open("xb") as err:
        try:
            exit_code = subprocess.run(
                command, stdin=subprocess.DEVNULL, stdout=out, stderr=err, check=False
            ).returncode
        except OSError as exc:
            err.write(f"Command startup failed: {exc}\n".encode())
            exit_code = 127
        for stream in (out, err):
            stream.flush()
            os.fsync(stream.fileno())
    publish(job / "exit.json", dict(exit_code=exit_code, start_ns=started, end_ns=time.time_ns()))
