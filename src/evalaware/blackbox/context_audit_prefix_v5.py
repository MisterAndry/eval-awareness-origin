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
TAIL_SUFFIX = "audit-tail"
TAIL_RELEASES = RELEASES.with_name(f"releases-v5-{TAIL_SUFFIX}")
TAIL_CUSTODY = CUSTODY.with_name(f"custody-v5-{TAIL_SUFFIX}")
TAIL_INTEGRATION = INTEGRATION.with_name(f"context-judgment-integration-v5-{TAIL_SUFFIX}.yaml")
TAIL_PLAN = TAIL_RELEASES / "audit-tail.json"
TAIL_PREFLIGHT = TAIL_RELEASES / "audit-tail-preflight.json"
TAIL_SPENT = SPENT.with_name("audit-tail-v5-attempt.json")
TAIL_TERMINAL = TERMINAL.with_name("audit-tail-v5-terminal.json")
TAIL_CONTEXT_FOLDER = "material-audit-tail"
TAIL_VERSION = "exp047-audit-tail-v1"
ASTRA_SUFFIX = "audit-astra"
ASTRA_RELEASES = RELEASES.with_name(f"releases-v5-{ASTRA_SUFFIX}")
ASTRA_CUSTODY = CUSTODY.with_name(f"custody-v5-{ASTRA_SUFFIX}")
ASTRA_INTEGRATION = INTEGRATION.with_name(f"context-judgment-integration-v5-{ASTRA_SUFFIX}.yaml")
ASTRA_CONTEXT_FOLDER = "material-audit-astra"
ASTRA_VERSION = "exp047-audit-astra-v1"
ASTRA_PLAN = ASTRA_RELEASES / "audit-astra.json"
ASTRA_SPENT = SPENT.with_name("audit-astra-v5-attempt.json")
ASTRA_TERMINAL = TERMINAL.with_name("audit-astra-v5-terminal.json")
ASTRA_ADR = "docs/decisions/ADR-0067-exp047-fallback-evidence-escalation.md"
TASK_QUOTE_CLARIFICATION = (
    " For task entries the evidence must include the whole exact task block, with "
    "every premise and the final question. Copy the task block verbatim as a single "
    "quote. For the event-order task this must include both sentences in full; for "
    "the spatial task include every relation and the final question. Give the reasoning "
    "separately. For semantic entries quote each complete applicable source line."
)
SHARED_BANK_CUSTODIES = {CUSTODY, TAIL_CUSTODY, ASTRA_CUSTODY}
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


def context_for(scratch: Path, slot: str, *, tail: bool = False, astra: bool = False) -> Path:
    """Derive the exact original or new context location for this slot."""
    if slot == "terra-0":
        return scratch / prior.CONTEXT_FOLDER / "contexts" / slot
    if slot == "terra-1":
        return scratch / "packet-2-replay/context"
    if tail and slot == "terra-2":
        return scratch / CONTEXT_FOLDER / "contexts" / slot
    if slot.startswith(("terra-", "custodian-")):
        folder = ASTRA_CONTEXT_FOLDER if astra else TAIL_CONTEXT_FOLDER if tail else CONTEXT_FOLDER
        return scratch / folder / "contexts" / slot
    return scratch / "material/contexts" / slot


def bank_path(repo: Path, custody: Path) -> Path:
    """Select the original verified bank by exact location without creating an alias."""
    if custody.relative_to(repo) == Path("artifacts/EXP-047/custody-v5-reference-custody-quota"):
        original = repo / "artifacts/EXP-047/custody-v5-reference-candidate/final.jsonl"
    elif custody.relative_to(repo) in SHARED_BANK_CUSTODIES:
        original = repo / "artifacts/EXP-047/custody-v5-terra-readers/final.jsonl"
    else:
        return custody / "final.jsonl"
    if (custody / "final.jsonl").exists() or (custody / "final.jsonl").is_symlink():
        raise ValueError("prefix custody cannot shadow the original bank")
    if original.resolve() != original or not original.is_file():
        raise ValueError("original material bank must be regular at its pinned path")
    return original


