"""Bind an early admitted two-author grammar pair to EXP-047 material."""

from pathlib import Path
from shutil import copytree

from evalaware.blackbox import context_audit_continuation_v5 as evidence
from evalaware.blackbox import context_grammar_successor as early
from evalaware.blackbox import context_material_checkpoints as cp
from evalaware.blackbox import context_roles_v5 as roles
from evalaware.blackbox import context_transport_v5 as transport
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_caller import publish
from evalaware.blackbox.context_procedural_v5 import sha
from evalaware.data import context_final_v4 as grammar
from evalaware.utils.paths import REPO_ROOT

ADR = "docs/decisions/ADR-0074-exp047-grammar-checkpoint-material.md"
SUFFIX = "reference-candidate"
RELEASES = early.SEPARATE.releases.with_name(f"releases-v5-{SUFFIX}")
CUSTODY = early.SEPARATE.store.with_name(f"custody-v5-{SUFFIX}")
INTEGRATION = Path(f"configs/evals/context-judgment-integration-v5-{SUFFIX}.yaml")
CONTEXT_FOLDER = f"material-{SUFFIX}"
REVIEW_KIND = "reference-candidate-preuse"
EARLY_RECEIPT = "grammar-admission.json"
VERSION = "exp047-reference-candidate-material-v1"
ADMISSION = RELEASES / "grammar-binding.json"
TERMINAL = CUSTODY.with_name("reference-candidate-terminal.json")
LIVE_ROLES = ("reader", "terra", "custodian")


def _stage_author(source: Path, destination: Path) -> None:
    if destination.resolve() != destination:
        raise ValueError("staged author directory must be physically separate")
    if not destination.exists():
        copytree(source, destination)
    if not destination.is_dir() or destination.samefile(source):
        raise ValueError("staged author directory must be physically separate")
    for file in source.iterdir():
        copy = destination / file.name
        if copy.is_symlink() or copy.samefile(file) or sha(file) != sha(copy):
            raise ValueError("staged selected author receipt differs")


def _check_pass(repo: Path) -> tuple[dict, str]:
    pin, _ = early.verify_terminal(repo, stage=early.SEPARATE)
    public = cp.strict_json(evidence._committed(repo, "HEAD", early.SEPARATE.result))
    outcome = public["outcome"]
    if (
        outcome["status"] != "grammar-pass"
        or outcome["audit"]["coherent"] != 2
        or outcome["audit"]["disjoint"] != len(early.PAIRS)
        or outcome["audit"]["reference_cases"]
        != {f"final{i}/{case}": True for i in range(2) for case in early.CASE_INPUTS}
        or set(outcome["selected_slots"]) != {"prose", "table"}
        or public["terminal_exit"] != 0
    ):
        raise ValueError("complete passed two-author grammar checkpoint required")
    slots = [row["slot"] for row in outcome["author_attempts"]]
    exact = []
    for name in ("prose", "table"):
        slot = outcome["selected_slots"][name]
        index = int(slot.removeprefix(name + "-"))
        if slot != f"{name}-{index}" or not 0 <= index < 3:
            raise ValueError("unexpected early author checkpoint")
        exact.extend(f"{name}-{i}" for i in range(index + 1))
    if slots != exact:
        raise ValueError("early author checkpoints differ from release order")
    return outcome, pin


def admission_identity(repo: Path) -> dict:
    """Derive a binding without exposing either grammar to a measured caller."""
    outcome, pin = _check_pass(repo)
    selected = set(outcome["selected_slots"].values())
    by_author = [row for row in outcome["author_attempts"] if row["slot"] in selected]
    return dict(
        version=VERSION,
        outcome_sha256=pin,
        grammar_sha256=outcome["grammar_sha256"],
        selected_slots=outcome["selected_slots"],
        audit_journal_sha256=outcome["audit"]["journal_sha256"],
        authors=[
            dict(
                slot=row["slot"],
                journal_sha256=row["journal_sha256"],
                input_sha256=row["input_sha256"],
                output_sha256=row["output_sha256"],
            )
            for row in by_author
        ],
    )


