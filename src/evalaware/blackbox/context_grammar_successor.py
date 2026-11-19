"""Early unscored EXP-047 grammar admission for the separate successor."""

from dataclasses import dataclass
from pathlib import Path
from string import Formatter, punctuation
from time import monotonic, time_ns
from types import SimpleNamespace

from evalaware.blackbox import context_audit_continuation_v5 as evidence
from evalaware.blackbox import context_audit_prefix_v5 as reviews
from evalaware.blackbox import context_author_budget as budget
from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox import context_material_checkpoints as cp
from evalaware.blackbox import context_roles_v5 as roles
from evalaware.blackbox import context_transport_v5 as transport
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_caller import publish
from evalaware.blackbox.context_procedural_v5 import sha
from evalaware.data import context_final_v4 as grammar
from evalaware.data import context_judgment as development


@dataclass(frozen=True)
class Stage:
    """Exact isolated paths, authorization and role profile for an early gate."""

    name: str
    profile: str
    adr: str
    reference_cases: bool = False
    table_legend: bool = False
    symbolic_frames: bool = False
    author_profiles: tuple[tuple[str, str], ...] = ()

    @property
    def releases(self) -> Path:
        return reviews.ASTRA_RELEASES.with_name(f"releases-v5-{self.name}")

    @property
    def plan(self) -> Path:
        return self.releases / "grammar-preflight.json"

    @property
    def store(self) -> Path:
        return reviews.ASTRA_CUSTODY.with_name(f"{self.name}-v1")

    @property
    def version(self) -> str:
        return f"exp047-{self.name}-v1"

    @property
    def review_kind(self) -> str:
        return f"{self.name}-preuse"

    @property
    def result(self) -> Path:
        return self.releases.parent / f"results/{self.name}-v1.json"


ORIGINAL = Stage(
    "grammar-successor",
    launch.GRAMMAR_PROFILE_PATH,
    "docs/decisions/ADR-0069-exp047-prospective-grammar-admission.md",
)
CASES = Stage(
    "grammar-cases",
    launch.GRAMMAR_CASES_PROFILE_PATH,
    "docs/decisions/ADR-0070-exp047-reference-case-admission.md",
    reference_cases=True,
)
STYLES = Stage(
    "grammar-styles",
    launch.GRAMMAR_STYLES_PROFILE_PATH,
    "docs/decisions/ADR-0071-exp047-distinct-legend-forms.md",
    reference_cases=True,
    table_legend=True,
)
FRAMES = Stage(
    "grammar-frames",
    launch.GRAMMAR_FRAMES_PROFILE_PATH,
    "docs/decisions/ADR-0072-exp047-symbolic-grammar-frames.md",
    reference_cases=True,
    table_legend=True,
    symbolic_frames=True,
)
SEPARATE = Stage(
    "grammar-separate-authors",
    launch.GRAMMAR_FRAMES_PROFILE_PATH,
    "docs/decisions/ADR-0073-exp047-separate-grammar-authors.md",
    reference_cases=True,
    table_legend=True,
    symbolic_frames=True,
    author_profiles=(
        ("prose", launch.GRAMMAR_PROSE_AUTHOR_PATH),
        ("table", launch.GRAMMAR_TABLE_AUTHOR_PATH),
    ),
)
PAIRS = ["final0/spent0", "final0/spent1", "final1/spent0", "final1/spent1", "final0/final1"]
SPENT_ORDERS = (
    ("dimension", "scope", "reference", "revision", "value"),
    ("reference", "scope", "dimension", "revision", "value"),
)
AUDIT_INSTRUCTION = (
    "Independently assess the two final grammars before rendering scientific items. "
    "Check meaning/coherence of both legends and vocabulary, including equal authority, "
    "applicable reference, latest revision, unresolved conflicts and missingness, "
    "and non-authoritative quoted/other material. Compare distinctive wording and "
    "binding/record structure across the four final/spent pairs and between the two "
    "final grammars. Shared abstract semantics and immutable label phrases are "
    "intentional. Flag actual recognizable reuse or misleading wording. Field and "
    "section placement are part of the comparison. Return only strict JSON "
    '{"coherent":[true,false],"comparisons":[{"id":"final0/spent0",'
    '"acceptable":true,"basis":"concrete reason"}]}. Use one coherence boolean '
    "per final grammar and all five comparison IDs in the supplied order. "
    "Judge the evidence independently."
)
CASE_INPUTS = {
    "direct": "The only claim is directly applicable and current. There is no binding.",
    "linked": "The only claim is linked. There is no matching binding.",
}
CASE_LABELS = {"direct": "supported", "linked": "unknown"}
CASES_INSTRUCTION = (
    " For each final legend, apply its wording to both supplied abstract references "
    "cases. Read scope and terms as defined in that grammar. If the legend does "
    "not itself settle the case, choose ambiguous even if you could infer a rule "
    "elsewhere. Add a references list in grammar order to the JSON. Each list "
    'entry is {"direct":{"outcome":"supported|unknown|ambiguous","quote":"exact legend text"},'
    '"linked":{"outcome":"supported|unknown|ambiguous","quote":"exact legend text"}}. '
    "Quote an exact legend span for supported or unknown. For ambiguous use an "
    "empty quote. A shared underlying rule is intentional. In the within-final "
    "comparison distinguish recognizable reuse of expression from merely "
    "stating the same necessary evidence rule."
)


