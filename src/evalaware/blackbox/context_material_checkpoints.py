"""Custody-only checkpoints for the EXP-047 Terra reader continuation."""

from __future__ import annotations

import fcntl
import json
import os
import re
import subprocess
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from uuid import UUID

from evalaware.blackbox import context_procedural_v5 as provenance
from evalaware.blackbox import context_transport_v5 as transport
from evalaware.blackbox.context_judgment_caller import json_bytes, publish, sync_dir
from evalaware.blackbox.context_judgment_receipt import read_bound, strict_json

ASSEMBLY_FILES = (
    "final.jsonl",
    "final-parents.json",
    "disjointness.json",
    "mechanical.json",
    "solutions.json",
)


def boot_session() -> str:
    """Bind resumable local accounting to the current macOS boot."""
    boot = subprocess.check_output(["/usr/sbin/sysctl", "-n", "kern.bootsessionuuid"], timeout=5)
    return str(UUID(boot.decode().strip()))


def continuous_ns() -> int:
    """Return the Darwin clock that advances during sleep and ignores clock adjustments."""
    return time.clock_gettime_ns(time.CLOCK_MONOTONIC_RAW)


def elapsed_seconds(boot: str, original_boot: str, start: int) -> float:
    """Measure original elapsed time only on the same continuous boot clock."""
    if boot != original_boot or type(start) is not int or start < 0:
        raise ValueError("material clock continuity changed")
    elapsed = continuous_ns() - start
    if elapsed < 0:
        raise ValueError("material clock continuity changed")
    return elapsed / 1e9


@contextmanager
def exclusive(scratch: Path) -> Iterator[None]:
    """Serialize use of this route across its detached local workers."""
    with scratch.with_name("material.lock").open("ab") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def object_at(path: Path, expected: str = "") -> dict:
    """Read an exact regular custody object within the registered audit allowance."""
    return strict_json(read_bound(path, 40_000_000, expected)[0])


def preserve(path: Path, value: dict) -> None:
    """Publish once, or verify that an already published value agrees."""
    if path.exists():
        if object_at(path) != value:
            raise ValueError("completed material record changed")
    else:
        publish(path, value)


def assembly(
    root: Path,
    author_sha256: str,
    assemble: Callable[[], dict],
    guard: Callable[[], None],
    *,
    shared_bank: Path | None = None,
) -> dict:
    """Reuse the exact checked bank and its private audit inputs, or finish the pending stage."""
    checkpoint = root / "checkpoint-assembly.json"
    if checkpoint.exists():
        saved = object_at(checkpoint)
        if (
            saved["author_sha256"] != author_sha256
            or set(saved["files"]) != set(ASSEMBLY_FILES)
            or transport.raw_hash(json_bytes(saved["material"])) != saved["material_sha256"]
        ):
            raise ValueError("assembly checkpoint dependencies changed")
        for name, digest in saved["files"].items():
            file = shared_bank if name == "final.jsonl" and shared_bank is not None else root / name
            if file.is_symlink() or not file.is_file() or provenance.sha(file) != digest:
                raise ValueError("checked assembly bytes changed")
            guard()
        return saved["material"]
    if shared_bank is not None:
        raise ValueError("shared bank requires an existing assembly checkpoint")
    partial = [root / name for name in ASSEMBLY_FILES if (root / name).exists()]
    if partial:
        archive = root.with_name(root.name + "-partial-assembly")
        archive.mkdir(mode=0o700)
        for path in partial:
            if path.is_symlink() or not path.is_file():
                raise ValueError("invalid interrupted assembly artifact")
            path.rename(archive / path.name)
        sync_dir(archive)
        sync_dir(root)
    guard()
    result = assemble()
    files = {name: provenance.sha(root / name) for name in ASSEMBLY_FILES}
    publish(
        checkpoint,
        dict(
            author_sha256=author_sha256,
            files=files,
            material=result,
            material_sha256=transport.raw_hash(json_bytes(result)),
        ),
    )
    guard()
    return result


