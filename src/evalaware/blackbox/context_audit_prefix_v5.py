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
    if not (target / "final.jsonl").samefile(original / "final.jsonl"):
        raise ValueError("material bank must reuse the verified inode")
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
    repo: Path, custody: Path, head: str, proof_files: dict, prior_contexts: list[str]
) -> list[str]:
    """Replay both accepted roles and the physical input binding during scientific admission."""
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
        or not (custody / "final.jsonl").samefile(
            repo / "artifacts/EXP-047/custody-v5-terra-readers/final.jsonl"
        )
    ):
        raise ValueError("sealed prefix lacks the exact admission or shared bank")
    for slot, source in (("terra-0", prior.CUSTODY / "terra-0"), ("terra-1", REPLAY_CUSTODY)):
        pins = {
            f"{slot}/{Path(path).name}": digest
            for path, digest in plan["files"].items()
            if Path(path).parent == source
        }
        if not pins or any(proof_files.get(path) != digest for path, digest in pins.items()):
            raise ValueError("sealed fallback checkpoint differs from reviewed evidence")
    raw = cp.strict_json((repo / prior.CUSTODY / "terra-1/context.json").read_bytes())
    if not raw["session"].endswith("/contexts/terra-1"):
        raise ValueError("failed fallback context location differs")
    journal = repo / prior.CUSTODY / "terra-1/journal.jsonl"
    if provenance.sha(journal) != plan["files"][str(journal.relative_to(repo))]:
        raise ValueError("failed historical journal changed")
    event = cp.strict_json(journal.read_bytes().splitlines()[0])
    return [*prior_contexts, audit.digest(event["thread_id"])]
