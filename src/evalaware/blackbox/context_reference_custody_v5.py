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
QUOTA_SUFFIX = "reference-custody-quota"
QUOTA_VERSION = "exp047-reference-custody-quota-v1"
QUOTA_ADR = "docs/decisions/ADR-0078-exp047-reference-custody-quota.md"
QUOTA_CUSTODY = original.CUSTODY.with_name(f"custody-v5-{QUOTA_SUFFIX}")
QUOTA_RELEASES = original.RELEASES.with_name(f"releases-v5-{QUOTA_SUFFIX}")
QUOTA_INTEGRATION = original.INTEGRATION.with_name(
    f"context-judgment-integration-v5-{QUOTA_SUFFIX}.yaml"
)
QUOTA_CONTEXT_FOLDER = f"material-{QUOTA_SUFFIX}"
QUOTA_REVIEW_KIND = "reference-custody-quota-preuse"
QUOTA_TERMINAL = original.TERMINAL.with_name(f"{QUOTA_SUFFIX}-terminal.json")
QUOTA_PLAN = QUOTA_RELEASES / PLAN.name
QUOTA_CPU_SECONDS = 895
QUOTA_PENDING = "custodian-5"
QUOTA_PREFIX_TAIL = ("custodian-3", "custodian-4")
QUOTA_PACKET_SHA256 = "b9e9d33c998dbabede1b0b13533f580492465102cae2081fdc8f1f418d2e665b"
TELEMETRY_RELEASES = QUOTA_RELEASES / "resource-telemetry-repair"
TELEMETRY_REVIEW = "reference-resource-telemetry-preuse"
TELEMETRY_ADR = "docs/decisions/ADR-0079-exp047-resource-telemetry.md"
TELEMETRY_PRIOR_SECONDS = 1016
MEMORY_TELEMETRY_PRIOR_SECONDS = 1051
MEMORY_TELEMETRY_STOP = "c8ff10fef8e7d95783a916f52b5211989da88651185ee444a7778b52bd46fc6b"
TELEMETRY_RESOURCE_NAME = f"resources-{QUOTA_SUFFIX}"
UNTIMED_SMOKE_RELEASES = QUOTA_RELEASES / "smoke-time-override"
UNTIMED_SMOKE_REVIEW = "reference-smoke-time-preuse"
UNTIMED_SMOKE_ADR = "docs/decisions/ADR-0080-exp047-untimed-smoke.md"
TIMED_SMOKE = Path(f"artifacts/EXP-047/measured-v5-{QUOTA_SUFFIX}/smoke-timed-v1")
TIMED_SMOKE_STOP = "2adc5c9b4643a0dc32a6932be1667ce2ac8c4bf9ed425a0ca177acfba378b168"
ACCEPTED_RESOURCE = "9e807a6691d6c8dae29d9260d0efa8916aab8e2e98ea54bb4cdd0ef1abacefa5"
PROCESS_TELEMETRY_HEAD = "b36eec3fd3b2f83fa63c2d4e0ed8d4f5cb945da9"
TELEMETRY_STOPS = (
    "9a0be32d6154b08febd939725b299e396df6e1b45bcaf3f47f4594f0360f75f6",
    "e6ece22906233f6eefb843be343ecf710adbe30b265fd67ca72b90cba6a2dc74",
)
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


