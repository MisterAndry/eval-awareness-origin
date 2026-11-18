"""ADR-0064 custody staging from the exact closed Terra checkpoint run."""

from __future__ import annotations

import os
import shutil
import subprocess
import time
from pathlib import Path

from evalaware.blackbox import context_judgment_ai_audit_v5 as audit
from evalaware.blackbox import context_material_checkpoints as checkpoints
from evalaware.blackbox import context_procedural_v5 as provenance
from evalaware.blackbox import context_transport_v5 as transport
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_caller import publish

ADR = "docs/decisions/ADR-0064-exp047-fallback-flag-clarification.md"
SUFFIX = "audit-continuation"
RELEASES = Path("experiments/EXP-047-s3-context-judgment-design/releases-v5-" + SUFFIX)
INTEGRATION = Path(f"configs/evals/context-judgment-integration-v5-{SUFFIX}.yaml")
CUSTODY = Path(f"artifacts/EXP-047/custody-v5-{SUFFIX}")
ORIGINAL_RELEASE = RELEASES.with_name("releases-v5-terra-readers") / "material.json"
PLAN = RELEASES / "audit-continuation.json"
PREFLIGHT = RELEASES / "audit-preflight-correction.json"
REVIEW_PROFILE = Path("configs/evals/ai-review-exp047-audit-continuation-v1.yaml")
CONTEXT_FOLDER = "material-audit-continuation"
HISTORICAL_ONLY = {"stop.json", "intent.json"}
VERSION = "exp047-audit-continuation-v1"
SPENT = CUSTODY.with_name("audit-continuation-v5-attempt.json")


def _git(repo: Path, ref: str, path: Path | str) -> bytes:
    return subprocess.check_output(["/usr/bin/git", "show", f"{ref}:{path}"], cwd=repo, timeout=15)


def _committed(repo: Path, head: str, path: Path | str) -> bytes:
    raw = _git(repo, head, path)
    if (repo / path).read_bytes() != raw or (repo / path).resolve() != repo / path:
        raise ValueError("reviewed exact audit continuation input required")
    return raw


def load_plan(repo: Path, head: str) -> tuple[dict, str]:
    """Read only the exact adopted plan and instruction covered by the new review."""
    plan = checkpoints.strict_json(_committed(repo, head, PLAN))
    adr = _committed(repo, head, ADR).decode()
    if (
        set(plan)
        != {
            "version",
            "original_head",
            "original_release_sha256",
            "historical_files",
            "historical_usage",
            "cpu_sha256",
            "exit_sha256",
            "diagnostic_journal_sha256",
            "diagnostic_usage",
            "prior_context_digests",
        }
        or plan["version"] != VERSION
        or len(set(plan["prior_context_digests"])) != 2
        or "**Status:** accepted" not in adr
        or _committed(repo, head, ORIGINAL_RELEASE)
        != _git(repo, plan["original_head"], ORIGINAL_RELEASE)
        or provenance.sha(repo / ORIGINAL_RELEASE) != plan["original_release_sha256"]
    ):
        raise ValueError("committed audit continuation or original release identity differs")
    quote = adr.split("Replace the ambiguous fallback flag instruction", 1)[1].split("\n\n")[1]
    if not all(line.startswith("> ") for line in quote.splitlines()):
        raise ValueError("closed fallback clarification block required")
    return plan, " ".join(line[2:] for line in quote.splitlines())


def load_preflight(repo: Path, head: str, plan: dict) -> dict:
    """Require the exact model-free prefix replay and ordered new prompt pins."""
    preflight = checkpoints.strict_json(_committed(repo, head, PREFLIGHT))
    if (
        preflight["status"] != "audit-preflight"
        or preflight["original_usage"] != plan["historical_usage"]
        or preflight["fallback_items"] != 464
        or len(set(preflight["packet_sha256s"])) != 8
        or preflight["diagnostic_usage"] != plan["diagnostic_usage"]
    ):
        raise ValueError("audit continuation preflight differs")
    return preflight


def mark_spent(
    repo: Path, release_path: Path, *, marker: Path = SPENT, version: str = VERSION
) -> None:
    """Claim the release exactly once outside the custody and scratch stores."""
    path = repo / marker
    if path.exists() or path.is_symlink():
        raise FileExistsError("audit continuation release already spent")
    publish(
        path,
        dict(
            version=version, release_sha256=provenance.sha(release_path), observed_ns=time.time_ns()
        ),
    )


