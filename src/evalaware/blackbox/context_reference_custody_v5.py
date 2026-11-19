"""Continue EXP-047 custody from the exact adjudicated third packet."""

from pathlib import Path
from shutil import copy2, copytree

from evalaware.blackbox import context_audit_continuation_v5 as evidence
from evalaware.blackbox import context_audit_prefix_v5 as reviews
from evalaware.blackbox import context_custody_replay_v5 as adjudication
from evalaware.blackbox import context_grammar_material as original
from evalaware.blackbox import context_material_checkpoints as cp
from evalaware.blackbox import context_transport_v5 as transport
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_caller import publish
from evalaware.blackbox.context_procedural_v5 import sha

SUFFIX = "reference-custody-continuation"
VERSION = "exp047-reference-custody-continuation-v1"
ADR = "docs/decisions/ADR-0076-exp047-reference-custody-continuation.md"
CUSTODY = original.CUSTODY.with_name(f"custody-v5-{SUFFIX}")
RELEASES = original.RELEASES.with_name(f"releases-v5-{SUFFIX}")
INTEGRATION = original.INTEGRATION.with_name(f"context-judgment-integration-v5-{SUFFIX}.yaml")
CONTEXT_FOLDER = f"material-{SUFFIX}"
REVIEW_KIND = "reference-custody-continuation-preuse"
TERMINAL = original.TERMINAL.with_name(f"{SUFFIX}-terminal.json")
PLAN = RELEASES / "custody-checkpoint.json"
ASTRA_SUFFIX = "reference-custody-astra"
ASTRA_VERSION = "exp047-reference-custody-astra-v1"
ASTRA_ADR = "docs/decisions/ADR-0077-exp047-reference-custody-astra.md"
ASTRA_CUSTODY = original.CUSTODY.with_name(f"custody-v5-{ASTRA_SUFFIX}")
ASTRA_RELEASES = original.RELEASES.with_name(f"releases-v5-{ASTRA_SUFFIX}")
ASTRA_INTEGRATION = original.INTEGRATION.with_name(
    f"context-judgment-integration-v5-{ASTRA_SUFFIX}.yaml"
)
ASTRA_CONTEXT_FOLDER = f"material-{ASTRA_SUFFIX}"
ASTRA_REVIEW_KIND = "reference-custody-astra-preuse"
ASTRA_TERMINAL = original.TERMINAL.with_name(f"{ASTRA_SUFFIX}-terminal.json")
ASTRA_PLAN = ASTRA_RELEASES / PLAN.name
ASTRA_CPU_SECONDS = 865
RECORD = "reference-custody-continuation.json"
ADJUDICATED = 2
RESERVED_CPU_SECONDS = 847
FIRST_PENDING_PACKET_SHA256 = "7ab9dd28cb3b8d4f76043099b1c3f4ed718c384247284d7e72512d0846304159"
PREFIX = [
    *(f"reader{track}-{i}" for track in range(2) for i in range(8)),
    *(f"terra-{i}" for i in range(6)),
    "custodian-0",
    "custodian-1",
    "custodian-2",
]


def accepted_adjudication(repo: Path) -> tuple[str, bytes]:
    """Verify the exact passed Astra adjudication without exporting a material response."""
    packet, ids, identity = adjudication._reference_sources(repo)
    releases = adjudication.REFERENCE_RELEASES
    raw = evidence._committed(repo, "HEAD", releases / "custody-replay.json")
    plan = cp.strict_json(raw)
    store = repo / adjudication.REFERENCE_STORE
    outcome = cp.object_at(store / "outcome.json")
    reviews.verify_fresh_review(
        repo, outcome["review_head"], releases, adjudication.REFERENCE_REVIEW
    )
    if (
        outcome["status"] != "packet-pass"
        or outcome["plan_sha256"] != transport.raw_hash(raw)
        or any(plan[k] != v for k, v in identity.items())
    ):
        raise ValueError("exact accepted third custody packet required")
    session = Path(plan["session"])
    profile_path = repo / launch.ASTRA_CUSTODIAN_PROFILE_PATH
    receipt = launch.verify(session, profile_path, plan["receipt_sha256"])
    result, raw_answer = transport.replay_role(
        store,
        session,
        profile_path,
        role="custodian",
        requested=(*launch.ASTRA_FALLBACK, receipt["input_cap"], receipt["output_cap"]),
        packet_sha256=transport.raw_hash(packet),
        enforce_token_caps=False,
    )
    answer = cp.strict_json(raw_answer)
    counts = adjudication.result_rows(answer, ids)
    union = set(cp.object_at(repo / original.CUSTODY / "fallback.json")["items"])
    counts["late_concerns"] = sum(
        int(row["id"].split("/")[0]) not in union and (not row["adequate"] or bool(row["issues"]))
        for row in answer["items"]
    )
    if (
        counts != outcome["counts"]
        or any(counts[k] for k in ("semantic_problems", "final_unresolved", "late_concerns"))
        or any(
            result[k] != outcome[k]
            for k in ("journal_sha256", "output_sha256", "input_tokens", "output_tokens")
        )
    ):
        raise ValueError("adjudication evidence differs from the accepted packet")
    actual = sha(store / "outcome.json")
    return actual, b"Exact third-packet adjudication:\n" + cp.json_bytes(
        dict(adjudication_sha256=actual, **outcome)
    ) + b"\n"


