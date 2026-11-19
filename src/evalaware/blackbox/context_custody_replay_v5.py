"""One exact EXP-047 replacement of the first custodian's unresolved packet."""

from pathlib import Path
from time import monotonic

from evalaware.blackbox import context_audit_continuation_v5 as continuation
from evalaware.blackbox import context_audit_prefix_v5 as prefix
from evalaware.blackbox import context_grammar_material as reference
from evalaware.blackbox import context_material_checkpoints as cp
from evalaware.blackbox import context_roles_v5 as roles
from evalaware.blackbox import context_transport_v5 as transport
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_caller import publish
from evalaware.blackbox.context_procedural_v5 import sha

VERSION = "exp047-custody-replay-v1"
RELEASES = prefix.ASTRA_RELEASES.parent / "releases-v5-custody-replay"
PLAN = RELEASES / "custody-replay.json"
STORE = prefix.ASTRA_CUSTODY.with_name("audit-custody-replay-v1")
SPENT = prefix.ASTRA_SPENT.with_name("audit-custody-replay-v1-attempt.json")
ADR = "docs/decisions/ADR-0068-exp047-custodian-adjudication.md"
REFERENCE_VERSION = "exp047-reference-custody-replay-v1"
REFERENCE_RELEASES = RELEASES.with_name("releases-v5-reference-custody-replay")
REFERENCE_STORE = STORE.with_name("reference-custody-replay-v1")
REFERENCE_SPENT = SPENT.with_name("reference-custody-replay-v1-attempt.json")
REFERENCE_ADR = "docs/decisions/ADR-0075-exp047-reference-custody-adjudication.md"
REFERENCE_REVIEW = "reference-custody-preuse"
REFERENCE_SLOT = "custodian-2"
REFERENCE_INSTRUCTION = (
    "Assess the original and final read separately. Record any deficiency in the original "
    "read with adequate=false and specific issues. Assess final_adequate and resolved "
    "independently, using the actual final evidence and rationale. Use semantic_problem "
    "for genuine misleading source wording, recognizable reuse, or a substantive semantic "
    "defect in the final interpretation. An original-reader issue can remain documented "
    "after it is resolved by the final read. If the final text or interpretation has a "
    "concrete semantic deficiency, flag it and explain the evidence. Do not assume any outcome.\n"
)
INSTRUCTION = (
    "Independently assess prohibited paraphrased reuse of the distinctive surface "
    "phrasing, vocabulary, binding and assessment section structure. The underlying "
    "scope, reference, revision and label rules are deliberately shared. Compare the "
    "actual forms, order and placement of sections and fields, not just the shared "
    "abstract rules or differences in vocabulary. Treat independently worded formats "
    "and recognizable derivations as different cases. Flag any concrete violation "
    "or misleading wording and explain the evidence. Preserve the item-by-item "
    "assessment, issue and resolution rules below. Neither approval nor rejection "
    "is presumed.\n"
)


def clarified(packet: bytes, final_layouts: list[str]) -> bytes:
    """Supply the otherwise missing section placements to the assigned custodian."""
    guard, separator, body = packet.partition(b"\n")
    if (
        separator != b"\n"
        or guard != roles.NO_TOOLS.encode()
        or set(final_layouts)
        != {
            "dimension-blocks",
            "bindings-first",
        }
        or len(final_layouts) != 2
    ):
        raise ValueError("exact blind custody scope and both section layouts required")
    layouts = cp.json_bytes(
        dict(
            final_in_packet_order=final_layouts,
            spent_in_packet_order=["dimension-blocks", "dimension-blocks"],
        )
    )
    return guard + separator + INSTRUCTION.encode() + b"Section placements: " + layouts + body


def result_rows(raw: dict, ids: list[str]) -> dict:
    """Check the same slot coverage, semantic and evidence gates as live custody."""
    result = roles._answers({"answer": raw}, ids)
    for row in result:
        if (
            type(row.get("adequate")) is not bool
            or type(row.get("semantic_problem")) is not bool
            or type(row.get("final_adequate")) is not bool
            or type(row.get("resolved")) is not bool
            or type(row.get("resolution_rationale")) is not str
            or not row["resolution_rationale"].strip()
            or type(row.get("issues")) is not list
            or type(row.get("rationale")) is not str
            or not row["rationale"].strip()
        ):
            raise ValueError("malformed custodian proof")
    return dict(
        assigned=len(result),
        semantic_problems=sum(row["semantic_problem"] for row in result),
        final_unresolved=sum(not row["final_adequate"] or not row["resolved"] for row in result),
        original_concerns=sum(not row["adequate"] or bool(row["issues"]) for row in result),
    )