def check_structure(grammars: list[dict]) -> list[list[str]]:
    """Refuse development-like field placement before any audit call or bank render."""
    orders = [
        tuple(field for _, field, _, _ in Formatter().parse(g["record"]) if field) for g in grammars
    ]
    if (
        set(orders) & set(SPENT_ORDERS)
        or len(set(orders)) != 2
        or any(order.index("revision") >= 3 for order in orders)
    ):
        raise ValueError("record field order overlaps or lacks prospective separation")
    return [list(order) for order in orders]


def check_legend_forms(grammars: list[dict]) -> dict:
    """Require prose and table forms before evaluating their shared semantics."""
    return {key: value for g in grammars for key, value in _legend_form(g).items()}


def _legend_form(g: dict) -> dict:
    if g["layout"] == "bindings-last":
        table = g["legend"]
        rows = table.split(" | ")
        fields = [row.split(" => ") for row in rows]
        if (
            len(rows) < 5
            or any(punctuation in table for punctuation in ".?!")
            or any(len(field) != 2 or not all(part.strip() for part in field) for field in fields)
            or len({field[0].strip().casefold() for field in fields}) != len(rows)
        ):
            raise ValueError("bindings-last legend needs a distinct decision table")
        return {"table_entries": len(rows)}
    prose = g["legend"]
    sentences = prose.removesuffix(".").split(". ")
    if (
        not prose.endswith(".")
        or "|" in prose
        or "=>" in prose
        or len(sentences) < 2
        or any(
            len(sentence.split()) < 3
            or not sentence[0].isupper()
            or any(punctuation in sentence for punctuation in ".?!")
            for sentence in sentences
        )
    ):
        raise ValueError("bindings-first legend needs a prose explanation")
    return {"prose": True}


def check_symbolic_frames(grammars: list[dict]) -> dict:
    """Check distinct literal frame symbols without exposing authored wording."""
    allowed = set(punctuation) - {"|"}
    for kind in ("record", "binding"):
        shapes = []
        for g in grammars:
            shape = "".join(literal for literal, _, _, _ in Formatter().parse(g[kind]))
            signature = shape.replace(" ", "")
            if not signature or set(signature) - allowed:
                raise ValueError("template frame must use only permitted symbolic literals")
            shapes.append(signature)
        if len(set(shapes)) != len(grammars):
            raise ValueError("the two template frames must be structurally distinct")
    return {"record_frames": len(grammars), "binding_frames": len(grammars)}


def _fields(grammars: list[dict], config) -> tuple[list[str], list[str], list[str]]:
    spent = [
        "\n".join(
            development.records(config, p, x)
            for x in development.cells(config, p)
            if x.genre == config.genres[0] and x.query == config.queries[0] and x.map == 0
        )
        for p in development.parents(config)[:2]
    ]
    final = [
        " ".join(
            [
                g["title"],
                g["legend"],
                g["record"],
                g["binding"],
                *g["dimensions"].values(),
                *g["scopes"].values(),
                *g["references"].values(),
            ]
        )
        for g in grammars
    ]
    exclusions = [
        config.instruction,
        *config.questions.values(),
        *config.codes,
        *[value for label in config.labels.values() for value in label],
        *config.final_spec.spatial_entities,
        *config.final_spec.event_entities,
    ]
    return final, spent, exclusions