def original_cpu(
    intent: dict,
    saved: dict,
    exit_record: dict,
    *,
    wall_now: int,
    now: int,
    boot: str,
    cores: int | None,
) -> float:
    """Charge the stopped worker's last CPU checkpoint and bounded unobserved tail."""
    if (
        boot != intent["boot"]
        or boot != saved["boot"]
        or intent["release_sha256"] != saved["release_sha256"]
        or exit_record["exit_code"] != 0
        or not exit_record["start_ns"] <= intent["observed_ns"] < exit_record["end_ns"] < wall_now
        or not intent["continuous_ns"] < saved["continuous_ns"] < now
        or not 0 <= saved["cpu"] <= 1800
        or type(cores) is not int
        or cores <= 0
    ):
        raise ValueError("historical worker CPU identity differs")
    elapsed_wall = wall_now - intent["observed_ns"]
    elapsed_continuous = now - intent["continuous_ns"]
    if abs(elapsed_wall - elapsed_continuous) > 5_000_000_000:
        raise ValueError("historical supervisor and continuous clocks diverged")
    tail = (
        exit_record["end_ns"]
        - intent["observed_ns"]
        - (saved["continuous_ns"] - intent["continuous_ns"])
    )
    if not -5_000_000_000 <= tail <= 5_000_000_000:
        raise ValueError("historical worker CPU tail exceeds the bound")
    return saved["cpu"] + (max(tail, 0) / 1e9 + 5) * cores


def verify_original(
    repo: Path, original: Path, scratch: Path, plan: dict, profile_path: Path
) -> tuple[dict, float]:
    """Authenticate closed custody, original process termination, and its CPU charge."""
    if original.resolve() != original or not original.is_dir():
        raise ValueError("original audit source directory differs")
    files = {}
    for path in original.rglob("*"):
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise ValueError("non-regular original audit evidence")
        if path.is_file():
            files[path.relative_to(original).as_posix()] = path
    if set(files) != set(plan["historical_files"]) | {"final.jsonl"}:
        raise ValueError("original audit evidence inventory differs")
    for name, digest in plan["historical_files"].items():
        if provenance.sha(files[name]) != digest:
            raise ValueError("original audit evidence bytes differ")
    intent = checkpoints.object_at(files["intent.json"])
    stop = checkpoints.object_at(files["stop.json"])
    if (
        intent["release_sha256"] != provenance.sha(repo / ORIGINAL_RELEASE)
        or stop["reason"] != "unresolved Sol fallback evidence/semantic issue"
        or stop["contexts_spent"] != plan["historical_usage"][0]
    ):
        raise ValueError("ineligible original fallback stop")
    diagnostic = scratch.parent / "flag-diagnostic"
    turn = diagnostic / "turn"
    session = diagnostic / "context"
    profile = launch.load_profile(profile_path)
    pointer = checkpoints.object_at(turn / "context.json")
    preview = launch.verify(session, profile_path, pointer["receipt_sha256"])
    prior = transport.blind_journal(
        (turn / "journal.jsonl").read_bytes(), profile, input_cap=48000, output_cap=24000
    )
    usage = plan["diagnostic_usage"]
    retained = launch.size(session) + sum(p.stat().st_size for p in turn.iterdir() if p.is_file())
    if (
        provenance.sha(turn / "journal.jsonl") != plan["diagnostic_journal_sha256"]
        or audit.digest(prior["context"]) != plan["prior_context_digests"][1]
        or [1, prior["input_tokens"], prior["output_tokens"], retained] != usage
        or usage[3] > 6_000_000
        or preview["role"] != "reader"
        or preview["packet_sha256"] != pointer["packet_sha256"]
        or prior["response"].encode() != (turn / "response.bin").read_bytes()
    ):
        raise ValueError("prior diagnostic evidence differs")
    saved = checkpoints.object_at(scratch.with_name("material-cpu.json"), plan["cpu_sha256"])
    exit_record = checkpoints.object_at(
        scratch.with_name("material-job") / "exit.json", plan["exit_sha256"]
    )
    cpu = original_cpu(
        intent,
        saved,
        exit_record,
        wall_now=time.time_ns(),
        now=checkpoints.continuous_ns(),
        boot=checkpoints.boot_session(),
        cores=os.cpu_count(),
    )
    return intent, cpu