def replay(
    repo: Path, target: Path | None
) -> tuple[dict, list[dict], tuple[int, int, int], set[str]]:
    """Revalidate both author and grammar journals locally before assembling."""
    outcome, _pin = _check_pass(repo)
    stage = early.SEPARATE
    original = repo / stage.store
    rc = roles.load(repo / launch.TERRA_READERS_ROLES_PATH)
    config = roles.build.load(repo / rc.build_config)
    selected = set(outcome["selected_slots"].values())
    profile_paths = dict(stage.author_profiles)
    used = set()
    total_input = total_output = 0
    pair, components = [], []
    for attempt in outcome["author_attempts"]:
        slot = attempt["slot"]
        name, _, index = slot.partition("-")
        profile_path = repo / profile_paths[name]
        profile = launch.load_profile(profile_path)
        packets = launch.author_packets(repo, profile)
        assigned = launch.material_role(profile, rc, "author")
        result, raw = transport.replay_role(
            original / slot,
            early._role_session(repo, slot, stage),
            profile_path,
            role="author",
            requested=(
                assigned.model,
                assigned.effort,
                assigned.input_tokens,
                assigned.output_tokens,
            ),
            packet_sha256=transport.raw_hash(packets[int(index)]),
            enforce_token_caps=False,
        )
        digest = roles.a.digest(result["context"])
        if (
            attempt != cp.object_at(original / f"{slot}-outcome.json")
            or early._receipt(result) != {k: attempt[k] for k in early._receipt(result)}
            or attempt["status"] != ("selected" if slot in selected else "mechanically-ineligible")
            or digest in used
        ):
            raise ValueError("early author evidence differs")
        used.add(digest)
        total_input += result["input_tokens"]
        total_output += result["output_tokens"]
        if slot not in selected:
            continue
        answer = cp.strict_json(raw)
        assigned_layout = "bindings-first" if name == "prose" else "bindings-last"
        pair.extend(
            grammar.validate_grammars(
                answer, distinct_layouts=True, assigned_layout=assigned_layout
            )
        )
        components.append(
            dict(**result, member=f"author-{name}", model=assigned.model, effort=assigned.effort)
        )
        if target is not None:
            _stage_author(original / slot, target / f"author-{name}")
    grammar.validate_grammars({"grammars": pair}, distinct_layouts=True)
    if (
        roles.a.digest(pair) != outcome["grammar_sha256"]
        or early.check_symbolic_frames(pair) != outcome["symbolic_frames"]
    ):
        raise ValueError("staged grammar pair differs")
    early.check_structure(pair)
    early.check_legend_forms(pair)
    _, spent, _ = early._fields(pair, config)
    packet = early.grammar_audit_packet(pair, spent, stage)
    profile_path = repo / stage.profile
    assigned = launch.material_role(launch.load_profile(profile_path), rc, "custodian")
    checked, raw_audit = transport.replay_role(
        original / "grammar-auditor",
        early._role_session(repo, "grammar-auditor", stage),
        profile_path,
        role="custodian",
        requested=(assigned.model, assigned.effort, assigned.input_tokens, assigned.output_tokens),
        packet_sha256=transport.raw_hash(packet),
        enforce_token_caps=False,
    )
    audit_digest = roles.a.digest(checked["context"])
    if (
        dict(**early._receipt(checked), **early.reference_audit(cp.strict_json(raw_audit), pair))
        != outcome["audit"]
        or audit_digest in used
    ):
        raise ValueError("early independent grammar journal differs")
    used.add(audit_digest)
    total_input += checked["input_tokens"]
    total_output += checked["output_tokens"]
    if target is not None:
        cp.preserve(target / EARLY_RECEIPT, admission_identity(repo))
    authored = dict(
        answer={"grammars": pair},
        components=components,
        input_sha256=roles.a.digest([r["input_sha256"] for r in components]),
        output_sha256=roles.a.digest([r["output_sha256"] for r in components]),
    )
    return authored, pair, (len(outcome["author_attempts"]) + 1, total_input, total_output), used