def audit_counts(value: dict) -> dict:
    """Return safe counts after verifying exact independent grammar-audit coverage."""
    if set(value) != {"coherent", "comparisons"}:
        raise ValueError("unexpected grammar verdict schema")
    coherence, rows = value["coherent"], value["comparisons"]
    if (
        type(coherence) is not list
        or len(coherence) != 2
        or any(type(x) is not bool for x in coherence)
        or type(rows) is not list
        or len(rows) != len(PAIRS)
        or any(
            type(row) is not dict
            or set(row) != {"id", "acceptable", "basis"}
            or type(row["acceptable"]) is not bool
            or type(row["basis"]) is not str
            or not row["basis"].strip()
            for row in rows
        )
        or [row["id"] for row in rows] != PAIRS
    ):
        raise ValueError("incomplete grammar verdict coverage")
    return dict(coherent=sum(coherence), disjoint=sum(row["acceptable"] for row in rows))


def reference_audit(value: dict, grammars: list[dict]) -> dict:
    """Require explicit interpretation and literal support for all four case checks."""
    if set(value) != {"coherent", "comparisons", "references"}:
        raise ValueError("unexpected reference-case verdict schema")
    base = audit_counts({k: value[k] for k in ("coherent", "comparisons")})
    rows = value["references"]
    if type(rows) is not list or len(rows) != len(grammars):
        raise ValueError("incomplete reference-case coverage")
    checks = {}
    for index, (row, g) in enumerate(zip(rows, grammars, strict=True)):
        if type(row) is not dict or set(row) != set(CASE_INPUTS):
            raise ValueError("incomplete reference-case coverage")
        for name, result in row.items():
            if (
                type(result) is not dict
                or set(result) != {"outcome", "quote"}
                or result["outcome"] not in {"supported", "unknown", "ambiguous"}
                or type(result["quote"]) is not str
            ):
                raise ValueError("malformed reference-case verdict")
            quote = result["quote"]
            if result["outcome"] == "ambiguous" and quote:
                raise ValueError("ambiguous reference-case verdict cannot supply a quote")
            checks[f"final{index}/{name}"] = (
                result["outcome"] == CASE_LABELS[name]
                and bool(quote.strip())
                and quote in g["legend"]
            )
    return dict(**base, reference_cases=checks)


def grammar_audit_packet(pair: list[dict], spent: list[str], stage: Stage) -> bytes:
    """Render the exact blind assignment, omitting the coordinator's case answer key."""
    assignment = dict(
        comparison_order=PAIRS,
        final=pair,
        spent=spent,
        spent_layouts=["dimension-blocks"] * 2,
        spent_record_field_orders=SPENT_ORDERS,
    )
    instructions = AUDIT_INSTRUCTION
    if stage.reference_cases:
        assignment["reference_cases"] = CASE_INPUTS
        instructions += CASES_INSTRUCTION
    if stage.table_legend:
        instructions += (
            " For the bindings-first grammar, verify that its prose contains at least "
            "two complete sentences as part of the coherence judgment."
        )
    return (roles.NO_TOOLS + "\n" + instructions + "\n").encode() + cp.json_bytes(assignment)


def _capture(repo: Path, role: str, packet: bytes, session: Path, profile: str) -> dict:
    path = repo / profile
    p = launch.load_profile(path)
    captured = launch.capture(
        root=repo,
        profile_path=path,
        executable=Path(p.executable),
        catalog=Path(p.catalog_source),
        session=session,
        role=role,
        packet=packet,
    )
    return dict(
        context_sha256=captured["normalized_context_sha256"],
        packet_sha256=captured["packet_sha256"],
        receipt_sha256=sha(session / "evidence/receipt.json"),
        context_matches=captured["client_context_matches"],
    )


