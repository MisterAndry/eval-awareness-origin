"""ADR-0066 admission of the two exact completed fallback checkpoints."""

from __future__ import annotations

import math
import shutil
from pathlib import Path

from evalaware.blackbox import context_audit_continuation_v5 as prior
from evalaware.blackbox import context_judgment_ai_audit_v5 as audit
from evalaware.blackbox import context_material_checkpoints as cp
from evalaware.blackbox import context_procedural_v5 as provenance
from evalaware.blackbox import context_transport_v5 as transport
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_caller import publish

SUFFIX = "audit-prefix"
RELEASES = prior.RELEASES.with_name(f"releases-v5-{SUFFIX}")
CUSTODY = prior.CUSTODY.with_name(f"custody-v5-{SUFFIX}")
INTEGRATION = prior.INTEGRATION.with_name(f"context-judgment-integration-v5-{SUFFIX}.yaml")
ADR = "docs/decisions/ADR-0066-exp047-admit-two-fallback-checkpoints.md"
PLAN = RELEASES / "audit-prefix.json"
PREFLIGHT = RELEASES / "audit-prefix-preflight.json"
REPLAY = prior.RELEASES / "packet-2-replay.json"
REPLAY_RESULT = prior.RELEASES.parent / "results/fallback-packet-2-replay-v1.json"
REPLAY_CUSTODY = prior.CUSTODY.with_name("audit-packet-2-replay-v1")
REPLAY_MARKER = prior.CUSTODY.with_name("audit-packet-2-replay-v1-attempt.json")
SPENT = prior.CUSTODY.with_name("audit-prefix-v5-attempt.json")
TERMINAL = prior.CUSTODY.with_name("audit-prefix-v5-terminal.json")
REVIEW_CONFIRMATION = RELEASES / "review-confirmation-v2.json"
REVIEW_EVIDENCE = RELEASES / "review-evidence.json"
CONTEXT_FOLDER = "material-audit-prefix"
VERSION = "exp047-audit-prefix-v1"
ROLE_FILES = {
    "attempt.json",
    "context.json",
    "journal.jsonl",
    "process.json",
    "response.bin",
    "stderr.bin",
}


def load(repo: Path, head: str) -> dict:
    """Read the reviewed prefix and the exact original and replay releases."""
    if b"**Status:** accepted" not in prior._committed(repo, head, ADR):
        raise ValueError("accepted EXP-047 prefix amendment required")
    plan = cp.strict_json(prior._committed(repo, head, PLAN))
    if (
        set(plan)
        != {
            "version",
            "files",
            "released",
            "prior_usage",
            "unknown_usage_reserve",
            "prior_cpu",
            "previous_worker_seconds",
            "previous_job",
        }
        or plan["version"] != VERSION
        or plan["unknown_usage_reserve"] != [1, 48000, 24000]
        or plan["prior_usage"] != [21, 468944, 132236]
        or plan["prior_cpu"] != 1459
        or plan["previous_worker_seconds"] != 245.76
        or set(plan["previous_job"]) != {"stderr.log", "stdout.json", "exit.json"}
        or set(plan["files"])
        != {
            str(path)
            for path in (
                prior.CUSTODY / "stop.json",
                *(prior.CUSTODY / "terra-0" / name for name in ROLE_FILES),
                *(REPLAY_CUSTODY / name for name in ROLE_FILES),
                *(
                    prior.CUSTODY / "terra-1" / name
                    for name in ROLE_FILES - {"process.json", "response.bin"}
                ),
            )
        }
        or set(plan["released"])
        != {
            str(path)
            for path in (
                REPLAY,
                REPLAY_RESULT,
                prior.RELEASES / "material.json",
            )
        }
    ):
        raise ValueError("EXP-047 prefix allocation or closed plan differs")
    for path, digest in plan["released"].items():
        if transport.raw_hash(prior._committed(repo, head, path)) != digest:
            raise ValueError("reviewed prefix release bytes differ")
    return plan


def context_for(scratch: Path, slot: str) -> Path:
    """Derive the exact original or new context location for this slot."""
    if slot == "terra-0":
        return scratch / prior.CONTEXT_FOLDER / "contexts" / slot
    if slot == "terra-1":
        return scratch / "packet-2-replay/context"
    if slot.startswith(("terra-", "custodian-")):
        return scratch / CONTEXT_FOLDER / "contexts" / slot
    return scratch / "material/contexts" / slot