def capture_preflight(repo: Path) -> dict:
    """Replay the accepted early proof and capture inert material contexts."""
    replay(repo, None)
    path = repo / launch.REFERENCE_PROFILE_PATH
    profile = launch.load_profile(path)
    previews = {}
    for name in LIVE_ROLES:
        session = Path(profile.scratch_root) / f"{CONTEXT_FOLDER}-preflight" / name
        packet = (roles.NO_TOOLS + "\nINERT material role readiness").encode()
        captured = early._capture(repo, name, packet, session, launch.REFERENCE_PROFILE_PATH)
        launch.verify(session, path, captured["receipt_sha256"], before_call=True)
        previews[name] = captured
    return {"checkpoint": admission_identity(repo), "previews": previews}


def verify_admission(repo: Path, head: str) -> None:
    """Require exact reviewed grammar binding and preflight before material access."""
    _verify_confirmation(repo, head)
    plan = cp.strict_json(evidence._committed(repo, head, ADMISSION))
    if plan["checkpoint"] != admission_identity(repo) or set(plan["previews"]) != set(LIVE_ROLES):
        raise ValueError("reviewed reference candidate binding differs")
    path = repo / launch.REFERENCE_PROFILE_PATH
    profile = launch.load_profile(path)
    for name in LIVE_ROLES:
        pinned = plan["previews"][name]
        session = Path(profile.scratch_root) / f"{CONTEXT_FOLDER}-preflight" / name
        preview = launch.verify(session, path, pinned["receipt_sha256"])
        if (
            preview["role"] != name
            or preview["packet_sha256"] != pinned["packet_sha256"]
            or preview["normalized_context_sha256"] != pinned["context_sha256"]
        ):
            raise ValueError("reviewed material readiness differs")


def _verify_confirmation(repo: Path, head: str) -> None:
    from evalaware.blackbox import context_review_v5 as review

    profile_path = repo / evidence.REVIEW_PROFILE
    profile = launch.load_profile(profile_path)
    original = Path(profile.scratch_root) / "reviews" / REVIEW_KIND
    followup = original.with_name(f"{REVIEW_KIND}-startup-confirmation")
    start = cp.strict_json(evidence._committed(repo, "HEAD", RELEASES / "review-preuse.json"))
    pin = cp.strict_json(evidence._committed(repo, "HEAD", RELEASES / "review-startup.json"))
    preview = launch.verify(original / "session", profile_path, start["receipt_sha256"])
    initial = cp.object_at(original / "output/accepted-review.json")
    initial_path = original / "output/journal.jsonl"
    command = review.scoped_command(repo, start["head"], profile, REVIEW_KIND)
    initial_journal = initial_path.read_bytes()
    initial_checked = transport.reviewer_journal(
        initial_journal, input_cap=None, output_cap=None, allowed_commands=[command]
    )
    review.require_verification(initial_journal)
    if (
        start["kind"] != REVIEW_KIND
        or start["packet_sha256"] != preview["packet_sha256"]
        or initial["input_sha256"] != start["packet_sha256"]
        or initial["journal_sha256"] != sha(initial_path)
        or initial["context"] != initial_checked["context"]
        or initial["answer"] != cp.strict_json(initial_checked["response"].encode())
        or initial["answer"]["verdict"] != "FIX-BEFORE-USE"
    ):
        raise ValueError("original reference-candidate review evidence differs")
    raw = (followup / "output/journal.jsonl").read_bytes()
    command = review.scoped_command(repo, head, profile, REVIEW_KIND)
    checked = transport.reviewer_journal(
        raw, input_cap=None, output_cap=None, allowed_commands=[command]
    )
    review.require_verification(raw)
    verdict = cp.strict_json(checked["response"].encode())
    if (
        pin
        != dict(
            head=head,
            kind=followup.name,
            context_sha256=roles.a.digest(initial["context"]),
            initial_journal_sha256=sha(initial_path),
            packet_sha256=sha(followup / "packet.txt"),
            preview_sha256=sha(followup / "preview.json"),
            prior_rollout_sha256=sha(followup / "prior-rollout.jsonl"),
            exec_sha256=sha(followup / "exec.json"),
            profile_sha256=sha(profile_path),
        )
        or checked["context"] != initial["context"]
        or verdict.get("verdict") != "PASS"
        or verdict.get("review_head") != head
    ):
        raise ValueError("exact same-context reference candidate PASS required")