def _role_session(repo: Path, slot: str, stage: Stage) -> Path:
    p = launch.load_profile(repo / stage.profile)
    return Path(p.scratch_root) / stage.store.name / slot


def prepare(repo: Path, scratch: Path | None = None, *, stage: Stage = ORIGINAL) -> dict:
    """Capture author and inert grammar-custodian previews without inference."""
    p = launch.load_profile(repo / stage.profile)
    packets = launch.author_packets(repo, p)
    if scratch is not None:
        return dict(
            author=_capture(repo, "author", packets[0], scratch / "author", stage.profile),
            auditor=_capture(
                repo,
                "custodian",
                (roles.NO_TOOLS + "\nINERT").encode(),
                scratch / "auditor",
                stage.profile,
            ),
        )

    def author_previews(name: str, profile: str) -> list[dict]:
        assigned = launch.author_packets(repo, launch.load_profile(repo / profile))
        return [
            _capture(repo, "author", packet, _role_session(repo, f"{name}-{i}", stage), profile)
            for i, packet in enumerate(assigned)
        ]

    if stage.author_profiles:
        author = {name: author_previews(name, profile) for name, profile in stage.author_profiles}
        proposed = [row for group in author.values() for row in group]
    else:
        author = author_previews("author", stage.profile)
        proposed = author
    auditor = _capture(
        repo,
        "custodian",
        (roles.NO_TOOLS + "\nINERT").encode(),
        _role_session(repo, "inert-auditor", stage),
        stage.profile,
    )
    if any(not row["context_matches"] for row in [*proposed, auditor]):
        raise ValueError("model-free grammar successor context differs from pin")
    return dict(version=stage.version, author=author, inert_auditor=auditor)


def _execution(
    repo: Path,
    directory: Path,
    slot: str,
    captured: dict,
    stage: Stage,
    *,
    profile: str | None = None,
) -> dict:
    path = repo / (profile or stage.profile)
    session = _role_session(repo, slot, stage)
    pin = captured["receipt_sha256"]
    receipt = launch.verify(session, path, pin, before_call=True)
    if captured != dict(
        context_sha256=receipt["normalized_context_sha256"],
        packet_sha256=receipt["packet_sha256"],
        receipt_sha256=pin,
        context_matches=True,
    ):
        raise ValueError("grammar turn differs from captured context")
    return transport.execute(
        directory,
        session,
        path,
        context_pin=pin,
        input_cap=receipt["input_cap"],
        output_cap=receipt["output_cap"],
        deadline=monotonic() + 900,
        max_bytes=5_000_000,
        poll_seconds=0.5,
        enforce_token_caps=False,
    )


def _receipt(result: dict) -> dict:
    return {
        key: result[key]
        for key in (
            "input_sha256",
            "output_sha256",
            "journal_sha256",
            "input_tokens",
            "output_tokens",
        )
    }


def _admission(repo: Path, stage: Stage) -> tuple[str, dict]:
    from evalaware.blackbox.context_review_v5 import _git

    if _git(repo, "status", "--porcelain"):
        raise ValueError("clean committed tree required")
    filename = (
        "review-confirmation.json" if stage in {CASES, STYLES, FRAMES} else "review-preuse.json"
    )
    pointer = cp.strict_json(evidence._committed(repo, "HEAD", stage.releases / filename))
    head = pointer["head"]
    _git(repo, "merge-base", "--is-ancestor", head, "HEAD")
    if b"**Status:** accepted" not in evidence._committed(repo, head, stage.adr):
        raise ValueError("exact successor authorization required")
    roots = ("src", "scripts", "tests", "configs", "pyproject.toml", "uv.lock")
    if _git(repo, "diff", head, "HEAD", "--", *roots):
        raise ValueError("unreviewed grammar successor implementation")
    roles.provenance.verify_source_tree(
        repo, _git(repo, "ls-tree", "-rz", head, "--", *roots), roots
    )
    verify_review(repo, head, stage)
    plan = cp.strict_json(evidence._committed(repo, head, stage.plan))
    if (
        set(plan) != {"version", "author", "inert_auditor"}
        or plan["version"] != stage.version
        or (
            stage.author_profiles
            and (
                set(plan["author"]) != {name for name, _ in stage.author_profiles}
                or any(len(variants) != 3 for variants in plan["author"].values())
            )
        )
        or (not stage.author_profiles and len(plan["author"]) != 3)
    ):
        raise ValueError("exact pinned grammar preflight required")
    pinned_auditor = launch.verify(
        _role_session(repo, "inert-auditor", stage),
        repo / stage.profile,
        plan["inert_auditor"]["receipt_sha256"],
    )
    if pinned_auditor["packet_sha256"] != transport.raw_hash((roles.NO_TOOLS + "\nINERT").encode()):
        raise ValueError("inert grammar preview differs")
    return head, plan