def bank_path(repo: Path, custody: Path) -> Path:
    """Select the original verified bank by exact location without creating an alias."""
    if custody == repo / CUSTODY:
        if (custody / "final.jsonl").exists() or (custody / "final.jsonl").is_symlink():
            raise ValueError("prefix custody cannot shadow the original bank")
        original = repo / "artifacts/EXP-047/custody-v5-terra-readers/final.jsonl"
        if original.resolve() != original or not original.is_file():
            raise ValueError("original material bank must be regular at its pinned path")
        return original
    return custody / "final.jsonl"


def verify_bank_digest(repo: Path, head: str, digest: str | None) -> None:
    """Bind the sealed digest to the independently reviewed original assembly receipt."""
    original, _ = prior.load_plan(repo, head)
    checkpoint = repo / "artifacts/EXP-047/custody-v5-terra-readers/checkpoint-assembly.json"
    pinned = cp.object_at(checkpoint, original["historical_files"][checkpoint.name])
    if digest != pinned["files"]["final.jsonl"]:
        raise ValueError("sealed material bank differs from the original assembly digest")


def require_preflight(repo: Path, head: str, plan: dict, packet: str) -> None:
    """Bind the actual model-free replay and third packet preview before launch."""
    measured = cp.strict_json(prior._committed(repo, head, PREFLIGHT))
    if (
        measured["status"] != "audit-prefix-preflight"
        or measured["verified_prefix_items"] != 118
        or measured["remaining_fallback"] != 346
        or measured["prior_cpu"] != plan["prior_cpu"]
        or measured["prior_material_usage"] != plan["prior_usage"]
        or measured["next_packet_sha256"] != packet
        or not audit.HEX.fullmatch(measured["preview_receipt_sha256"])
    ):
        raise ValueError("reviewed exact prefix replay and third packet required")


def verify_review(repo: Path, head: str) -> None:
    """Admit only the official same-context PASS for the exact corrected head and packet."""
    from evalaware.blackbox.context_review_v5 import require_verification

    launch_record = cp.strict_json(prior._committed(repo, "HEAD", REVIEW_CONFIRMATION))
    readout = cp.strict_json(prior._committed(repo, "HEAD", REVIEW_EVIDENCE))
    profile = launch.load_profile(repo / prior.REVIEW_PROFILE)
    visits = Path(profile.scratch_root) / "reviews"
    old = cp.object_at(visits / "prefix-preuse/output/accepted-review.json")
    initial = cp.strict_json(prior._committed(repo, "HEAD", RELEASES / "review-preuse.json"))
    followup = visits / "prefix-preuse-followup-v2"
    journal = (followup / "output/journal.jsonl").read_bytes()
    command = profile.review_verification_command
    checked = transport.reviewer_journal(
        journal, input_cap=None, output_cap=None, allowed_commands=[command]
    )
    require_verification(journal)
    answer = cp.strict_json(checked["response"].encode())
    if (
        launch_record["kind"] != "prefix-preuse-confirmation"
        or launch_record["head"] != head
        or readout["head"] != head
        or launch_record["profile_sha256"] != provenance.sha(repo / prior.REVIEW_PROFILE)
        or launch_record["packet_sha256"] != provenance.sha(followup / "packet.txt")
        or launch_record["preview_sha256"] != provenance.sha(followup / "preview.json")
        or readout["packet_sha256"] != launch_record["packet_sha256"]
        or readout["journal_sha256"] != transport.raw_hash(journal)
        or initial["kind"] != "prefix-preuse"
        or old["input_sha256"] != initial["packet_sha256"]
        or old["answer"]["review_head"] != initial["head"]
        or old["answer"]["verdict"] != "FIX-BEFORE-USE"
        or checked["context"] != old["context"]
        or launch_record["context_sha256"] != audit.digest(old["context"])
        or answer.get("verdict") != "PASS"
        or answer.get("review_head") != head
    ):
        raise ValueError("exact independent audit-prefix confirmation PASS required")


def record_terminal(repo: Path, release: Path, head: str, result: dict) -> None:
    """Publish a release-bound outcome only after the worker stopped or sealed."""
    publish(
        repo / TERMINAL,
        dict(
            version=VERSION, release_sha256=provenance.sha(release), review_head=head, result=result
        ),
    )