def identity(repo: Path, *, astra: bool = False, quota: bool = False) -> dict:
    """Bind the original closed attempt and ordered reusable material prefix."""
    terminal, _ = original.verify_terminal(repo)
    adjudicated, _ = accepted_adjudication(repo)
    custody = repo / original.CUSTODY
    stopped = custody / "custodian-2"
    calls = []
    slots = [*PREFIX, *QUOTA_PREFIX_TAIL] if quota else PREFIX
    for name in slots:
        source = receipt_source(repo, name, quota=quota)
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
    if astra or quota:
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
    if quota:
        stopped, _ = verify_terminal(repo, astra=True)
        failed = repo / ASTRA_CUSTODY / QUOTA_PENDING
        raw = (failed / "journal.jsonl").read_bytes()
        events = [cp.strict_json(line) for line in raw.splitlines()]
        pointer = cp.object_at(failed / "context.json")
        profile_path = repo / launch.REFERENCE_PROFILE_PATH
        session, assigned, _ = assignment(
            repo, QUOTA_PENDING, profile_path, launch.load_profile(profile_path), astra=True
        )
        receipt = launch.verify(session, assigned, pointer["receipt_sha256"])
        if (
            cp.object_at(repo / ASTRA_TERMINAL)["result"]
            != dict(
                status="technical-stop",
                reason="role transport failed; attempt spent",
                contexts_spent=33,
                stop_sha256="a715e21ad7e9882ac6934045a19e6a076ce79791aa7a490a2ec04442e2dbc605",
            )
            or transport.raw_hash(raw)
            != "39d43e1e4966be5ffc5d4e6e8a707ecc53cc1c501814b4fffaf81667a9a36bb0"
            or [e["type"] for e in events][-2:] != ["error", "turn.failed"]
            or "usage limit" not in events[-2]["message"].lower()
            or (failed / "process.json").exists()
            or (failed / "response.bin").exists()
            or receipt["packet_sha256"] != QUOTA_PACKET_SHA256
        ):
            raise ValueError("exact sixth-packet subscription refusal required")
        value.update(
            version=QUOTA_VERSION,
            prior_quota_terminal_sha256=stopped,
            quota_journal_sha256=transport.raw_hash(raw),
            quota_packet_sha256=QUOTA_PACKET_SHA256,
            original_and_adjudication_cpu_seconds=QUOTA_CPU_SECONDS,
        )
    return value


def receipt_source(repo: Path, slot: str, *, quota: bool = False) -> Path:
    """Return the one immutable source assigned to a preserved slot."""
    if slot == adjudication.REFERENCE_SLOT:
        return repo / adjudication.REFERENCE_STORE
    if quota and slot in QUOTA_PREFIX_TAIL:
        return repo / ASTRA_CUSTODY / slot
    return repo / original.CUSTODY / slot


def verify(repo: Path, head: str, *, astra: bool = False, quota: bool = False) -> dict:
    """Require committed owner scope and an exact independent pre-use PASS."""
    adr = QUOTA_ADR if quota else ASTRA_ADR if astra else ADR
    if b"**Status:** accepted" not in evidence._committed(repo, head, adr):
        raise ValueError("committed reference custody continuation required")
    reviews.verify_fresh_review(
        repo,
        head,
        QUOTA_RELEASES if quota else ASTRA_RELEASES if astra else RELEASES,
        QUOTA_REVIEW_KIND if quota else ASTRA_REVIEW_KIND if astra else REVIEW_KIND,
    )
    path = QUOTA_PLAN if quota else ASTRA_PLAN if astra else PLAN
    plan = cp.strict_json(evidence._committed(repo, head, path))
    if plan != identity(repo, astra=astra, quota=quota):
        raise ValueError("reference custody continuation checkpoint differs")
    return plan


def stage(repo: Path, target: Path, plan: dict) -> None:
    """Materialize the reviewed prefix, with physical bank and journal copies."""
    before = repo / original.CUSTODY
    quota = plan["version"] == QUOTA_VERSION
    assembly = cp.object_at(before / "checkpoint-assembly.json")
    for name in (*cp.ASSEMBLY_FILES, "checkpoint-assembly.json", "fallback.json"):
        out = target / name
        if out.resolve() != out or out.is_symlink():
            raise ValueError("staged custody file aliases original evidence")
        if quota and name == "final.jsonl":
            if out.exists():
                raise ValueError("quota continuation cannot shadow the original bank")
            continue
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
        out, source = target / slot, receipt_source(repo, slot, quota=quota)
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
    repo: Path,
    slot: str,
    profile_path: Path,
    profile: launch.Profile,
    *,
    astra: bool = False,
    quota: bool = False,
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
    if astra or quota:
        folder = (
            QUOTA_CONTEXT_FOLDER
            if quota and slot not in QUOTA_PREFIX_TAIL
            else ASTRA_CONTEXT_FOLDER
        )
        return (
            Path(profile.scratch_root) / folder / "contexts" / slot,
            repo / launch.ASTRA_CUSTODIAN_PROFILE_PATH,
            launch.ASTRA_FALLBACK,
        )
    return Path(profile.scratch_root) / CONTEXT_FOLDER / "contexts" / slot, assigned, model