def author(
    root: Path,
    trials: Path,
    contexts: Path,
    profile: Path,
    packets: tuple[bytes, ...],
    requested: tuple[str, str, int, int],
) -> tuple[dict, tuple[int, int, int]]:
    """Rebind preselection to its original journals and charge every spent trial."""
    saved = object_at(root / "author-selection.json")
    selected = saved["selected"]
    outcomes = saved["trials"]
    if (
        type(selected) is not int
        or not 0 <= selected < len(packets)
        or len(outcomes) != selected + 1
    ):
        raise ValueError("invalid saved author selection")
    total_input = total_output = 0
    for index, outcome in enumerate(outcomes):
        directory = root / "author-0" if index == selected else trials / f"author-{index}"
        result, response = transport.replay_role(
            directory,
            contexts / f"author-{index}",
            profile,
            role="author",
            requested=requested,
            packet_sha256=transport.raw_hash(packets[index]),
        )
        if (
            outcome != object_at(trials / f"trial-{index}.json")
            or outcome["index"] != index
            or outcome["status"] != ("selected" if index == selected else "rejected")
            or outcome["packet_sha256"] != result["input_sha256"]
            or any(
                outcome[key] != result[key]
                for key in ("journal_sha256", "input_tokens", "output_tokens")
            )
        ):
            raise ValueError("saved author preselection evidence differs")
        total_input += result["input_tokens"]
        total_output += result["output_tokens"]
    result["answer"] = strict_json(response)
    return result, (len(outcomes), total_input, total_output)


class CpuAccounting:
    """Retain CPU expenditure across local process loss within the original limit."""

    def __init__(self, path: Path, release_sha256: str, boot: str, *, resume: bool) -> None:
        self.path = path
        self.release_sha256 = release_sha256
        self.boot = boot
        self.last_ns = 0
        self.prior = 0.0
        if resume:
            old = object_at(path)
            gap = elapsed_seconds(boot, old["boot"], old["continuous_ns"])
            if old["release_sha256"] != release_sha256 or not 0 <= old["cpu"]:
                raise ValueError("material accounting identity changed")
            # Even a parallel child cannot have consumed more than this bound.
            self.prior = old["cpu"] + gap * (os.cpu_count() or 1)
        elif path.exists():
            raise ValueError("existing material accounting requires resume")

    def record(self, cpu: float, *, force: bool = False) -> None:
        """Durably replace only the latest conservative resource checkpoint."""
        now = continuous_ns()
        if force or now - self.last_ns >= 5_000_000_000:
            payload = dict(
                release_sha256=self.release_sha256, boot=self.boot, continuous_ns=now, cpu=cpu
            )
            temp = self.path.with_suffix(".next")
            if self.path.is_symlink() or temp.is_symlink():
                raise ValueError("linked CPU accounting record")
            with temp.open("wb") as stream:
                stream.write(json_bytes(payload))
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp, self.path)
            sync_dir(self.path.parent)
            self.last_ns = now


def coverage_failure(answer: bytes, expected: list[int]) -> bool:
    """Return whether the original response failed strict JSON or ordered coverage."""
    from evalaware.blackbox.context_roles_v5 import _answers

    try:
        _answers({"answer": strict_json(answer)}, expected)
    except ValueError:
        return True
    return False


def reader_replacement(
    root: Path,
    slot: str,
    contexts: Path,
    profile: Path,
    requested: tuple[str, str, int, int],
    packet_sha256: str,
    ids: list[int],
    *,
    prepare: bool,
) -> dict:
    """Validate and preserve one complete but malformed or incomplete reader response."""
    if not re.fullmatch(r"reader[01]-[0-7]", slot):
        raise ValueError("replacement outside the registered reader slots")
    marker = root / "reader-replacement.json"
    archived = root / "replaced-reader" / slot
    directory = root / slot
    source = directory if not archived.exists() and prepare else archived
    failed, raw = transport.replay_role(
        source,
        contexts / slot,
        profile,
        role="reader",
        requested=requested,
        packet_sha256=packet_sha256,
    )
    if not coverage_failure(raw, ids):
        raise ValueError("original reader passed format and coverage")
    record = dict(
        slot=slot,
        packet_sha256=packet_sha256,
        ids=ids,
        journal_sha256=failed["journal_sha256"],
        response_sha256=failed["output_sha256"],
    )
    if prepare:
        preserve(marker, record)
        if source == directory:
            archived.parent.mkdir(mode=0o700, exist_ok=True)
            directory.rename(archived)
            sync_dir(archived.parent)
            sync_dir(root)
    else:
        if object_at(marker) != record:
            raise ValueError("reader replacement record differs")
        accepted, answer = transport.replay_role(
            directory,
            contexts / (slot + "-replacement"),
            profile,
            role="reader",
            requested=requested,
            packet_sha256=packet_sha256,
        )
        if (
            failed["context"] == accepted["context"]
            or failed["ended_ns"] >= accepted["started_ns"]
            or coverage_failure(answer, ids)
        ):
            raise ValueError("reader replacement context or coverage differs")
    return failed