def verify_terminal(repo: Path) -> tuple[str, bytes]:
    """Reject a premature outcome review or an outcome of a different release."""
    release_path = RELEASES / "material.json"
    release_raw = prior._committed(repo, "HEAD", release_path)
    release = cp.strict_json(release_raw)
    expected = transport.raw_hash(release_raw)
    started = cp.object_at(repo / SPENT)
    terminal = cp.object_at(repo / TERMINAL)
    if (
        started["version"] != VERSION
        or terminal["version"] != VERSION
        or started["release_sha256"] != expected
        or terminal["release_sha256"] != expected
        or terminal["review_head"] != release["review_head"]
    ):
        raise ValueError("exact terminal outcome from this prefix release required")
    result = terminal["result"]
    evidence = {"sealed": "seal", "technical-stop": "stop"}.get(result["status"])
    if (
        evidence is None
        or provenance.sha(repo / CUSTODY / f"{evidence}.json") != result[f"{evidence}_sha256"]
    ):
        raise ValueError("closed prefix seal or stop evidence required")
    verify_review(repo, release["review_head"])
    digest = provenance.sha(repo / TERMINAL)
    header = cp.json_bytes(dict(terminal_sha256=digest, **terminal))
    return digest, b"Exact EXP-047 terminal receipt being reviewed:\n" + header + b"\n"


def verify_result_packet(repo: Path, terminal_sha256: str, packet: bytes) -> None:
    """Require both the result launch and actual model packet to name this verified terminal."""
    expected, header = verify_terminal(repo)
    if terminal_sha256 != expected or not packet.startswith(header):
        raise ValueError("outcome review packet differs from the exact terminal receipt")


def verify_sources(
    repo: Path,
    plan: dict,
    prefix_cpu: float,
    original_scratch: Path,
    profile: Path,
    packets: list[str],
) -> tuple[set[str], int]:
    """Authenticate both completed, distinct contexts, and reserve the failed turn."""
    old = repo / prior.CUSTODY
    replay = repo / REPLAY_CUSTODY
    for name, digest in plan["files"].items():
        path = repo / name
        if path.resolve() != path or not path.is_file() or provenance.sha(path) != digest:
            raise ValueError("historical prefix evidence differs")
    if (
        set(old.glob("terra-*")) != {old / "terra-0", old / "terra-1"}
        or (old / "seal.json").exists()
    ):
        raise ValueError("historical prefix is ineligible")
    stop = cp.object_at(old / "stop.json")
    if stop["reason"] != "role transport failed; attempt spent" or stop["contexts_spent"] != 20:
        raise ValueError("historical prefix stop differs")
    if (old / "terra-1/process.json").exists() or (old / "terra-1/response.bin").exists():
        raise ValueError("a failed transport cannot have a completed response")
    raw = (old / "terra-1/journal.jsonl").read_bytes()
    events = [cp.strict_json(line) for line in raw.splitlines()]
    if events[-1]["type"] != "turn.failed" or b"idle timeout waiting for SSE" not in raw:
        raise ValueError("historical transport terminal differs")
    threads = [e["thread_id"] for e in events if e["type"] == "thread.started"]
    if len(threads) != 1:
        raise ValueError("exactly one failed historical thread required")
    job = Path(launch.load_profile(repo / prior.REVIEW_PROFILE).scratch_root) / "material-job"
    if any(provenance.sha(job / name) != digest for name, digest in plan["previous_job"].items()):
        raise ValueError("historical worker timing evidence differs")
    timing = dict(line.split() for line in (job / "stderr.log").read_text().splitlines())
    if (
        round(float(timing["user"]) + float(timing["sys"]), 2) != plan["previous_worker_seconds"]
        or cp.object_at(job / "exit.json")["exit_code"] != 0
        or cp.object_at(job / "stdout.json")["stop_sha256"]
        != plan["files"][str(prior.CUSTODY / "stop.json")]
    ):
        raise ValueError("historical worker termination or recorded CPU differs")
    released = cp.object_at(repo / REPLAY)
    outcome = cp.object_at(repo / REPLAY_RESULT)
    marker = cp.object_at(repo / REPLAY_MARKER)
    if (
        marker["plan_sha256"] != plan["released"][str(REPLAY)]
        or marker["receipt_sha256"] != released["preview_receipt_sha256"]
        or outcome["release_sha256"] != marker["plan_sha256"]
        or outcome["status"] != "packet-pass"
        or outcome["worker_exit"] != 0
        or outcome["assigned"] != 59
        or outcome["accepted"] != 59
        or math.ceil(
            math.ceil(prefix_cpu + plan["previous_worker_seconds"] + 0.02) + outcome["cpu_seconds"]
        )
        != plan["prior_cpu"]
    ):
        raise ValueError("exact passing packet replay or CPU debit differs")
    profile_role = launch.SOL_FALLBACK + (48000, 24000)
    results = []
    for index, folder in enumerate((old / "terra-0", replay)):
        result, _ = transport.replay_role(
            folder,
            context_for(original_scratch.parent, f"terra-{index}"),
            profile,
            role="terra",
            requested=profile_role,
            packet_sha256=packets[index],
        )
        results.append(result)
    if (
        results[1]["journal_sha256"] != outcome["journal_sha256"]
        or results[1]["output_sha256"] != outcome["response_sha256"]
        or len({threads[0], *(row["context"] for row in results)}) != 3
    ):
        raise ValueError("prefix role response provenance differs")
    retained = transport.context_total(original_scratch.with_name(prior.CONTEXT_FOLDER))
    retained += launch.size(context_for(original_scratch.parent, "terra-1"))
    return {audit.digest(threads[0])}, retained