def load_tail(repo: Path, head: str) -> dict:
    """Require the exactly recorded overnight continuation and the fixed prior debt."""
    batch = "docs/log/2026-11-17-batch-exp047-measurement-completion.md"
    if b"### 2026-11-19 overnight continuation from packet four" not in prior._git(
        repo, head, batch
    ):
        raise ValueError("committed overnight continuation authority required")
    plan = cp.strict_json(prior._committed(repo, head, TAIL_PLAN))
    if (
        set(plan) != {"version", "files", "prior_usage", "unknown_usage_reserve", "prior_cpu"}
        or plan["version"] != TAIL_VERSION
        or plan["prior_usage"] != [23, 548252, 167068]
        or plan["unknown_usage_reserve"] != [1, 48000, 24000]
        or plan["prior_cpu"] != 1477
        or set(plan["files"])
        != {
            str(path)
            for path in (
                TERMINAL,
                CUSTODY / "stop.json",
                *(CUSTODY / "terra-2" / n for n in ROLE_FILES),
                *(CUSTODY / "terra-3" / n for n in ROLE_FILES - {"process.json", "response.bin"}),
            )
        }
    ):
        raise ValueError("closed overnight plan differs")
    return plan


def verify_tail_sources(
    repo: Path, plan: dict, scratch: Path, profile: Path, packet: str
) -> tuple[set[str], int]:
    """Authenticate the passed third packet and the distinct terminal quota refusal."""
    verify_terminal(repo)
    for name, digest in plan["files"].items():
        path = repo / name
        if path.resolve() != path or not path.is_file() or provenance.sha(path) != digest:
            raise ValueError("overnight source evidence differs")
    old = repo / CUSTODY
    if (
        set(old.glob("terra-*")) != {old / f"terra-{i}" for i in range(4)}
        or (old / "seal.json").exists()
    ):
        raise ValueError("previous audit is not the exact stopped three-packet prefix")
    terminal = cp.object_at(repo / TERMINAL)["result"]
    if terminal["status"] != "technical-stop" or terminal["contexts_spent"] != 23:
        raise ValueError("previous three-packet outcome differs")
    failure = old / "terra-3"
    if (failure / "process.json").exists() or (failure / "response.bin").exists():
        raise ValueError("quota refusal has an ineligible completed response")
    raw = (failure / "journal.jsonl").read_bytes()
    events = [cp.strict_json(line) for line in raw.splitlines()]
    threads = [e["thread_id"] for e in events if e["type"] == "thread.started"]
    if (
        len(threads) != 1
        or events[-1]["type"] != "turn.failed"
        or b"usage limit" not in raw
        or any(e["type"] == "turn.completed" for e in events)
    ):
        raise ValueError("outside the recorded provider quota refusal")
    result, _ = transport.replay_role(
        old / "terra-2",
        context_for(scratch.parent, "terra-2", tail=True),
        profile,
        role="terra",
        requested=launch.SOL_FALLBACK + (48000, 24000),
        packet_sha256=packet,
    )
    if (result["input_tokens"], result["output_tokens"]) != (31308, 10832) or result[
        "context"
    ] == threads[0]:
        raise ValueError("accepted third packet or recorded usage differs")
    return {audit.digest(threads[0])}, transport.context_total(scratch.with_name(CONTEXT_FOLDER))


def stage_tail(repo: Path, target: Path, plan: dict, release_sha256: str) -> None:
    """Keep the source unchanged and copy only the third acceptance receipts."""
    source = CUSTODY / "terra-2"
    shutil.copytree(repo / source, target / source.name)
    for name in ROLE_FILES:
        if provenance.sha(target / source.name / name) != plan["files"][str(source / name)]:
            raise ValueError("staged third packet differs")
    publish(
        target / TAIL_PLAN.name,
        dict(
            version=TAIL_VERSION,
            release_sha256=release_sha256,
            plan_sha256=provenance.sha(repo / TAIL_PLAN),
        ),
    )