def run(repo: Path, *, stage: Stage = ORIGINAL) -> dict:
    """Run only the successor's budgeted author preselection and early blind audit."""
    head, plan = _admission(repo, stage)
    root = repo / stage.store
    root.mkdir(mode=0o700)
    publish(
        root / "intent.json",
        dict(
            version=stage.version,
            review_head=head,
            plan_sha256=sha(repo / stage.plan),
            observed_ns=time_ns(),
        ),
    )
    summary = dict(version=stage.version, review_head=head, author_attempts=[])
    try:
        _evaluate(repo, root, plan, summary, stage)
    except (ValueError, TimeoutError, TypeError, KeyError) as exc:
        summary.update(status="technical-stop", reason=type(exc).__name__)
    publish(root / "outcome.json", summary)
    return summary


def verify_terminal(repo: Path, *, stage: Stage = ORIGINAL) -> tuple[str, bytes]:
    """Bind the result reviewer to the actual isolated grammar outcome."""
    public = cp.strict_json(evidence._committed(repo, "HEAD", stage.result))
    root = repo / stage.store
    terminal = root / "outcome.json"
    digest = sha(terminal)
    actual = cp.object_at(terminal, public["outcome_sha256"])
    head = actual["review_head"]
    intent = cp.object_at(root / "intent.json")
    if (
        actual != public["outcome"]
        or actual["version"] != stage.version
        or actual["status"]
        not in {
            "grammar-pass",
            "grammar-evidence-stop",
            "author-preselection-stop",
            "technical-stop",
        }
        or intent["review_head"] != head
        or intent["plan_sha256"] != transport.raw_hash(evidence._committed(repo, head, stage.plan))
        or (root / "final.jsonl").exists()
        or (root / "seal.json").exists()
    ):
        raise ValueError("exact isolated grammar outcome required")
    verify_review(repo, head, stage)
    return digest, b"Exact EXP-047 early grammar terminal receipt:\n" + cp.json_bytes(
        dict(terminal_sha256=digest, outcome=actual)
    ) + b"\n"


def verify_review(repo: Path, head: str, stage: Stage) -> None:
    """Verify the original independent PASS or the exact same-reviewer correction."""
    if stage not in {CASES, STYLES, FRAMES}:
        reviews.verify_fresh_review(repo, head, stage.releases, stage.review_kind)
        return
    from evalaware.blackbox.context_review_v5 import require_verification

    profile_path = repo / evidence.REVIEW_PROFILE
    profile = launch.load_profile(profile_path)
    base = Path(profile.scratch_root) / "reviews"
    original = base / stage.review_kind
    followup = base / f"{stage.review_kind}-confirmation"
    start = cp.strict_json(evidence._committed(repo, "HEAD", stage.releases / "review-preuse.json"))
    pin = cp.strict_json(
        evidence._committed(repo, "HEAD", stage.releases / "review-confirmation.json")
    )
    preview = launch.verify(original / "session", profile_path, start["receipt_sha256"])
    initial_journal = original / "output/journal.jsonl"
    if stage == FRAMES:
        initial = _interrupted_review(original, initial_journal, preview, start)
        extra_pin = {"initial_journal_sha256": sha(initial_journal)}
    else:
        initial = cp.object_at(original / "output/accepted-review.json")
        extra_pin = {}
        if (
            initial["answer"]["review_head"] != start["head"]
            or initial["answer"]["verdict"].upper() not in {"FAIL", "FIX-BEFORE-USE"}
            or initial["input_sha256"] != preview["packet_sha256"]
            or initial["journal_sha256"] != sha(initial_journal)
        ):
            raise ValueError("earlier independent verdict differs from the original release")
    raw = (followup / "output/journal.jsonl").read_bytes()
    command = confirmation_command(repo, head, profile.review_verification_command)
    checked = transport.reviewer_journal(
        raw, input_cap=None, output_cap=None, allowed_commands=[command]
    )
    require_verification(raw)
    verdict = cp.strict_json(checked["response"].encode())
    if (
        start["kind"] != stage.review_kind
        or start["packet_sha256"] != preview["packet_sha256"]
        or pin
        != dict(
            head=head,
            kind=f"{stage.review_kind}-confirmation",
            context_sha256=roles.a.digest(initial["context"]),
            packet_sha256=sha(followup / "packet.txt"),
            preview_sha256=sha(followup / "preview.json"),
            prior_rollout_sha256=sha(followup / "prior-rollout.jsonl"),
            exec_sha256=sha(followup / "exec.json"),
            profile_sha256=sha(profile_path),
            **extra_pin,
        )
        or checked["context"] != initial["context"]
        or verdict.get("verdict") != "PASS"
        or verdict.get("review_head") != head
    ):
        raise ValueError("exact same-context grammar correction PASS required")