def stage(repo: Path, target: Path, original: Path, plan: dict, release: str) -> None:
    """Preserve historical custody and stage only the two exact packet journals."""
    for slot, source in (
        ("terra-0", repo / prior.CUSTODY / "terra-0"),
        ("terra-1", repo / REPLAY_CUSTODY),
    ):
        shutil.copytree(source, target / slot)
        for path in (target / slot).iterdir():
            if provenance.sha(path) != plan["files"][str(source.relative_to(repo) / path.name)]:
                raise ValueError("staged fallback checkpoint differs")
    if bank_path(repo, target) != original / "final.jsonl":
        raise ValueError("material bank must use the original source path")
    publish(
        target / PLAN.name,
        dict(
            version=VERSION,
            release_sha256=release,
            plan_sha256=provenance.sha(repo / PLAN),
            original_cpu=plan["prior_cpu"],
            original_usage=plan["prior_usage"],
        ),
    )


def verify_sealed_prefix(
    repo: Path,
    custody: Path,
    head: str,
    proof_files: dict,
    prior_contexts: list[str],
    bank_sha256: str | None,
) -> list[str]:
    """Replay both accepted roles and the physical input binding during scientific admission."""
    verify_review(repo, head)
    verify_bank_digest(repo, head, bank_sha256)
    plan = load(repo, head)
    marker = cp.object_at(repo / SPENT)
    record = cp.object_at(custody / PLAN.name)
    if (
        set(record)
        != {"version", "release_sha256", "plan_sha256", "original_cpu", "original_usage"}
        or record["version"] != VERSION
        or marker["version"] != VERSION
        or marker["release_sha256"] != record["release_sha256"]
        or record["release_sha256"] != provenance.sha(repo / RELEASES / "material.json")
        or record["plan_sha256"] != provenance.sha(repo / PLAN)
        or record["original_cpu"] != plan["prior_cpu"]
        or record["original_usage"] != plan["prior_usage"]
    ):
        raise ValueError("sealed prefix lacks the exact admission or shared bank")
    bank_path(repo, custody)
    for slot, source in (("terra-0", prior.CUSTODY / "terra-0"), ("terra-1", REPLAY_CUSTODY)):
        pins = {
            f"{slot}/{Path(path).name}": digest
            for path, digest in plan["files"].items()
            if Path(path).parent == source
        }
        if not pins or any(proof_files.get(path) != digest for path, digest in pins.items()):
            raise ValueError("sealed fallback checkpoint differs from reviewed evidence")
    failed_context = prior.CUSTODY / "terra-1/context.json"
    raw = cp.object_at(repo / failed_context, plan["files"][str(failed_context)])
    if not raw["session"].endswith("/contexts/terra-1"):
        raise ValueError("failed fallback context location differs")
    journal = repo / prior.CUSTODY / "terra-1/journal.jsonl"
    if provenance.sha(journal) != plan["files"][str(journal.relative_to(repo))]:
        raise ValueError("failed historical journal changed")
    event = cp.strict_json(journal.read_bytes().splitlines()[0])
    return [*prior_contexts, audit.digest(event["thread_id"])]