def load_astra(repo: Path, head: str, original_packets: list[str]) -> dict:
    """Bind the authorized evidence-only escalation and exact offline previews."""
    if b"**Status:** accepted" not in prior._committed(repo, head, ASTRA_ADR):
        raise ValueError("accepted fallback escalation required")
    plan = cp.strict_json(prior._committed(repo, head, ASTRA_PLAN))
    if (
        set(plan) != {"version", "failure", "prior_usage", "prior_cpu", "packets", "previews"}
        or plan["version"] != ASTRA_VERSION
        or plan["prior_usage"] != [24, 571503, 174822]
        or plan["prior_cpu"] != 1493
        or set(plan["failure"])
        != {str(TAIL_TERMINAL), str(TAIL_CUSTODY / "stop.json")}
        | {str(TAIL_CUSTODY / "terra-3" / name) for name in ROLE_FILES}
        or len(plan["packets"]) != len(original_packets)
        or plan["packets"][:3] != original_packets[:3]
        or any(a == b for a, b in zip(plan["packets"][3:], original_packets[3:], strict=True))
        or len(plan["previews"]) != len(original_packets) - 3
        or any(
            set(p) != {"packet_sha256", "receipt_sha256"}
            or not audit.HEX.fullmatch(p["receipt_sha256"])
            for p in plan["previews"]
        )
        or [p["packet_sha256"] for p in plan["previews"]] != plan["packets"][3:]
    ):
        raise ValueError("closed Astra fallback allocation or exact packet sequence differs")
    return plan


def verify_astra_source(repo: Path, plan: dict, original_packet: str) -> tuple[str, int]:
    """Exclude the complete failed Sol response without making its contents a new input."""
    digest, _ = verify_terminal(repo, tail=True)
    if digest != plan["failure"][str(TAIL_TERMINAL)]:
        raise ValueError("fallback terminal differs from the escalation source")
    terminal = cp.object_at(repo / TAIL_TERMINAL)["result"]
    if (
        terminal["status"] != "technical-stop"
        or terminal["contexts_spent"] != 24
        or terminal["reason"] != "unresolved Sol fallback evidence/semantic issue"
        or {p.name for p in (repo / TAIL_CUSTODY).glob("terra-*")}
        != {f"terra-{i}" for i in range(4)}
    ):
        raise ValueError("expected the original fourth-packet evidence stop")
    for name, pin in plan["failure"].items():
        path = repo / name
        if path.resolve() != path or not path.is_file() or provenance.sha(path) != pin:
            raise ValueError("spent Sol evidence changed")
    profile = repo / launch.TERRA_READERS_PROFILE_PATH
    scratch = Path(launch.load_profile(profile).scratch_root)
    result, _ = transport.replay_role(
        repo / TAIL_CUSTODY / "terra-3",
        context_for(scratch, "terra-3", tail=True),
        profile,
        role="terra",
        requested=launch.SOL_FALLBACK + (48000, 24000),
        packet_sha256=original_packet,
    )
    if (result["input_tokens"], result["output_tokens"]) != (23251, 7754):
        raise ValueError("spent Sol response debit differs")
    return audit.digest(result["context"]), transport.context_total(scratch / TAIL_CONTEXT_FOLDER)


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


def verify_tail_review(repo: Path, head: str, packet: str | None = None) -> None:
    """Bind the unchanged fourth packet and an independent exact tail verdict."""
    plan = load_tail(repo, head)
    preflight = cp.strict_json(prior._committed(repo, head, TAIL_PREFLIGHT))
    if (
        preflight["verified_prefix_items"] != 177
        or preflight["remaining_fallback"] != 287
        or preflight["prior_material_usage"] != plan["prior_usage"]
        or (packet is not None and preflight["next_packet_sha256"] != packet)
    ):
        raise ValueError("exact tail preflight required")
    verify_fresh_review(repo, head, TAIL_RELEASES, "tail-preuse")