def verify_sealed(repo: Path, custody: Path, proof: dict, bindings: dict) -> None:
    """Verify accepted history and exact replacement journal in measured custody."""
    quota = custody == repo / QUOTA_CUSTODY
    astra = custody == repo / ASTRA_CUSTODY or quota
    path = QUOTA_PLAN if quota else ASTRA_PLAN if astra else PLAN
    plan = cp.strict_json(evidence._committed(repo, "HEAD", path))
    if (
        cp.object_at(custody / RECORD) != plan
        or sha(repo / original.TERMINAL) != plan["terminal_sha256"]
        or sha(repo / adjudication.REFERENCE_STORE / "outcome.json") != plan["adjudication_sha256"]
        or (astra and sha(repo / TERMINAL) != plan["prior_continuation_sha256"])
        or (quota and sha(repo / ASTRA_TERMINAL) != plan["prior_quota_terminal_sha256"])
        or proof["files"].get("checkpoint-assembly.json") != plan["assembly_sha256"]
        or proof["files"].get("fallback.json") != plan["fallback_sha256"]
        or bindings["bank"] != plan["bank_sha256"]
        or proof["journals"]["custodian"][ADJUDICATED] != plan["prefix"][len(PREFIX) - 1][2]
        or any(
            proof["files"].get(f"{name}/journal.jsonl") != journal
            or proof["files"].get(f"{name}/context.json") != context
            for name, context, journal in plan["prefix"]
        )
    ):
        raise ValueError("sealed reference custody lacks the exact accepted prefix")


def record_terminal(
    repo: Path,
    release_path: Path,
    head: str,
    result: dict,
    *,
    astra: bool = False,
    quota: bool = False,
) -> None:
    """Preserve standalone terminal proof alongside the sealed inventory."""
    publish(
        repo / (QUOTA_TERMINAL if quota else ASTRA_TERMINAL if astra else TERMINAL),
        dict(
            version=QUOTA_VERSION if quota else ASTRA_VERSION if astra else VERSION,
            review_head=head,
            release_sha256=sha(release_path),
            result=result,
        ),
    )


def verify_terminal(repo: Path, *, astra: bool = False, quota: bool = False) -> tuple[str, bytes]:
    """Bind final review to the continued material's exact seal or stop."""
    releases = QUOTA_RELEASES if quota else ASTRA_RELEASES if astra else RELEASES
    raw = evidence._committed(repo, "HEAD", releases / "material.json")
    release = cp.strict_json(raw)
    target = repo / (QUOTA_TERMINAL if quota else ASTRA_TERMINAL if astra else TERMINAL)
    custody = repo / (QUOTA_CUSTODY if quota else ASTRA_CUSTODY if astra else CUSTODY)
    terminal = cp.object_at(target)
    result = terminal["result"]
    kind = {"sealed": "seal", "technical-stop": "stop"}.get(result["status"])
    if (
        kind is None
        or terminal["version"] != (QUOTA_VERSION if quota else ASTRA_VERSION if astra else VERSION)
        or terminal["review_head"] != release["review_head"]
        or terminal["release_sha256"] != transport.raw_hash(raw)
        or sha(custody / f"{kind}.json") != result[f"{kind}_sha256"]
    ):
        raise ValueError("exact continued material terminal required")
    verify(repo, release["review_head"], astra=astra, quota=quota)
    pin = sha(target)
    return pin, b"Exact EXP-047 continued custody terminal:\n" + cp.json_bytes(
        dict(terminal_sha256=pin, **terminal)
    ) + b"\n"


def telemetry_identity(repo: Path) -> dict:
    """Bind the resource-only repair to the unchanged seal and both stopped attempts."""
    profile = launch.load_profile(repo / launch.REFERENCE_PROFILE_PATH)
    resource = Path(profile.scratch_root) / TELEMETRY_RESOURCE_NAME
    for i, expected in enumerate(TELEMETRY_STOPS, start=1):
        archive = resource.with_name(f"{resource.name}-telemetry-stop-v{i}")
        if sha(archive / "stop.json") != expected or (archive / "accepted.json").exists():
            raise ValueError("both failed resource receipts are required")
    seal_pointer = transport.raw_hash(
        evidence._committed(repo, "HEAD", QUOTA_RELEASES / "seal.json")
    )
    if seal_pointer != "9d90dff714dba92d91a77bddc565e0415d708c5d1ec97325e25ee803e90d40fe":
        raise ValueError("resource telemetry repair requires the original seal pointer")
    return dict(
        version="exp047-resource-telemetry-repair-v1",
        seal_pointer_sha256=seal_pointer,
        material_terminal_sha256=sha(repo / QUOTA_TERMINAL),
        stop_sha256=list(TELEMETRY_STOPS),
        charged_prior_seconds=TELEMETRY_PRIOR_SECONDS,
    )