def context_assignment(
    custody: Path, slot: str, profile_path: Path, profile: launch.Profile
) -> tuple[Path, Path, tuple[str, str]]:
    """Derive exact expected client paths and requested model/effort by role."""
    if custody != REPO_ROOT / CUSTODY:
        raise ValueError("unexpected reference candidate custody")
    if slot.startswith("author-"):
        name = slot.removeprefix("author-")
        selected = cp.object_at(custody / EARLY_RECEIPT)["selected_slots"][name]
        assigned_profile = REPO_ROOT / dict(early.SEPARATE.author_profiles)[name]
        identity = launch.REFERENCE_AUTHORS[("prose", "table").index(name)]
        return early._role_session(REPO_ROOT, selected, early.SEPARATE), assigned_profile, identity
    prefix, _, _ = slot.rpartition("-")
    identities = {
        "reader0": launch.TERRA_READERS,
        "reader1": launch.TERRA_READERS,
        "terra": launch.ASTRA_FALLBACK,
        "custodian": launch.GRAMMAR_AUDITOR,
    }
    if prefix not in identities:
        raise ValueError("unknown reference candidate role slot")
    return (
        Path(profile.scratch_root) / CONTEXT_FOLDER / "contexts" / slot,
        profile_path,
        identities[prefix],
    )


def verify_sealed_checkpoint(
    custody: Path, proof: dict, bindings: dict, *, continued: bool = False
) -> None:
    """Check the committed grammar admission and author journal links without bank text."""
    prior = admission_identity(REPO_ROOT)
    if (
        (not continued and custody != REPO_ROOT / CUSTODY)
        or cp.object_at(custody / EARLY_RECEIPT) != prior
        or proof["journals"]["author"] != [row["journal_sha256"] for row in prior["authors"]]
        or any(
            bindings[f"author_{direction}"]
            != roles.a.digest([row[f"{direction}_sha256"] for row in prior["authors"]])
            for direction in ("input", "output")
        )
    ):
        raise ValueError("sealed reference candidate lacks the accepted grammar checkpoint")


def record_terminal(repo: Path, release_path: Path, head: str, result: dict) -> None:
    """Preserve the exact outcome without adding a file to the sealed evidence tree."""
    publish(
        repo / TERMINAL,
        dict(
            version=VERSION,
            review_head=head,
            release_sha256=sha(release_path),
            result=result,
        ),
    )


def verify_terminal(repo: Path) -> tuple[str, bytes]:
    """Bind an actual-outcome review to the exact full-material stop or seal."""
    raw = evidence._committed(repo, "HEAD", RELEASES / "material.json")
    release = cp.strict_json(raw)
    terminal = cp.object_at(repo / TERMINAL)
    result = terminal["result"]
    kind = {"sealed": "seal", "technical-stop": "stop"}.get(result["status"])
    if (
        kind is None
        or terminal["version"] != VERSION
        or terminal["review_head"] != release["review_head"]
        or terminal["release_sha256"] != transport.raw_hash(raw)
        or sha(repo / CUSTODY / f"{kind}.json") != result[f"{kind}_sha256"]
    ):
        raise ValueError("exact reference candidate terminal required")
    verify_admission(repo, release["review_head"])
    digest = sha(repo / TERMINAL)
    return digest, b"Exact EXP-047 reference candidate material terminal:\n" + cp.json_bytes(
        dict(terminal_sha256=digest, **terminal)
    ) + b"\n"