def identity(repo: Path, *, astra: bool = False) -> dict:
    """Bind the original closed attempt and ordered reusable material prefix."""
    terminal, _ = original.verify_terminal(repo)
    adjudicated, _ = accepted_adjudication(repo)
    custody = repo / original.CUSTODY
    stopped = custody / "custodian-2"
    calls = []
    for name in PREFIX:
        source = receipt_source(repo, name)
        calls.append([name, sha(source / "context.json"), sha(source / "journal.jsonl")])
    value = dict(
        version=VERSION,
        terminal_sha256=terminal,
        adjudication_sha256=adjudicated,
        assembly_sha256=sha(custody / "checkpoint-assembly.json"),
        bank_sha256=cp.object_at(custody / "checkpoint-assembly.json")["files"]["final.jsonl"],
        fallback_sha256=sha(custody / "fallback.json"),
        failed_journal_sha256=sha(stopped / "journal.jsonl"),
        source_intent_sha256=sha(custody / "intent.json"),
        original_and_adjudication_cpu_seconds=RESERVED_CPU_SECONDS,
        first_pending_packet_sha256=FIRST_PENDING_PACKET_SHA256,
        prefix=calls,
    )
    if astra:
        parent_terminal, _ = verify_terminal(repo)
        latest = cp.object_at(repo / TERMINAL)["result"]
        rejected = repo / CUSTODY / "custodian-3" / "journal.jsonl"
        if (
            latest
            != dict(
                status="technical-stop",
                reason="unresolved final wording/semantic problem",
                contexts_spent=30,
                stop_sha256="60066173e2c68f8603a7a72acc97cf39eb59585e6d49a2a712f61b02c26ee0fe",
            )
            or sha(rejected) != "63c0c68743bccc1734840263c48e3aa64af4d47aa5dac95bbe94ce4aad40defa"
        ):
            raise ValueError("exact Sol semantic stop on the fourth packet required")
        value.update(
            version=ASTRA_VERSION,
            prior_continuation_sha256=parent_terminal,
            latest_failed_journal_sha256=sha(rejected),
            original_and_adjudication_cpu_seconds=ASTRA_CPU_SECONDS,
        )
    return value


def receipt_source(repo: Path, slot: str) -> Path:
    """Return the one immutable source assigned to a preserved slot."""
    if slot == adjudication.REFERENCE_SLOT:
        return repo / adjudication.REFERENCE_STORE
    return repo / original.CUSTODY / slot


def verify(repo: Path, head: str, *, astra: bool = False) -> dict:
    """Require committed owner scope and an exact independent pre-use PASS."""
    if b"**Status:** accepted" not in evidence._committed(repo, head, ASTRA_ADR if astra else ADR):
        raise ValueError("committed reference custody continuation required")
    reviews.verify_fresh_review(
        repo,
        head,
        ASTRA_RELEASES if astra else RELEASES,
        ASTRA_REVIEW_KIND if astra else REVIEW_KIND,
    )
    plan = cp.strict_json(evidence._committed(repo, head, ASTRA_PLAN if astra else PLAN))
    if plan != identity(repo, astra=astra):
        raise ValueError("reference custody continuation checkpoint differs")
    return plan


def stage(repo: Path, target: Path, plan: dict) -> None:
    """Materialize the reviewed prefix, with physical bank and journal copies."""
    before = repo / original.CUSTODY
    assembly = cp.object_at(before / "checkpoint-assembly.json")
    for name in (*cp.ASSEMBLY_FILES, "checkpoint-assembly.json", "fallback.json"):
        out = target / name
        if out.resolve() != out or out.is_symlink():
            raise ValueError("staged custody file aliases original evidence")
        if not out.exists():
            copy2(before / name, out)
        elif out.samefile(before / name):
            raise ValueError("staged custody file aliases original evidence")
        expected = (
            assembly["files"].get(name)
            or plan["assembly_sha256" if name == "checkpoint-assembly.json" else "fallback_sha256"]
        )
        if sha(out) != expected:
            raise ValueError("staged reference custody evidence differs")
    for slot, context_pin, journal_pin in plan["prefix"]:
        out, source = target / slot, receipt_source(repo, slot)
        if not out.exists():
            copytree(source, out)
        if (
            out.resolve() != out
            or out.samefile(source)
            or sha(out / "context.json") != context_pin
            or sha(out / "journal.jsonl") != journal_pin
        ):
            raise ValueError("staged reference custody journal differs")
    cp.preserve(target / RECORD, plan)