def telemetry_evidence(repo: Path) -> tuple[str, bytes]:
    """Return the safe fixed stop and seal bindings for independent review."""
    payload = cp.json_bytes(telemetry_identity(repo))
    return transport.raw_hash(
        payload
    ), b"Exact EXP-047 resource repair evidence:\n" + payload + b"\n"


def process_memory_evidence(repo: Path) -> tuple[str, bytes]:
    """Bind the observed process-counter stop alongside both prior telemetry stops."""
    identity = telemetry_identity(repo)
    profile = launch.load_profile(repo / launch.REFERENCE_PROFILE_PATH)
    archive = Path(profile.scratch_root) / f"{TELEMETRY_RESOURCE_NAME}-telemetry-stop-v3"
    if sha(archive / "stop.json") != MEMORY_TELEMETRY_STOP or (archive / "accepted.json").exists():
        raise ValueError("the exact process memory telemetry stop is required")
    identity["stop_sha256"].append(MEMORY_TELEMETRY_STOP)
    identity["charged_prior_seconds"] = MEMORY_TELEMETRY_PRIOR_SECONDS
    payload = cp.json_bytes(identity)
    return transport.raw_hash(
        payload
    ), b"Exact EXP-047 process telemetry repair:\n" + payload + b"\n"


def reviewed_telemetry_repair(repo: Path, *, implementation: str = "HEAD") -> tuple[str, int]:
    """Admit only the exact resource repair, preserving the original seal review."""
    from evalaware.blackbox import context_review_v5 as review
    from evalaware.blackbox.context_judgment_ai_audit_v5 import digest

    pin = cp.strict_json(
        evidence._committed(repo, "HEAD", TELEMETRY_RELEASES / "review-preuse.json")
    )
    reviews.verify_fresh_review(repo, pin["head"], TELEMETRY_RELEASES, TELEMETRY_REVIEW)
    fix = cp.strict_json(
        evidence._committed(repo, "HEAD", TELEMETRY_RELEASES / "review-process-memory.json")
    )
    profile_path = repo / evidence.REVIEW_PROFILE
    profile = launch.load_profile(profile_path)
    initial = Path(pin["session"]).parent
    prior = cp.object_at(initial / "output/accepted-review.json")
    previous = initial.with_name(f"{TELEMETRY_REVIEW}-confirmation")
    followup = initial.with_name(f"{TELEMETRY_REVIEW}-process-memory")
    head = fix["head"]
    raw = (followup / "output/journal.jsonl").read_bytes()
    command = review.scoped_command(repo, head, profile, TELEMETRY_REVIEW)
    confirmed = transport.reviewer_journal(
        raw, input_cap=None, output_cap=None, allowed_commands=[command]
    )
    review.require_verification(raw)
    answer = cp.strict_json(confirmed["response"].encode())
    if (
        b"**Status:** accepted" not in evidence._committed(repo, head, TELEMETRY_ADR)
        or review._git(
            repo,
            "diff",
            head,
            implementation,
            "--",
            "src",
            "scripts",
            "tests",
            "configs",
            "pyproject.toml",
            "uv.lock",
        )
        or pin["terminal_sha256"] != telemetry_evidence(repo)[0]
        or fix
        != dict(
            head=head,
            kind=followup.name,
            context_sha256=digest(prior["context"]),
            initial_journal_sha256=sha(initial / "output/journal.jsonl"),
            previous_confirmation_journal_sha256=sha(previous / "output/journal.jsonl"),
            resource_evidence_sha256=process_memory_evidence(repo)[0],
            packet_sha256=sha(followup / "packet.txt"),
            preview_sha256=sha(followup / "preview.json"),
            prior_rollout_sha256=sha(followup / "prior-rollout.jsonl"),
            exec_sha256=sha(followup / "exec.json"),
            profile_sha256=sha(profile_path),
        )
        or confirmed["context"] != prior["context"]
        or answer.get("verdict") != "PASS"
        or answer.get("review_head") != head
    ):
        raise ValueError("exact reviewed resource telemetry implementation required")
    return head, MEMORY_TELEMETRY_PRIOR_SECONDS