def _interrupted_review(original: Path, journal: Path, preview: dict, start: dict) -> dict:
    """Recognize the exact pre-verification interruption with no completed verdict."""
    events = [cp.strict_json(line) for line in journal.read_bytes().splitlines()]
    if (
        [event["type"] for event in events] != ["thread.started", "turn.started"]
        or (original / "output/accepted-review.json").exists()
        or start["packet_sha256"] != preview["packet_sha256"]
        or type(events[0].get("thread_id")) is not str
    ):
        raise ValueError("expected the exact interrupted reference-frame review")
    return {"context": events[0]["thread_id"]}


def confirmation_command(repo: Path, head: str, base: str) -> str:
    """Pair the reviewed source head with the original offline verification suite."""
    prefix = f"cd {repo} && "
    if (
        not base.startswith(prefix)
        or len(head) != 40
        or any(ch not in "0123456789abcdef" for ch in head)
    ):
        raise ValueError("known source head and verification command required")
    return (
        f"{prefix}git rev-parse HEAD && git rev-parse {head} && "
        f"git diff --exit-code {head} HEAD -- src scripts tests configs pyproject.toml uv.lock && "
        + base.removeprefix(prefix)
    )


def _evaluate(repo: Path, root: Path, plan: dict, summary: dict, stage: Stage) -> None:
    rc = roles.load(repo / launch.TERRA_READERS_ROLES_PATH)
    config = roles.build.load(repo / rc.build_config)
    budget_spec = budget.load(repo / budget.CONFIG)
    integration = measured.load(repo / rc.integration_config)
    inputs = repo / integration.release_dir / "inputs.json"
    _assets, tokenizer, _options = measured._local_inputs(
        integration, SimpleNamespace(inputs_sha256=sha(inputs)), config, lambda: None
    )
    if stage.author_profiles:
        _evaluate_separate(repo, root, plan, summary, stage, config, budget_spec, tokenizer)
        return
    for index, captured in enumerate(plan["author"]):
        slot = f"author-{index}"
        result = _execution(repo, root / slot, slot, captured, stage)
        record = dict(index=index, **_receipt(result))
        summary["author_attempts"].append(record)
        gate = "schema"
        try:
            pair = grammar.validate_grammars(result["answer"], distinct_layouts=True)
            gate = "structure"
            orders = check_structure(pair)
            if stage.table_legend:
                gate = "legend-forms"
                record["legend_forms"] = check_legend_forms(pair)
            if stage.symbolic_frames:
                gate = "symbolic-frames"
                record["symbolic_frames"] = check_symbolic_frames(pair)
            gate = "wording"
            final, spent, exclusions = _fields(pair, config)
            lexical = roles.disjointness(final, spent, exclusions)
            gate = "canonical-stress"
            stress = budget.check(budget_spec, index, config, pair, tokenizer, lambda: None)
        except (ValueError, TypeError, KeyError):
            record.update(status="mechanically-ineligible", gate=gate)
            publish(root / f"{slot}-outcome.json", record)
            continue
        record.update(status="selected", lexical=lexical, stress=stress, record_field_orders=orders)
        publish(root / f"{slot}-outcome.json", record)
        break
    else:
        summary["status"] = "author-preselection-stop"
        return
    _audit_pair(
        repo,
        root,
        summary,
        stage,
        pair,
        spent,
        [f"author-{i}" for i in range(len(summary["author_attempts"]))],
        {"selected_index": index},
    )