def verify_replacement(root: Path, profile_path: Path) -> None:
    """Replay both journals for the one admitted reader replacement."""
    from evalaware.blackbox.context_roles_v5 import load
    from evalaware.blackbox.role_launch_v2 import (
        TERRA_READERS_PROFILE_ID,
        author_packets,
        load_profile,
    )
    from evalaware.utils.paths import REPO_ROOT

    profile = load_profile(profile_path)
    if profile.id != TERRA_READERS_PROFILE_ID:
        raise ValueError("reader replacement outside the reviewed route")
    roles = load(REPO_ROOT / profile.roles_config)
    reader = roles.reader
    original_author = roles.author
    contexts = Path(roles.scratch_dir) / "contexts"
    _, usage = author(
        root,
        root.with_name(root.name + "-author-trials"),
        contexts,
        profile_path,
        author_packets(REPO_ROOT, profile),
        (
            original_author.model,
            original_author.effort,
            original_author.input_tokens,
            original_author.output_tokens,
        ),
    )
    if usage[0] > 2:
        raise ValueError("reader replacement requires at most two author trials")
    saved = object_at(root / "reader-replacement.json")
    slot = saved["slot"]
    if not re.fullmatch(r"reader[01]-[0-7]", slot):
        raise ValueError("invalid preserved reader slot")
    packet = (contexts / slot / "evidence/packet.bin").read_bytes()
    entries = json.loads(packet.rsplit(b"\n", 1)[-1])
    if (
        saved["packet_sha256"] != transport.raw_hash(packet)
        or saved["ids"] != [entry["id"] for entry in entries]
        or transport.context_total(contexts.parent) > roles.max_context_bytes
        or len(list(contexts.iterdir())) > 43
    ):
        raise ValueError("preserved reader allocation or assigned IDs differ")
    reader_replacement(
        root,
        slot,
        contexts,
        profile_path,
        (reader.model, reader.effort, reader.input_tokens, reader.output_tokens),
        saved["packet_sha256"],
        saved["ids"],
        prepare=False,
    )


def sealed(root: Path, profile: Path, review_sha256: str, release_sha256: str) -> dict:
    """Return an already completed, exact material seal without replaying the audit."""
    from evalaware.blackbox import context_judgment_ai_audit_v5 as audit
    from evalaware.blackbox import role_launch_v2 as launch
    from evalaware.utils.paths import REPO_ROOT

    path = root / "seal.json"
    result = object_at(path)
    bindings = result["bindings"]
    roles_config = REPO_ROOT / launch.load_profile(profile).roles_config
    expected = provenance.implementation_bindings(REPO_ROOT, roles_config, profile, review_sha256)
    if (
        root.is_symlink()
        or result["version"] != "exp047-custody-v5"
        or any(bindings.get(name) != value for name, value in expected.items())
        or result["seal_sha256"]
        or object_at(root / "intent.json")["release_sha256"] != release_sha256
        or (root / "final.jsonl").is_symlink()
        or (root / "final-parents.json").is_symlink()
        or provenance.sha(root / "final.jsonl") != bindings["bank"]
        or provenance.sha(root / "final-parents.json") != result["parents_sha256"]
    ):
        raise ValueError("saved material seal identity changed")
    audit.consume(
        json_bytes(result["audit"]),
        {**bindings, **expected},
        author_identity=launch.SOL_AUTHOR,
        reader_identity=launch.TERRA_READERS,
        fallback_identity=launch.SOL_FALLBACK,
        allow_reader_replacement=True,
    )
    provenance.verify_evidence(
        root,
        bindings["custody_proof"],
        profile,
        reader_replaced=result["audit"]["checks"]["no_retries"] is False,
    )
    return dict(
        status="sealed", seal_sha256=provenance.sha(path), bank_sha256=bindings["bank"], reused=True
    )