def stage(
    repo: Path,
    target: Path,
    original: Path,
    plan: dict,
    release_sha256: str,
    cpu: float,
    *,
    reference_bank: bool = False,
) -> None:
    """Write the single new intent and independent byte copies of accepted artifacts."""
    target.mkdir(mode=0o700)
    publish(
        target / "intent.json",
        dict(version=VERSION, release_sha256=release_sha256, observed_ns=time.time_ns()),
    )
    publish(
        target / PLAN.name,
        dict(
            version=VERSION,
            plan_sha256=provenance.sha(repo / PLAN),
            original_stop_sha256=plan["historical_files"]["stop.json"],
            diagnostic_journal_sha256=plan["diagnostic_journal_sha256"],
            diagnostic_usage=plan["diagnostic_usage"],
            prior_context_digests=plan["prior_context_digests"],
            preflight_sha256=provenance.sha(repo / PREFLIGHT),
            original_cpu=cpu,
            original_usage=plan["historical_usage"],
        ),
    )
    for entry in sorted(original.iterdir()):
        if entry.name in HISTORICAL_ONLY or entry.name == "terra-0":
            continue
        if entry.is_dir():
            shutil.copytree(entry, target / entry.name)
        else:
            if entry.name == "final.jsonl":
                if reference_bank:
                    continue
                bank = checkpoints.object_at(original / "checkpoint-assembly.json")["files"][
                    entry.name
                ]
                if entry.stat().st_size > 5436817984 // 2:
                    raise ValueError("combined original and staged bank exceeds storage allowance")
                shutil.copyfile(entry, target / entry.name)
                if provenance.sha(target / entry.name) != bank:
                    raise ValueError("staged bank differs from the original checkpoint")
            else:
                shutil.copyfile(entry, target / entry.name)


def verify_assignments(custody: Path, packets: list[str], prior_contexts: list[str]) -> None:
    """Bind each accepted fallback and each fresh context to the reviewed assignment."""
    fallback = [custody / f"terra-{i}" for i in range(len(packets))]
    custodians = [custody / f"custodian-{i}" for i in range(16)]
    if set(custody.glob("terra-*")) != set(fallback) or set(custody.glob("custodian-*")) != set(
        custodians
    ):
        raise ValueError("accepted audit continuation slot coverage differs")
    for path, digest in zip(fallback, packets, strict=True):
        if checkpoints.object_at(path / "context.json")["packet_sha256"] != digest:
            raise ValueError("sealed fallback packet differs from its reviewed assignment")
    for path in fallback + custodians:
        process = checkpoints.object_at(path / "process.json")
        if audit.digest(process["context"]) in prior_contexts:
            raise ValueError("sealed audit role reused a historical exposure context")


def verify_seal_evidence(
    repo: Path, custody: Path, proof_files: dict, bank_sha256: str | None = None
) -> None:
    """Independently replay the accepted plan and exposure binding at scientific admission."""
    from evalaware.blackbox import context_audit_prefix_v5 as prefix

    astra = custody == repo / prefix.ASTRA_CUSTODY
    tail = astra or custody == repo / prefix.TAIL_CUSTODY
    prefixed = tail or custody == repo / prefix.CUSTODY
    released, spent_path, version = (
        (prefix.ASTRA_RELEASES, prefix.ASTRA_SPENT, prefix.ASTRA_VERSION)
        if astra
        else (prefix.TAIL_RELEASES, prefix.TAIL_SPENT, prefix.TAIL_VERSION)
        if tail
        else (prefix.RELEASES, prefix.SPENT, prefix.VERSION)
        if prefixed
        else (RELEASES, SPENT, VERSION)
    )
    release_path = released / "material.json"
    release = checkpoints.strict_json(_committed(repo, "HEAD", release_path))
    plan, _ = load_plan(repo, release["review_head"])
    preflight = load_preflight(repo, release["review_head"], plan)
    admission = checkpoints.object_at(custody / PLAN.name)
    spent = checkpoints.object_at(repo / spent_path)
    identities = {
        "version": version,
        "release_sha256": provenance.sha(repo / release_path),
    }
    copied_evidence = {
        name: digest
        for name, digest in plan["historical_files"].items()
        if name not in HISTORICAL_ONLY | {"final-parents.json"} and not name.startswith("terra-0/")
    }
    if (
        any(spent.get(key) != value for key, value in identities.items())
        or admission["version"] != VERSION
        or admission["plan_sha256"] != provenance.sha(repo / PLAN)
        or admission["preflight_sha256"] != provenance.sha(repo / PREFLIGHT)
        or admission["original_stop_sha256"] != plan["historical_files"]["stop.json"]
        or any(
            admission[key] != plan[key]
            for key in (
                "diagnostic_journal_sha256",
                "prior_context_digests",
                "diagnostic_usage",
            )
        )
        or admission["original_usage"] != plan["historical_usage"]
        or not 0 < admission["original_cpu"] < 1800
        or any(proof_files.get(name) != digest for name, digest in copied_evidence.items())
    ):
        raise ValueError("audit continuation admission record differs")
    blocked = plan["prior_context_digests"]
    if prefixed:
        blocked = prefix.verify_sealed_prefix(
            repo, custody, release["review_head"], proof_files, blocked, bank_sha256
        )
    packets = preflight["packet_sha256s"]
    if astra:
        packets = prefix.load_astra(repo, release["review_head"], packets)["packets"]
    verify_assignments(custody, packets, blocked)