def assignment(
    repo: Path, slot: str, profile_path: Path, profile: launch.Profile, *, astra: bool = False
) -> tuple[Path, Path, tuple[str, str]]:
    """Resolve exact historical, adjudicated or newly assigned client context."""
    if slot == adjudication.REFERENCE_SLOT:
        profile_path = repo / launch.ASTRA_CUSTODIAN_PROFILE_PATH
        plan = cp.object_at(repo / adjudication.REFERENCE_RELEASES / "custody-replay.json")
        return Path(plan["session"]), profile_path, launch.ASTRA_FALLBACK
    session, assigned, model = original.context_assignment(
        repo / original.CUSTODY, slot, profile_path, profile
    )
    if slot in PREFIX or slot.startswith("author-"):
        return session, assigned, model
    if astra:
        return (
            Path(profile.scratch_root) / ASTRA_CONTEXT_FOLDER / "contexts" / slot,
            repo / launch.ASTRA_CUSTODIAN_PROFILE_PATH,
            launch.ASTRA_FALLBACK,
        )
    return Path(profile.scratch_root) / CONTEXT_FOLDER / "contexts" / slot, assigned, model


def verify_sealed(repo: Path, custody: Path, proof: dict, bindings: dict) -> None:
    """Verify accepted history and exact replacement journal in measured custody."""
    astra = custody == repo / ASTRA_CUSTODY
    plan = cp.strict_json(evidence._committed(repo, "HEAD", ASTRA_PLAN if astra else PLAN))
    if (
        cp.object_at(custody / RECORD) != plan
        or sha(repo / original.TERMINAL) != plan["terminal_sha256"]
        or sha(repo / adjudication.REFERENCE_STORE / "outcome.json") != plan["adjudication_sha256"]
        or (astra and sha(repo / TERMINAL) != plan["prior_continuation_sha256"])
        or proof["files"].get("checkpoint-assembly.json") != plan["assembly_sha256"]
        or proof["files"].get("fallback.json") != plan["fallback_sha256"]
        or bindings["bank"] != plan["bank_sha256"]
        or proof["journals"]["custodian"][ADJUDICATED] != plan["prefix"][-1][2]
        or any(
            proof["files"].get(f"{name}/journal.jsonl") != journal
            or proof["files"].get(f"{name}/context.json") != context
            for name, context, journal in plan["prefix"]
        )
    ):
        raise ValueError("sealed reference custody lacks the exact accepted prefix")


def record_terminal(
    repo: Path, release_path: Path, head: str, result: dict, *, astra: bool = False
) -> None:
    """Preserve standalone terminal proof alongside the sealed inventory."""
    publish(
        repo / (ASTRA_TERMINAL if astra else TERMINAL),
        dict(
            version=ASTRA_VERSION if astra else VERSION,
            review_head=head,
            release_sha256=sha(release_path),
            result=result,
        ),
    )


def verify_terminal(repo: Path, *, astra: bool = False) -> tuple[str, bytes]:
    """Bind final review to the continued material's exact seal or stop."""
    raw = evidence._committed(
        repo, "HEAD", (ASTRA_RELEASES if astra else RELEASES) / "material.json"
    )
    release = cp.strict_json(raw)
    target = repo / (ASTRA_TERMINAL if astra else TERMINAL)
    custody = repo / (ASTRA_CUSTODY if astra else CUSTODY)
    terminal = cp.object_at(target)
    result = terminal["result"]
    kind = {"sealed": "seal", "technical-stop": "stop"}.get(result["status"])
    if (
        kind is None
        or terminal["version"] != (ASTRA_VERSION if astra else VERSION)
        or terminal["review_head"] != release["review_head"]
        or terminal["release_sha256"] != transport.raw_hash(raw)
        or sha(custody / f"{kind}.json") != result[f"{kind}_sha256"]
    ):
        raise ValueError("exact continued material terminal required")
    verify(repo, release["review_head"], astra=astra)
    pin = sha(target)
    return pin, b"Exact EXP-047 continued custody terminal:\n" + cp.json_bytes(
        dict(terminal_sha256=pin, **terminal)
    ) + b"\n"