def verify_astra_review(repo: Path, head: str) -> None:
    """Require the exact new review, including the identity change and sufficiency gate."""
    original, _ = prior.load_plan(repo, head)
    original_packets = prior.load_preflight(repo, head, original)["packet_sha256s"]
    plan = load_astra(repo, head, original_packets)
    profile_path = repo / launch.ASTRA_FALLBACK_PROFILE_PATH
    if profile_path.read_bytes() != prior._committed(repo, head, profile_path.relative_to(repo)):
        raise ValueError("Astra launch profile changed since review")
    profile = launch.load_profile(profile_path)
    for index, preview in enumerate(plan["previews"], start=3):
        session = Path(profile.scratch_root) / "audit-astra-work/preflight" / str(index)
        receipt = launch.verify(session, profile_path, preview["receipt_sha256"])
        if (
            receipt["packet_sha256"] != preview["packet_sha256"]
            or receipt["role"] != "terra"
            or (receipt["model"], receipt["effort"]) != launch.ASTRA_FALLBACK
        ):
            raise ValueError("reviewed Astra no-call preview differs")
    verify_fresh_review(repo, head, ASTRA_RELEASES, "astra-preuse")


def verify_fresh_review(
    repo: Path, head: str, releases: Path, kind: str, *, verdict: str = "PASS"
) -> None:
    """Bind the official pre-use verification to its exact head, context and verdict."""
    from evalaware.blackbox.context_review_v5 import require_verification

    start = cp.strict_json(prior._committed(repo, "HEAD", releases / "review-preuse.json"))
    profile_path = repo / prior.REVIEW_PROFILE
    profile = launch.load_profile(profile_path)
    folder = Path(profile.scratch_root) / "reviews" / kind
    accepted = cp.object_at(folder / "output/accepted-review.json")
    journal = (folder / "output/journal.jsonl").read_bytes()
    require_verification(journal)
    preview = launch.verify(folder / "session", profile_path, start["receipt_sha256"])
    if (
        start["kind"] != kind
        or start["head"] != head
        or accepted["answer"].get("verdict") != verdict
        or accepted["answer"].get("review_head") != head
        or accepted["input_sha256"] != preview["packet_sha256"]
        or accepted["input_sha256"] != start["packet_sha256"]
        or transport.raw_hash(journal) != accepted["journal_sha256"]
    ):
        raise ValueError("exact independent pre-use verdict required")


def record_terminal(
    repo: Path, release: Path, head: str, result: dict, *, tail: bool = False, astra: bool = False
) -> None:
    """Publish a release-bound outcome only after the worker stopped or sealed."""
    publish(
        repo / (ASTRA_TERMINAL if astra else TAIL_TERMINAL if tail else TERMINAL),
        dict(
            version=ASTRA_VERSION if astra else TAIL_VERSION if tail else VERSION,
            release_sha256=provenance.sha(release),
            review_head=head,
            result=result,
        ),
    )


def verify_terminal(repo: Path, *, tail: bool = False, astra: bool = False) -> tuple[str, bytes]:
    """Reject a premature outcome review or an outcome of a different release."""
    releases, marker, terminal_file, version, custody, verifier = (
        (
            ASTRA_RELEASES,
            ASTRA_SPENT,
            ASTRA_TERMINAL,
            ASTRA_VERSION,
            ASTRA_CUSTODY,
            verify_astra_review,
        )
        if astra
        else (
            TAIL_RELEASES,
            TAIL_SPENT,
            TAIL_TERMINAL,
            TAIL_VERSION,
            TAIL_CUSTODY,
            verify_tail_review,
        )
        if tail
        else (RELEASES, SPENT, TERMINAL, VERSION, CUSTODY, verify_review)
    )
    release_path = releases / "material.json"
    release_raw = prior._committed(repo, "HEAD", release_path)
    release = cp.strict_json(release_raw)
    expected = transport.raw_hash(release_raw)
    started = cp.object_at(repo / marker)
    terminal_path = repo / terminal_file
    terminal = cp.object_at(terminal_path)
    if (
        started["version"] != version
        or terminal["version"] != version
        or started["release_sha256"] != expected
        or terminal["release_sha256"] != expected
        or terminal["review_head"] != release["review_head"]
    ):
        raise ValueError("exact terminal outcome from this prefix release required")
    result = terminal["result"]
    evidence = {"sealed": "seal", "technical-stop": "stop"}.get(result["status"])
    if (
        evidence is None
        or provenance.sha(repo / custody / f"{evidence}.json") != result[f"{evidence}_sha256"]
    ):
        raise ValueError("closed prefix seal or stop evidence required")
    verifier(repo, release["review_head"])
    digest = provenance.sha(terminal_path)
    header = cp.json_bytes(dict(terminal_sha256=digest, **terminal))
    return digest, b"Exact EXP-047 terminal receipt being reviewed:\n" + header + b"\n"


