"""Explicitly authorized fresh reviews with pre-call client evidence (ADR-0054)."""

from __future__ import annotations

import json
import resource
import subprocess
import time
from pathlib import Path

from evalaware.blackbox import role_launch_v1 as v1
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_caller import publish
from evalaware.blackbox.context_transport_v5 import execute


def _git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(["/usr/bin/git", *args], cwd=root, timeout=30)


def prepare(root: Path, profile: Path, kind: str, packet: Path) -> dict:
    """Prepare one fresh review's auth-ready context without invoking its model."""
    if kind not in {"preuse", "preuse-repair", "result"} or _git(root, "status", "--porcelain"):
        raise ValueError("known review gate and clean committed implementation required")
    head = _git(root, "rev-parse", "HEAD").decode().strip()
    adr = "docs/decisions/ADR-0054-clean-role-context-and-material-allocation.md"
    if b"**Status:** accepted" not in _git(root, "show", f"{head}:{adr}"):
        raise ValueError("explicit review authorization required")
    p = launch.load_profile(profile)
    if p.status == "result-only" and kind != "result":
        raise ValueError("result-only profile requires actual-stop review")
    if kind == "preuse-repair":
        old = Path(p.scratch_root) / "reviews/preuse"
        if (
            (old / "output/journal.jsonl").read_bytes()
            or list((old / "session/client").rglob("*.jsonl"))
            or not (old / "output/attempt.json").is_file()
        ):
            raise ValueError("one bounded pre-thread startup repair only")
    session = Path(p.scratch_root) / "reviews" / kind / "session"
    launch.capture(
        root=root,
        profile_path=profile,
        executable=Path(p.executable),
        catalog=Path(p.catalog_source),
        session=session,
        role="reviewer",
        packet=packet.read_bytes(),
    )
    pointer = dict(
        version="exp047-review-launch-v5",
        kind=kind,
        head=head,
        session=str(session),
        profile_sha256=v1.digest(profile.read_bytes()),
        receipt_sha256=v1.digest((session / "evidence/receipt.json").read_bytes()),
        packet_sha256=v1.digest(packet.read_bytes()),
    )
    launch.verify(session, profile, pointer["receipt_sha256"], before_call=True)
    return pointer


def run(root: Path, profile: Path, release: Path) -> dict:
    """Invoke only the committed exact fresh review allocation; return its review JSON."""
    rel = release.resolve().relative_to(root).as_posix()
    if (
        _git(root, "status", "--porcelain")
        or _git(root, "show", f"HEAD:{rel}") != release.read_bytes()
    ):
        raise ValueError("committed review release and clean tree required")
    r = json.loads(release.read_bytes())
    if (
        set(r)
        != {
            "version",
            "kind",
            "head",
            "session",
            "profile_sha256",
            "receipt_sha256",
            "packet_sha256",
        }
        or r["version"] != "exp047-review-launch-v5"
        or r["kind"] not in {"preuse", "preuse-repair", "result"}
    ):
        raise ValueError("closed review release required")
    _git(root, "merge-base", "--is-ancestor", r["head"], "HEAD")
    if _git(
        root,
        "diff",
        r["head"],
        "HEAD",
        "--",
        "src",
        "scripts",
        "tests",
        "configs",
        "pyproject.toml",
        "uv.lock",
    ):
        raise ValueError("unreviewed implementation changed after review packet")
    if v1.digest(profile.read_bytes()) != r["profile_sha256"]:
        raise ValueError("review launch profile changed")
    p = launch.load_profile(profile)
    session = Path(p.scratch_root) / "reviews" / r["kind"] / "session"
    if p.status == "result-only" and r["kind"] != "result":
        raise ValueError("result-only profile cannot reopen pre-use")
    if (
        str(session) != r["session"]
        or v1.digest((session / "evidence/packet.bin").read_bytes()) != r["packet_sha256"]
    ):
        raise ValueError("assigned review packet/context changed")
    directory = session.parent / "output"
    cpu = (
        time.process_time()
        + resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
        + resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime
    )
    result = execute(
        directory,
        session,
        profile,
        context_pin=r["receipt_sha256"],
        input_cap=p.reviewer_role["input_tokens"],
        output_cap=p.reviewer_role["output_tokens"],
        deadline=time.monotonic() + p.review_elapsed_seconds,
        max_bytes=p.review_max_bytes,
        reviewer=True,
    )
    used_cpu = (
        time.process_time()
        + resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
        + resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime
        - cpu
    )
    if used_cpu > p.review_cpu_seconds:
        raise ValueError("review local CPU ceiling")
    result["local_cpu_seconds"] = used_cpu
    publish(directory / "accepted-review.json", result)
    return result