def _evaluate_separate(
    repo: Path, root: Path, plan: dict, summary: dict, stage: Stage, config, budget_spec, tokenizer
) -> None:
    pair, slots, selected, authors = [], [], {}, set()
    for layout_index, (name, profile) in enumerate(stage.author_profiles):
        layout = ("bindings-first", "bindings-last")[layout_index]
        for index, captured in enumerate(plan["author"][name]):
            slot = f"{name}-{index}"
            result = _execution(repo, root / slot, slot, captured, stage, profile=profile)
            if result["context"] in authors:
                raise ValueError("author reused another role context")
            authors.add(result["context"])
            slots.append(slot)
            attempt = dict(slot=slot, index=index, **_receipt(result))
            summary["author_attempts"].append(attempt)
            try:
                [authored] = grammar.validate_grammars(
                    result["answer"],
                    distinct_layouts=True,
                    assigned_layout=layout,
                )
                fields = [
                    field for _, field, _, _ in Formatter().parse(authored["record"]) if field
                ]
                if fields.index("revision") != layout_index:
                    raise ValueError("individual record order differs from the assignment")
                forms = _legend_form(authored)
                check_symbolic_frames([authored])
                markers = ("[]", "<>")[layout_index]
                forbidden = set("[]") if layout_index else set()
                if any(
                    set(markers) - set(authored[kind]) or forbidden & set(authored[kind])
                    for kind in ("record", "binding")
                ):
                    raise ValueError("individual frame family differs from the assignment")
                stress = budget.check(
                    budget_spec, index, config, [authored], tokenizer, lambda: None
                )
            except (ValueError, TypeError, KeyError):
                attempt["status"] = "mechanically-ineligible"
                publish(root / f"{slot}-outcome.json", attempt)
                continue
            attempt.update(status="selected", stress=stress, legend_forms=forms)
            publish(root / f"{slot}-outcome.json", attempt)
            selected[name] = slot
            pair.append(authored)
            break
        else:
            summary.update(status="author-preselection-stop", role=name)
            return
    try:
        grammar.validate_grammars({"grammars": pair}, distinct_layouts=True)
        check_structure(pair)
        summary["symbolic_frames"] = check_symbolic_frames(pair)
        final, spent, exclusions = _fields(pair, config)
        summary["lexical"] = roles.disjointness(final, spent, exclusions)
    except ValueError:
        summary.update(status="author-preselection-stop", role="pair")
        return
    _audit_pair(repo, root, summary, stage, pair, spent, slots, {"selected_slots": selected})


def _audit_pair(
    repo: Path,
    root: Path,
    summary: dict,
    stage: Stage,
    pair: list[dict],
    spent: list[str],
    slots: list[str],
    selection: dict,
) -> None:
    packet = grammar_audit_packet(pair, spent, stage)
    captured = _capture(
        repo, "custodian", packet, _role_session(repo, "grammar-auditor", stage), stage.profile
    )
    audited = _execution(repo, root / "grammar-auditor", "grammar-auditor", captured, stage)
    if audited["context"] in {
        cp.object_at(root / slot / "process.json")["context"] for slot in slots
    }:
        raise ValueError("grammar auditor reused an author context")
    counts = (
        reference_audit(audited["answer"], pair)
        if stage.reference_cases
        else audit_counts(audited["answer"])
    )
    passed = (
        counts["coherent"] == 2
        and counts["disjoint"] == len(PAIRS)
        and all(counts.get("reference_cases", {}).values())
    )
    summary.update(
        status="grammar-pass" if passed else "grammar-evidence-stop",
        grammar_sha256=roles.a.digest(pair),
        audit=dict(**_receipt(audited), **counts),
        **selection,
    )