def _sources(repo: Path) -> tuple[bytes, list[str], dict]:
    terminal_pin, _ = prefix.verify_terminal(repo, astra=True)
    terminal_file = repo / prefix.ASTRA_TERMINAL
    if cp.object_at(terminal_file)["result"] != {
        "status": "technical-stop",
        "reason": "unresolved final wording/semantic problem",
        "contexts_spent": 30,
        "stop_sha256": "d72fe76ea20728625d9ad72440f48142b4c39c790fc23ae3485b90105ce51b9d",
    }:
        raise ValueError("exact first custodian stop required")
    profile = repo / launch.TERRA_READERS_PROFILE_PATH
    profile_data = launch.load_profile(profile)
    source = repo / prefix.ASTRA_CUSTODY
    directory = source / "custodian-0"
    original = prefix.context_for(Path(profile_data.scratch_root), "custodian-0", astra=True)
    packet = (original / "evidence/packet.bin").read_bytes()
    role = roles.load(repo / profile_data.roles_config).custodian
    result, raw = transport.replay_role(
        directory,
        original,
        profile,
        role="custodian",
        requested=(role.model, role.effort, role.input_tokens, role.output_tokens),
        packet_sha256=transport.raw_hash(packet),
        enforce_token_caps=False,
    )
    ids = [str(item["id"]) for item in cp.strict_json(raw)["items"]]
    expected_ids = [f"{index // 2}/reader{index % 2}" for index in range(59)]
    if (
        ids != expected_ids
        or result_rows(cp.strict_json(raw), ids)["semantic_problems"] != 59
        or result["journal_sha256"]
        != "c9de5c98df5179e7b7f670f682f65945e9643ca32108abacf693b1c2008335c3"
    ):
        raise ValueError("original Luna evidence differs")
    grams = roles.generator.validate_grammars(cp.object_at(source / "grammars.json"))
    replay = clarified(packet, [gram["layout"] for gram in grams])
    return (
        replay,
        ids,
        dict(
            terminal_sha256=terminal_pin,
            original_journal_sha256=result["journal_sha256"],
            original_packet_sha256=transport.raw_hash(packet),
            packet_sha256=transport.raw_hash(replay),
        ),
    )


def _reference_sources(repo: Path) -> tuple[bytes, list[str], dict]:
    terminal_pin, _ = reference.verify_terminal(repo)
    root = repo / reference.CUSTODY
    terminal = cp.object_at(repo / reference.TERMINAL)["result"]
    if terminal != {
        "status": "technical-stop",
        "reason": "unresolved final wording/semantic problem",
        "contexts_spent": 28,
        "stop_sha256": "b9169b37617a6bd4541ea4b77244dec45e32198551ae5888eb84c79dad8d38ae",
    }:
        raise ValueError("exact third custodian stop required")
    profile = repo / launch.REFERENCE_PROFILE_PATH
    p = launch.load_profile(profile)
    directory = root / REFERENCE_SLOT
    original, _, _ = reference.context_assignment(root, REFERENCE_SLOT, profile, p)
    packet = (original / "evidence/packet.bin").read_bytes()
    role = roles.load(repo / p.roles_config).custodian
    packet_sha256 = transport.raw_hash(packet)
    checked, raw = transport.replay_role(
        directory,
        original,
        profile,
        role="custodian",
        requested=(role.model, role.effort, role.input_tokens, role.output_tokens),
        packet_sha256=packet_sha256,
        enforce_token_caps=False,
    )
    ids = [f"{index // 2}/reader{index % 2}" for index in range(118, 177)]
    counts = result_rows(cp.strict_json(raw), ids)
    guard, _, body = packet.partition(b"\n")
    if (
        guard != roles.NO_TOOLS.encode()
        or counts
        != dict(assigned=59, semantic_problems=12, final_unresolved=0, original_concerns=21)
        or checked["journal_sha256"]
        != "83aca292969720b3a1d3e25dbaabf5e4cfb9b6f90da6b50863c85a84dc7c2889"
    ):
        raise ValueError("original third custodian evidence differs")
    clarified_packet = guard + b"\n" + REFERENCE_INSTRUCTION.encode() + body
    return (
        clarified_packet,
        ids,
        dict(
            terminal_sha256=terminal_pin,
            original_journal_sha256=checked["journal_sha256"],
            original_packet_sha256=packet_sha256,
            packet_sha256=transport.raw_hash(clarified_packet),
        ),
    )