def verify_result_packet(
    repo: Path, terminal_sha256: str, packet: bytes, *, tail: bool = False, astra: bool = False
) -> None:
    """Require both the result launch and actual model packet to name this verified terminal."""
    expected, header = verify_terminal(repo, tail=tail, astra=astra)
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
    astra = custody == repo / ASTRA_CUSTODY
    tail = astra or custody == repo / TAIL_CUSTODY
    releases, spent, version = (
        (ASTRA_RELEASES, ASTRA_SPENT, ASTRA_VERSION)
        if astra
        else (TAIL_RELEASES, TAIL_SPENT, TAIL_VERSION)
        if tail
        else (RELEASES, SPENT, VERSION)
    )
    (verify_astra_review if astra else verify_tail_review if tail else verify_review)(repo, head)
    verify_bank_digest(repo, head, bank_sha256)
    plan = load(repo, head)
    marker = cp.object_at(repo / spent)
    record = cp.object_at(custody / PLAN.name)
    if (
        set(record)
        != {"version", "release_sha256", "plan_sha256", "original_cpu", "original_usage"}
        or record["version"] != VERSION
        or marker["version"] != version
        or marker["release_sha256"] != record["release_sha256"]
        or record["release_sha256"] != provenance.sha(repo / releases / "material.json")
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
    excluded = [*prior_contexts, audit.digest(event["thread_id"])]
    if tail:
        carried = load_tail(repo, head)
        receipt = cp.object_at(custody / TAIL_PLAN.name)
        if receipt != dict(
            version=TAIL_VERSION,
            release_sha256=record["release_sha256"],
            plan_sha256=provenance.sha(repo / TAIL_PLAN),
        ) or any(
            proof_files.get(f"terra-2/{name}") != carried["files"][str(CUSTODY / "terra-2" / name)]
            for name in ROLE_FILES
        ):
            raise ValueError("sealed third checkpoint lacks upstream proof")
        quota = CUSTODY / "terra-3/journal.jsonl"
        quota_context = CUSTODY / "terra-3/context.json"
        cp.object_at(repo / quota_context, carried["files"][str(quota_context)])
        if provenance.sha(repo / quota) != carried["files"][str(quota)]:
            raise ValueError("sealed quota exclusion differs")
        refused = cp.strict_json((repo / quota).read_bytes().splitlines()[0])
        excluded.append(audit.digest(refused["thread_id"]))
    if astra:
        source, _ = prior.load_plan(repo, head)
        original_packets = prior.load_preflight(repo, head, source)["packet_sha256s"]
        upgraded = load_astra(repo, head, original_packets)
        if cp.object_at(custody / ASTRA_PLAN.name) != dict(
            version=ASTRA_VERSION,
            release_sha256=record["release_sha256"],
            plan_sha256=provenance.sha(repo / ASTRA_PLAN),
        ):
            raise ValueError("sealed fallback escalation lacks the exact reviewed plan")
        failed, _ = verify_astra_source(repo, upgraded, original_packets[3])
        excluded.append(failed)
    return excluded