def smoke_time_evidence(repo: Path) -> tuple[str, bytes]:
    """Bind the exact stopped shape-only attempt and accepted resource inputs."""
    timed = repo / TIMED_SMOKE
    resource = Path(launch.load_profile(repo / launch.REFERENCE_PROFILE_PATH).scratch_root)
    resource /= TELEMETRY_RESOURCE_NAME
    if (
        sha(timed / "stop.json") != TIMED_SMOKE_STOP
        or (timed / "accepted.json").exists()
        or sha(resource / "accepted.json") != ACCEPTED_RESOURCE
    ):
        raise ValueError("exact stopped smoke and accepted dry evidence required")
    release = evidence._committed(repo, "HEAD", QUOTA_RELEASES / "smoke.json")
    payload = cp.json_bytes(
        dict(
            timed_smoke_stop_sha256=TIMED_SMOKE_STOP,
            timed_smoke_attempt_sha256=sha(timed / "attempt.json"),
            smoke_release_sha256=transport.raw_hash(release),
            resource_sha256=ACCEPTED_RESOURCE,
            seal_pointer_sha256=telemetry_identity(repo)["seal_pointer_sha256"],
        )
    )
    return transport.raw_hash(
        payload
    ), b"Exact EXP-047 smoke override evidence:\n" + payload + b"\n"


def reviewed_untimed_smoke(repo: Path) -> str:
    """Require the exact owner-authorized smoke override after the original resource PASS."""
    from evalaware.blackbox import context_review_v5 as review
    from evalaware.blackbox.context_judgment_ai_audit_v5 import digest

    pin = cp.strict_json(
        evidence._committed(repo, "HEAD", UNTIMED_SMOKE_RELEASES / "review-preuse.json")
    )
    reviews.verify_fresh_review(
        repo,
        pin["head"],
        UNTIMED_SMOKE_RELEASES,
        UNTIMED_SMOKE_REVIEW,
        verdict="FIX-BEFORE-USE",
    )
    prior, _ = reviewed_telemetry_repair(repo, implementation=PROCESS_TELEMETRY_HEAD)
    fix_raw = evidence._committed(repo, "HEAD", UNTIMED_SMOKE_RELEASES / "review-ordered.json")
    fix = cp.strict_json(fix_raw)
    approval = cp.strict_json(
        evidence._committed(repo, "HEAD", UNTIMED_SMOKE_RELEASES / "review-approval.json")
    )
    head = fix["head"]
    profile_path = repo / evidence.REVIEW_PROFILE
    profile = launch.load_profile(profile_path)
    initial = Path(pin["session"]).parent
    original = cp.object_at(initial / "output/accepted-review.json")
    followup = initial.with_name(f"{UNTIMED_SMOKE_REVIEW}-ordered")
    raw = (followup / "output/journal.jsonl").read_bytes()
    completed = (followup / "output/rollout.jsonl").read_bytes()
    packet = (followup / "packet.txt").read_bytes()
    prior_rollout = (followup / "prior-rollout.jsonl").read_bytes()
    command = review.scoped_command(repo, head, profile, UNTIMED_SMOKE_REVIEW)
    confirmed = transport.reviewer_journal(
        raw, input_cap=None, output_cap=None, allowed_commands=[command]
    )
    review.require_verification(raw)
    answer = cp.strict_json(confirmed["response"].encode())
    transport.verify_review_continuation(
        prior_rollout,
        completed,
        packet,
        confirmed["response"],
    )
    if (
        prior != PROCESS_TELEMETRY_HEAD
        or b"**Status:** accepted" not in evidence._committed(repo, head, UNTIMED_SMOKE_ADR)
        or review._git(
            repo,
            "diff",
            head,
            "HEAD",
            "--",
            "src",
            "scripts",
            "tests",
            "configs",
            "pyproject.toml",
            "uv.lock",
        )
        or pin["terminal_sha256"] != smoke_time_evidence(repo)[0]
        or approval
        != dict(
            launch_sha256=transport.raw_hash(fix_raw),
            journal_sha256=transport.raw_hash(raw),
            rollout_sha256=transport.raw_hash(completed),
        )
        or fix
        != dict(
            head=head,
            kind=followup.name,
            context_sha256=digest(original["context"]),
            initial_journal_sha256=sha(initial / "output/journal.jsonl"),
            packet_sha256=transport.raw_hash(packet),
            preview_sha256=sha(followup / "preview.json"),
            prior_rollout_sha256=transport.raw_hash(prior_rollout),
            exec_sha256=sha(followup / "exec.json"),
            profile_sha256=sha(profile_path),
        )
        or confirmed["context"] != original["context"]
        or answer.get("verdict") != "PASS"
        or answer.get("review_head") != head
    ):
        raise ValueError("exact reviewed smoke time override required")
    review._git(repo, "merge-base", "--is-ancestor", prior, head)
    review._git(repo, "merge-base", "--is-ancestor", pin["head"], head)
    return head