def prepare(repo: Path, session: Path, *, reference_candidate: bool = False) -> dict:
    """Capture the exact model-free Astra custodian preview."""
    sources = _reference_sources if reference_candidate else _sources
    packet, _, identity = sources(repo)
    profile = repo / launch.ASTRA_CUSTODIAN_PROFILE_PATH
    p = launch.load_profile(profile)
    preview = launch.capture(
        root=repo,
        profile_path=profile,
        executable=Path(p.executable),
        catalog=Path(p.catalog_source),
        session=session,
        role="custodian",
        packet=packet,
    )
    pin = sha(session / "evidence/receipt.json")
    if preview["client_context_matches"]:
        launch.verify(session, profile, pin, before_call=True)
    return dict(
        version=REFERENCE_VERSION if reference_candidate else VERSION,
        **identity,
        session=str(session),
        receipt_sha256=pin,
        profile_sha256=sha(profile),
        context_sha256=preview["normalized_context_sha256"],
        client_context_matches=preview["client_context_matches"],
    )


def run(repo: Path, *, reference_candidate: bool = False) -> dict:
    """Spend the exact admitted packet once and retain its terminal verdict."""
    from evalaware.blackbox.context_review_v5 import _git

    if _git(repo, "status", "--porcelain"):
        raise ValueError("clean committed tree required")
    releases = REFERENCE_RELEASES if reference_candidate else RELEASES
    version = REFERENCE_VERSION if reference_candidate else VERSION
    plan_path = releases / "custody-replay.json"
    pin = cp.strict_json(continuation._committed(repo, "HEAD", releases / "review-preuse.json"))
    head = pin["head"]
    _git(repo, "merge-base", "--is-ancestor", head, "HEAD")
    decision = REFERENCE_ADR if reference_candidate else ADR
    if b"**Status:** accepted" not in continuation._committed(repo, head, decision):
        raise ValueError("exact committed custodian adjudication required")
    if _git(repo, "diff", head, "HEAD", "--", "src", "scripts", "tests", "configs", str(plan_path)):
        raise ValueError("unreviewed custodian replay implementation or plan")
    kind = REFERENCE_REVIEW if reference_candidate else "custody-replay-preuse"
    prefix.verify_fresh_review(repo, head, releases, kind)
    plan = cp.strict_json(continuation._committed(repo, head, plan_path))
    sources = _reference_sources if reference_candidate else _sources
    packet, ids, identity = sources(repo)
    profile = repo / launch.ASTRA_CUSTODIAN_PROFILE_PATH
    p = launch.load_profile(profile)
    store_spec = REFERENCE_STORE if reference_candidate else STORE
    session = Path(p.scratch_root) / store_spec.name.removeprefix("audit-") / "context"
    receipt = launch.verify(session, profile, plan["receipt_sha256"], before_call=True)
    if plan != dict(
        version=version,
        **identity,
        session=str(session),
        receipt_sha256=plan["receipt_sha256"],
        profile_sha256=sha(profile),
        context_sha256=receipt["normalized_context_sha256"],
        client_context_matches=True,
    ) or (
        (receipt["model"], receipt["effort"]) != launch.ASTRA_FALLBACK
        or receipt["packet_sha256"] != transport.raw_hash(packet)
        or receipt["role"] != "custodian"
    ):
        raise ValueError("unreviewed actual Astra custodian preview")
    spent = REFERENCE_SPENT if reference_candidate else SPENT
    source_custody = reference.CUSTODY if reference_candidate else prefix.ASTRA_CUSTODY
    publish(
        repo / spent, dict(version=version, plan_sha256=sha(repo / plan_path), review_head=head)
    )
    store = repo / store_spec
    try:
        result = transport.execute(
            store,
            session,
            profile,
            context_pin=plan["receipt_sha256"],
            input_cap=receipt["input_cap"],
            output_cap=receipt["output_cap"],
            deadline=monotonic() + 900,
            max_bytes=5_000_000,
            poll_seconds=0.5,
            enforce_token_caps=False,
        )
        if result["context"] in {
            cp.object_at(process)["context"]
            for process in (repo / source_custody).glob("*/process.json")
        }:
            raise ValueError("custodian replay reused an earlier context")
        counts = result_rows(result["answer"], ids)
        fallback = set(cp.object_at(repo / source_custody / "fallback.json")["items"])
        late = sum(
            int(row["id"].split("/")[0]) not in fallback
            and (not row["adequate"] or bool(row["issues"]))
            for row in result["answer"]["items"]
        )
        counts["late_concerns"] = late
        accepted = not (counts["semantic_problems"] or counts["final_unresolved"] or late)
        outcome = dict(
            status="packet-pass" if accepted else "packet-evidence-stop",
            counts=counts,
            **{
                key: result[key]
                for key in ("input_tokens", "output_tokens", "journal_sha256", "output_sha256")
            },
        )
    except (ValueError, TimeoutError) as exc:
        store.mkdir(exist_ok=True)
        outcome = dict(status="technical-stop", reason=str(exc))
    outcome.update(version=version, plan_sha256=sha(repo / plan_path), review_head=head)
    publish(store / "outcome.json", outcome)
    return outcome
