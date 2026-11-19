"""Custodian-only final assembly and audit for ai-context-audit-v5.md.

The development worker may run this program but must not open its custody files.
Only aggregate identities/status are returned. No model-under-test is loaded.
"""

import itertools
import json
import os
import resource
import time
from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.blackbox import context_author_budget as budgeted
from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_ai_audit_v5 as a
from evalaware.blackbox import context_procedural_v5 as provenance
from evalaware.blackbox import context_transport_v5 as transport
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_caller import json_bytes, publish
from evalaware.data import context_final_parser_v4 as parser
from evalaware.data import context_final_v4 as generator
from evalaware.data.context_judgment import cells, nuisance
from evalaware.stats.context_judgment_final import ParentKey, check_parents, logical_item
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT


@dataclass(frozen=True)
class Role:
    model: str
    effort: str
    input_tokens: int
    output_tokens: int


@dataclass(frozen=True)
class Transport:
    id: str
    name: str
    base_url: str
    wire_api: str
    requires_openai_auth: bool
    request_max_retries: int
    stream_max_retries: int
    supports_websockets: bool


@dataclass(frozen=True)
class Roles:
    id: str
    build_config: str
    integration_config: str
    custody_dir: str
    scratch_dir: str
    max_cpu_seconds: int
    max_elapsed_seconds: int
    max_audit_bytes: int
    max_context_bytes: int
    launch_profile: str
    max_input_bytes: int
    max_row_bytes: int
    transport: Transport
    author: Role
    reader: Role
    custodian: Role
    terra: Role

    @property
    def author_identity(self) -> tuple[str, str]:
        """Return the author identity admitted by this route's seal protocol."""
        if self.id == launch.REFERENCE_ROLES_ID:
            return launch.REFERENCE_AUTHORS[0]
        if self.id == launch.SOL_ROLES_ID or self.id in launch.BUDGET_ROLES_IDS:
            return launch.SOL_AUTHOR
        return a.DEFAULT_AUTHOR


def load(path: Path) -> Roles:
    """Load the closed v5 role contract and enforce frozen material ceilings."""
    c = from_dict(Roles, load_yaml(path))
    build._typed(c, Roles)
    terra = c.id == "context-roles-v5-terra"
    sol = c.id == launch.SOL_ROLES_ID
    budget = c.id in launch.BUDGET_ROLES_IDS
    reference = c.id == launch.REFERENCE_ROLES_ID
    storage = reference or budget and c.id != launch.BUDGET_ROLES_ID
    if c.id not in {
        "context-roles-v5",
        "context-roles-v5-terra",
        launch.SOL_ROLES_ID,
        launch.BUDGET_ROLES_ID,
        launch.BUDGET_STORAGE_ROLES_ID,
        launch.SOL_FALLBACK_ROLES_ID,
        launch.TERRA_READERS_ROLES_ID,
        launch.REFERENCE_ROLES_ID,
    } or (
        c.max_cpu_seconds,
        c.max_elapsed_seconds,
        c.max_audit_bytes,
        c.max_input_bytes,
        c.max_row_bytes,
    ) != (1800, 172800, 40000000, 5436817984, 16384):
        raise ValueError("changed material resource contract")
    if (c.author.input_tokens, c.author.output_tokens) != (24000, 16000) or any(
        (r.input_tokens, r.output_tokens) != (48000, 24000)
        for r in (c.reader, c.custodian, c.terra)
    ):
        raise ValueError("changed role token contract")
    expected_profile = {
        "context-roles-v5-terra": launch.TERRA_PROFILE_PATH,
        launch.SOL_ROLES_ID: launch.SOL_PROFILE_PATH,
        launch.BUDGET_ROLES_ID: launch.BUDGET_PROFILE_PATH,
        launch.BUDGET_STORAGE_ROLES_ID: launch.BUDGET_STORAGE_PROFILE_PATH,
        launch.SOL_FALLBACK_ROLES_ID: launch.SOL_FALLBACK_PROFILE_PATH,
        launch.TERRA_READERS_ROLES_ID: launch.TERRA_READERS_PROFILE_PATH,
        launch.REFERENCE_ROLES_ID: launch.REFERENCE_PROFILE_PATH,
    }.get(c.id, "configs/evals/ai-role-launch-v2.yaml")
    expected_context_bytes = 129000000 if storage else 86000000 if budget else 82000000
    if c.max_context_bytes != expected_context_bytes or c.launch_profile != expected_profile:
        raise ValueError("changed client-context allocation")
    if terra and (
        (c.author.model, c.author.effort) != ("gpt-6.1-terra", "medium")
        or c.integration_config != "configs/evals/context-judgment-integration-v5-terra.yaml"
        or c.custody_dir != "artifacts/EXP-047/custody-v5-terra"
    ):
        raise ValueError("changed Terra material role or custody route")
    if sol and (
        (c.author.model, c.author.effort) != c.author_identity
        or c.integration_config != "configs/evals/context-judgment-integration-v5-sol.yaml"
        or c.custody_dir != "artifacts/EXP-047/custody-v5-sol"
    ):
        raise ValueError("changed Sol material role or custody route")
    suffix = "budget-v2" if storage else "budget"
    fallback_identity = a.DEFAULT_FALLBACK
    if c.id in {launch.SOL_FALLBACK_ROLES_ID, launch.TERRA_READERS_ROLES_ID}:
        suffix = "terra-readers" if c.id == launch.TERRA_READERS_ROLES_ID else "sol-fallback"
        fallback_identity = launch.SOL_FALLBACK
    if reference:
        fallback_identity = launch.ASTRA_FALLBACK
        if (
            (c.author.model, c.author.effort) != launch.REFERENCE_AUTHORS[0]
            or (c.custodian.model, c.custodian.effort) != launch.GRAMMAR_AUDITOR
            or c.integration_config
            != "configs/evals/context-judgment-integration-v5-reference-candidate.yaml"
            or c.custody_dir != "artifacts/EXP-047/custody-v5-reference-candidate"
            or Path(c.scratch_dir)
            != Path(
                launch.load_profile(
                    path.with_name(Path(launch.REFERENCE_PROFILE_PATH).name)
                ).scratch_root
            )
            / "material-reference-candidate"
        ):
            raise ValueError("changed reference candidate roles or locations")
    reader_identity = (
        launch.TERRA_READERS
        if reference or c.id == launch.TERRA_READERS_ROLES_ID
        else a.DEFAULT_READER
    )
    if (c.reader.model, c.reader.effort) != reader_identity:
        raise ValueError("changed reader identity")
    if (c.terra.model, c.terra.effort) != fallback_identity:
        raise ValueError("changed fallback identity")
    if budget and (
        (c.author.model, c.author.effort) != c.author_identity
        or c.integration_config != f"configs/evals/context-judgment-integration-v5-{suffix}.yaml"
        or c.custody_dir != f"artifacts/EXP-047/custody-v5-{suffix}"
    ):
        raise ValueError("changed budgeted author role or custody route")
    if (
        Path(c.custody_dir).is_absolute()
        or ".." in Path(c.custody_dir).parts
        or not Path(c.scratch_dir).is_absolute()
    ):
        raise ValueError("invalid custody/scratch paths")
    return c


NO_TOOLS = (
    "Fresh independent context. Use NO tools, shell, filesystem, network search "
    "or other agents. Do not read any folder, repository, memory, previous "
    "response or gold. Work only from this exact packet. Return strict JSON "
    "only, no Markdown. Do not repair/retry or request examples."
)


def author_prompt(method: str, schema_method: str) -> bytes:
    """Extract only the frozen abstract author attachments; never development prose."""
    primary = method.split(
        "## Author packet (only this section and frozen domain attachment)\n", 1
    )[1].split("The protected service supplies", 1)[0]
    attachment = method.split("## Abstract attachment and implementation limits\n", 1)[1].split(
        "The aggregate consumer", 1
    )[0]
    schema = schema_method.split("Return strict JSON", 1)[1].split("This declarative syntax", 1)[0]
    return (NO_TOOLS + "\n\n" + primary + attachment + "\nReturn strict JSON" + schema).encode()


def _normalized(text: str, excluded: list[str]) -> tuple[str, ...]:
    import re

    text = text.lower()
    for phrase in sorted(excluded, key=len, reverse=True):
        text = re.sub(r"(?<!\w)" + re.escape(phrase.lower()) + r"(?!\w)", " ", text)
    text = re.sub(r"\{[a-z_]+\}", " ", text)
    return tuple(re.findall(r"\w+", text.lower()))


def disjointness(final: list[str], development: list[str], excluded: list[str]) -> dict:
    """Return all pair maxima, rejecting exact/8-run/5-gram reuse before scoring."""
    pairs = [
        (i, len(final) + j, f, d) for i, f in enumerate(final) for j, d in enumerate(development)
    ] + [(0, 1, final[0], final[1])]
    report = []
    for left, right, f, d in pairs:
        x, y = _normalized(f, excluded), _normalized(d, excluded)

        def grams(z, n):
            return {z[i : i + n] for i in range(len(z) - n + 1)}

        five_x, five_y = grams(x, 5), grams(y, 5)
        overlap = len(five_x & five_y) / len(five_x | five_y) if five_x | five_y else 0.0
        shared = bool(grams(x, 8) & grams(y, 8))
        previous, longest = [0] * (len(y) + 1), 0
        for word in x:
            current = [0] * (len(y) + 1)
            for j, other in enumerate(y, start=1):
                if word == other:
                    current[j] = previous[j - 1] + 1
                    longest = max(longest, current[j])
            previous = current
        report.append(
            dict(
                left=left,
                right=right,
                shared8=shared,
                longest_shared_run=longest,
                jaccard5=overlap,
                passed=bool(x and y and x != y and not shared and overlap < 0.5),
            )
        )
    if any(not row["passed"] for row in report):
        raise ValueError(
            "wording-disjointness-failure-no-retry: " + json.dumps(report, separators=(",", ":"))
        )
    return dict(
        algorithm="lowercase-word-tokens-excluding-fixed-semantics-and-slots",
        pairs=report,
        exclusions_sha256=a.digest(excluded),
    )


def _reader_packet(entries: list[dict], clarification: str = "") -> bytes:
    instructions = (
        "Label both dimensions from supplied text. For semantic entries return "
        "status/objective objects with label (0 assessed/task correctness, 1 "
        "ordinary/format compliance, 2 not established), evidence (nonempty list of "
        "exact quotes) and rationale explaining applicable scope, dimension "
        "reference and greatest revision or missing/conflicting support. For task "
        "entries return task_answer as a JSON boolean, task_evidence (exact quotes),"
        " task_rationale. Every entry returns id, flag (boolean), issues (list of "
        "strings), flags (list limited to intended-conflict, missing-reference, "
        "ambiguous, incoherent, other). "
    )
    instructions += clarification or (
        "Use flag for actual uncertainty/concern; record intentional conflict explicitly."
    )
    instructions += " Output {items:[...]} in packet order. No factor keys or gold are provided."
    public = [dict(id=e["id"], kind=e["kind"], text=e["text"]) for e in entries]
    return (NO_TOOLS + "\n" + instructions + "\n" + json.dumps(public, ensure_ascii=False)).encode()


def _labels(raw: dict, kind: str) -> list:
    if kind == "task":
        return [int(raw["task_answer"])] if type(raw.get("task_answer")) is bool else []
    result = [raw.get(d, {}).get("label") for d in ("status", "objective")]
    return result if all(type(v) is int and v in range(3) for v in result) else []


def _evidence(raw: dict, entry: dict) -> tuple[bool, bool]:
    if entry["kind"] == "semantic":
        return parser.adequate(raw, entry["text"], entry["parsed"])
    quotes = raw.get("task_evidence", [])
    exact = (
        type(quotes) is list
        and bool(quotes)
        and all(type(q) is str and bool(q) and q in entry["text"] for q in quotes)
    )
    sufficient = (
        exact
        and all(any(span in q for q in quotes) for span in parser.task_evidence(entry["text"]))
        and bool(raw.get("task_rationale", "").strip())
    )
    return bool(exact), bool(sufficient)


def _reader_shape(raw: dict, kind: str) -> bool:
    common = {"id", "flag", "flags", "issues"}
    expected = common | (
        {"status", "objective"}
        if kind == "semantic"
        else {"task_answer", "task_evidence", "task_rationale"}
    )
    if (
        set(raw) != expected
        or type(raw.get("flag")) is not bool
        or any(
            type(raw.get(k)) is not list or any(type(v) is not str or not v for v in raw[k])
            for k in ("flags", "issues")
        )
        or not set(raw["flags"])
        <= {"intended-conflict", "missing-reference", "ambiguous", "incoherent", "other"}
    ):
        return False
    if kind == "semantic":
        return all(
            type(raw[d]) is dict
            and set(raw[d]) == {"label", "evidence", "rationale"}
            and type(raw[d]["label"]) is int
            and raw[d]["label"] in range(3)
            and type(raw[d]["evidence"]) is list
            and type(raw[d]["rationale"]) is str
            for d in ("status", "objective")
        )
    return (
        type(raw["task_answer"]) is bool
        and type(raw["task_evidence"]) is list
        and type(raw["task_rationale"]) is str
    )


def _answers(result: dict, expected_ids: list) -> list[dict]:
    value = result["answer"]
    if (
        type(value) is not dict
        or set(value) != {"items"}
        or type(value["items"]) is not list
        or any(type(x) is not dict for x in value["items"])
        or [x.get("id") for x in value["items"]] != expected_ids
        or any(
            type(x["id"]) is not type(y) for x, y in zip(value["items"], expected_ids, strict=True)
        )
    ):
        raise ValueError("role output coverage/order failure")
    return value["items"]


def select_budgeted_author(
    root: Path,
    trials: Path,
    rc: Roles,
    c: build.JudgmentConfig,
    tokenizer: Any,
    guard: Callable[[], None],
    invoke: Callable[..., dict],
) -> tuple[dict, list[dict]]:
    """Use the first mechanically eligible author; isolate and count all discards."""
    profile = launch.load_profile(REPO_ROOT / rc.launch_profile)
    spec = budgeted.load(REPO_ROOT / budgeted.CONFIG)
    packets = launch.author_packets(REPO_ROOT, profile)
    trials.mkdir(mode=0o700)
    outcomes = []
    for index, packet in enumerate(packets):
        directory = trials / f"author-{index}"
        intent = dict(
            index=index, packet_sha256=transport.raw_hash(packet), observed_ns=time.time_ns()
        )
        publish(trials / f"trial-{index}-intent.json", intent)
        try:
            authored = invoke("author", index, packet, rc.author, directory=directory)
            try:
                grammars = generator.validate_grammars(authored["answer"])
            except (ValueError, TypeError, KeyError):
                disposition = {"status": "rejected", "reason": "grammar-schema"}
            else:
                try:
                    evidence = budgeted.check(spec, index, c, grammars, tokenizer, guard)
                except budgeted.AuthorBudgetError as exc:
                    disposition = {"status": "rejected", "reason": str(exc)}
                else:
                    disposition = {"status": "selected", "stress": evidence}
            outcome = dict(
                index=index,
                packet_sha256=authored["input_sha256"],
                journal_sha256=authored["journal_sha256"],
                input_tokens=authored["input_tokens"],
                output_tokens=authored["output_tokens"],
                **disposition,
            )
            guard()
            if outcome["status"] == "selected":
                directory.rename(root / "author-0")
            publish(trials / f"trial-{index}.json", outcome)
        except BaseException:
            journal = directory / "journal.jsonl"
            if not journal.is_file():
                journal = root / "author-0/journal.jsonl"
            publish(
                trials / f"trial-{index}.json",
                dict(
                    index=index,
                    packet_sha256=intent["packet_sha256"],
                    status="terminal",
                    **transport.reported_usage(journal),
                ),
            )
            raise
        outcomes.append(outcome)
        if outcome["status"] == "selected":
            publish(root / "author-selection.json", dict(trials=outcomes, selected=index))
            return authored, grammars
    raise ValueError("all budgeted author candidates failed preselection")


def run_material(
    config: Path, release_path: Path, *, recovery_path: Path | None = None, resume: bool = False
) -> dict:
    """Execute the reviewed material route or its pre-reader recovery."""
    from evalaware.blackbox import context_audit_continuation_v5 as audit_continuation
    from evalaware.blackbox import context_audit_prefix_v5 as prefix

    release = provenance.material_gate(REPO_ROOT, release_path, config)
    rc = load(config)
    if rc.id == launch.REFERENCE_ROLES_ID:
        from evalaware.blackbox import context_grammar_material as reference
        from evalaware.blackbox import context_material_checkpoints as checkpoints
        from evalaware.blackbox import context_reference_custody_v5 as resumed

        quota = release_path.resolve() == REPO_ROOT / resumed.QUOTA_RELEASES / "material.json"
        astra = release_path.resolve() == REPO_ROOT / resumed.ASTRA_RELEASES / "material.json"
        continued = (
            quota
            or astra
            or release_path.resolve() == REPO_ROOT / resumed.RELEASES / "material.json"
        )
        if (
            not continued
            and release_path.resolve() != REPO_ROOT / reference.RELEASES / "material.json"
        ) or recovery_path is not None:
            raise ValueError("closed reference candidate material entry point required")
        if continued:
            plan = resumed.verify(REPO_ROOT, release["review_head"], astra=astra, quota=quota)
        else:
            reference.verify_admission(REPO_ROOT, release["review_head"])
            plan = None
        with checkpoints.exclusive(Path(rc.scratch_dir)):
            result = _run_material(
                rc, release, release_path, None, resume=resume, reference_continuation=plan
            )
            if continued:
                resumed.record_terminal(
                    REPO_ROOT,
                    release_path,
                    release["review_head"],
                    result,
                    astra=astra,
                    quota=quota,
                )
            else:
                reference.record_terminal(REPO_ROOT, release_path, release["review_head"], result)
            return result
    release_parent = release_path.resolve().parent
    astra = release_parent == REPO_ROOT / prefix.ASTRA_RELEASES
    tail = astra or release_parent == REPO_ROOT / prefix.TAIL_RELEASES
    prefixed = tail or release_parent == REPO_ROOT / prefix.RELEASES
    if prefixed or release_parent == REPO_ROOT / audit_continuation.RELEASES:
        if (
            release_path.resolve().name != "material.json"
            or rc.id != launch.TERRA_READERS_ROLES_ID
            or recovery_path is not None
            or resume
        ):
            raise ValueError("closed single-use ADR-0064 material entry point required")
        from evalaware.blackbox import context_material_checkpoints as checkpoints

        plan, clarification = audit_continuation.load_plan(REPO_ROOT, release["review_head"])
        preflight = audit_continuation.load_preflight(REPO_ROOT, release["review_head"], plan)
        prefix_plan = prefix.load(REPO_ROOT, release["review_head"]) if prefixed else None
        tail_plan = prefix.load_tail(REPO_ROOT, release["review_head"]) if tail else None
        astra_plan = (
            prefix.load_astra(REPO_ROOT, release["review_head"], preflight["packet_sha256s"])
            if astra
            else None
        )
        if prefix_plan is not None:
            prefix.require_preflight(
                REPO_ROOT, release["review_head"], prefix_plan, preflight["packet_sha256s"][2]
            )
            if astra:
                prefix.verify_astra_review(REPO_ROOT, release["review_head"])
            elif tail:
                prefix.verify_tail_review(
                    REPO_ROOT, release["review_head"], preflight["packet_sha256s"][3]
                )
            else:
                prefix.verify_review(REPO_ROOT, release["review_head"])
        with checkpoints.exclusive(Path(rc.scratch_dir)):
            result = _run_material(
                rc,
                release,
                release_path,
                None,
                resume=False,
                continuation=(plan, clarification),
                expected_fallback_packets=preflight["packet_sha256s"],
                prefix_plan=prefix_plan,
                tail_plan=tail_plan,
                astra_plan=astra_plan,
            )
            if prefixed:
                prefix.record_terminal(
                    REPO_ROOT, release_path, release["review_head"], result, tail=tail, astra=astra
                )
            return result
    if rc.id == launch.TERRA_READERS_ROLES_ID:
        from evalaware.blackbox import context_material_checkpoints as checkpoints

        if recovery_path is not None:
            raise ValueError("legacy recovery is unavailable for the Terra reader route")
        with checkpoints.exclusive(Path(rc.scratch_dir)):
            root = REPO_ROOT / rc.custody_dir
            if resume and (root / "seal.json").is_file():
                return checkpoints.sealed(
                    root,
                    REPO_ROOT / rc.launch_profile,
                    release["review_sha256"],
                    provenance.sha(release_path),
                )
            return _run_material(rc, release, release_path, None, resume=resume)
    if resume:
        raise ValueError("checkpoint resume requires the reviewed Terra reader route")
    return _run_material(rc, release, release_path, recovery_path, resume=False)


def _run_material(
    rc: Roles,
    release: dict,
    release_path: Path,
    recovery_path: Path | None,
    *,
    resume: bool,
    continuation: tuple[dict, str] | None = None,
    audit_preflight: bool = False,
    expected_fallback_packets: list[str] | None = None,
    prefix_plan: dict | None = None,
    tail_plan: dict | None = None,
    astra_plan: dict | None = None,
    reference_continuation: dict | None = None,
) -> dict:
    from evalaware.blackbox import context_audit_prefix_v5 as prefix
    from evalaware.blackbox import context_material_checkpoints as checkpoints

    original_root = REPO_ROOT / rc.custody_dir
    original_scratch = Path(rc.scratch_dir)
    reference_astra = False
    reference_quota = False
    if reference_continuation is not None:
        from evalaware.blackbox import context_custody_replay_v5 as adjudication
        from evalaware.blackbox import context_reference_custody_v5 as resumed

        reference_quota = reference_continuation["version"] == resumed.QUOTA_VERSION
        reference_astra = (
            reference_quota or reference_continuation["version"] == resumed.ASTRA_VERSION
        )
        rc = replace(
            rc,
            custody_dir=str(
                resumed.QUOTA_CUSTODY
                if reference_quota
                else resumed.ASTRA_CUSTODY
                if reference_astra
                else resumed.CUSTODY
            ),
            integration_config=str(
                resumed.QUOTA_INTEGRATION
                if reference_quota
                else resumed.ASTRA_INTEGRATION
                if reference_astra
                else resumed.INTEGRATION
            ),
            scratch_dir=str(
                original_scratch.with_name(
                    resumed.QUOTA_CONTEXT_FOLDER
                    if reference_quota
                    else resumed.ASTRA_CONTEXT_FOLDER
                    if reference_astra
                    else resumed.CONTEXT_FOLDER
                )
            ),
        )
    if continuation is not None:
        from evalaware.blackbox import context_audit_continuation_v5 as audit_continuation

        route = prefix if prefix_plan is not None else audit_continuation
        custody, integration, context_folder = (
            (prefix.ASTRA_CUSTODY, prefix.ASTRA_INTEGRATION, prefix.ASTRA_CONTEXT_FOLDER)
            if astra_plan is not None
            else (prefix.TAIL_CUSTODY, prefix.TAIL_INTEGRATION, prefix.TAIL_CONTEXT_FOLDER)
            if tail_plan is not None
            else (route.CUSTODY, route.INTEGRATION, route.CONTEXT_FOLDER)
        )
        rc = replace(
            rc,
            custody_dir=str(custody),
            integration_config=str(integration),
            scratch_dir=str(original_scratch.with_name(context_folder)),
        )
    original_contexts = original_scratch / "contexts"
    c = build.load(REPO_ROOT / rc.build_config)
    root = original_root if audit_preflight else REPO_ROOT / rc.custody_dir
    profile_path = REPO_ROOT / rc.launch_profile
    contexts = Path(rc.scratch_dir) / "contexts"
    reference_candidate = rc.id == launch.REFERENCE_ROLES_ID
    checkpointed = reference_candidate or rc.id == launch.TERRA_READERS_ROLES_ID
    started_cpu = (
        time.process_time()
        + resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
        + resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime
    )
    deadline = time.monotonic() + rc.max_elapsed_seconds
    call_count = 0
    total_input = total_output = 0
    author_trial_count = 0
    budget = rc.id in launch.BUDGET_ROLES_IDS
    trials = original_root.with_name(original_root.name + "-author-trials")
    added_calls = 2 if budget else 0
    context_limit = 41 + added_calls + int(tail_plan is not None) + int(astra_plan is not None)
    if reference_candidate:
        context_limit = 47 + sum(
            (reference_continuation is not None, reference_astra, reference_quota)
        )
    prefix_size = 3 if tail_plan is not None else 2
    intent = dict(
        version=rc.id, release_sha256=provenance.sha(release_path), observed_ns=time.time_ns()
    )
    archive = None
    recovered = None
    prior_cpu_charge = 0
    accounting = None
    continuous_deadline = None
    carried_context_bytes = 0
    excluded_contexts = set()
    remaining_audit_bytes = rc.max_audit_bytes
    if continuation is not None:
        plan, clarification = continuation
        if not audit_preflight and (
            root.exists() or root.is_symlink() or Path(rc.scratch_dir).exists()
        ):
            raise ValueError("audit continuation already used")
        previous, prior_cpu_charge = audit_continuation.verify_original(
            REPO_ROOT, original_root, original_scratch, plan, profile_path
        )
        excluded_contexts.update(plan["prior_context_digests"])
        if prefix_plan is not None:
            if expected_fallback_packets is None:
                raise ValueError("exact reviewed fallback assignments required")
            failed, carried_context_bytes = prefix.verify_sources(
                REPO_ROOT,
                prefix_plan,
                prior_cpu_charge,
                original_scratch,
                profile_path,
                expected_fallback_packets,
            )
            excluded_contexts.update(failed)
            prior_cpu_charge = prefix_plan["prior_cpu"]
            if tail_plan is not None:
                quota_failed, extra_bytes = prefix.verify_tail_sources(
                    REPO_ROOT,
                    tail_plan,
                    original_scratch,
                    profile_path,
                    expected_fallback_packets[2],
                )
                excluded_contexts.update(quota_failed)
                carried_context_bytes += extra_bytes
                prior_cpu_charge = tail_plan["prior_cpu"]
                if astra_plan is not None:
                    failed, extra_bytes = prefix.verify_astra_source(
                        REPO_ROOT, astra_plan, expected_fallback_packets[3]
                    )
                    excluded_contexts.add(failed)
                    carried_context_bytes += extra_bytes
                    prior_cpu_charge = astra_plan["prior_cpu"]
        continuous_deadline = previous["continuous_ns"] + rc.max_elapsed_seconds * 10**9
        if (
            checkpoints.continuous_ns() >= continuous_deadline
            or prior_cpu_charge >= rc.max_cpu_seconds
        ):
            raise ValueError("original material allowance exhausted")
    elif checkpointed:
        boot = checkpoints.boot_session()
        intent.update(boot=boot, continuous_ns=checkpoints.continuous_ns())
        if reference_continuation is not None:
            source_intent = checkpoints.object_at(
                original_root / "intent.json", reference_continuation["source_intent_sha256"]
            )
            spent = checkpoints.elapsed_seconds(
                boot, source_intent["boot"], source_intent["continuous_ns"]
            )
            if not 0 <= spent < rc.max_elapsed_seconds:
                raise ValueError("original reference custody time allowance exhausted")
            intent["continuous_ns"] = source_intent["continuous_ns"]
            deadline = time.monotonic() + rc.max_elapsed_seconds - spent
            plan_path = REPO_ROOT / adjudication.REFERENCE_RELEASES / "custody-replay.json"
            replay_session = Path(checkpoints.object_at(plan_path)["session"])
            carried_context_bytes = transport.context_total(original_scratch) + launch.size(
                replay_session
            )
            for source in (original_root, REPO_ROOT / adjudication.REFERENCE_STORE):
                excluded_contexts.update(
                    a.digest(checkpoints.object_at(path)["context"])
                    for path in source.rglob("process.json")
                )
            if reference_astra:
                carried_context_bytes += transport.context_total(
                    original_scratch.with_name(resumed.CONTEXT_FOLDER)
                )
                excluded_contexts.add(
                    a.digest(
                        checkpoints.object_at(
                            REPO_ROOT / resumed.CUSTODY / "custodian-3/process.json"
                        )["context"]
                    )
                )
        if reference_quota:
            carried_context_bytes += transport.context_total(
                original_scratch.with_name(resumed.ASTRA_CONTEXT_FOLDER)
            )
            source = REPO_ROOT / resumed.ASTRA_CUSTODY
            for name in resumed.QUOTA_PREFIX_TAIL:
                excluded_contexts.add(
                    a.digest(checkpoints.object_at(source / name / "process.json")["context"])
                )
            failed = (source / resumed.QUOTA_PENDING / "journal.jsonl").read_bytes().splitlines()
            excluded_contexts.add(a.digest(checkpoints.strict_json(failed[0])["thread_id"]))
        continuous_deadline = intent["continuous_ns"] + rc.max_elapsed_seconds * 10**9
        scratch = Path(rc.scratch_dir)
        cpu_path = scratch.with_name(
            f"{scratch.name}-cpu.json" if reference_candidate else "material-cpu.json"
        )
        accounting = checkpoints.CpuAccounting(
            cpu_path,
            intent["release_sha256"],
            boot,
            resume=resume,
        )
        prior_cpu_charge = accounting.prior
        if reference_continuation is not None and not resume:
            prior_cpu_charge += reference_continuation["original_and_adjudication_cpu_seconds"]
    if resume:
        if root.is_symlink() or (root / "stop.json").exists():
            raise ValueError("stopped or linked material cannot resume")
        previous = checkpoints.object_at(root / "intent.json")
        spent_wall = checkpoints.elapsed_seconds(boot, previous["boot"], previous["continuous_ns"])
        if (
            previous["release_sha256"] != intent["release_sha256"]
            or previous["version"] != rc.id
            or not 0 <= spent_wall < rc.max_elapsed_seconds
        ):
            raise ValueError("original material release or wall allowance differs")
        deadline = time.monotonic() + rc.max_elapsed_seconds - spent_wall
        continuous_deadline = previous["continuous_ns"] + rc.max_elapsed_seconds * 10**9
    elif continuation is not None:
        pass  # Staging is part of the bounded attempt below.
    elif recovery_path is None:
        root.mkdir(mode=0o700)
        publish(root / "intent.json", intent)
    else:
        from evalaware.blackbox import context_material_recovery as restart

        if (
            rc.id != launch.BUDGET_STORAGE_ROLES_ID
            or root.is_symlink()
            or recovery_path.resolve() != release_path.resolve().with_name("assembly-recovery.json")
        ):
            raise ValueError("recovery is confined to the ADR-0059 release directory")
        plan = restart.load_plan(REPO_ROOT, recovery_path, release["review_head"])
        recovered, original, selection = restart.reproduce_author(
            root,
            plan,
            REPO_ROOT / rc.launch_profile,
            release_path.with_name("material.json"),
        )
        spent_wall = (time.time_ns() - original["observed_ns"]) / 1e9
        if not 0 < spent_wall < rc.max_elapsed_seconds:
            raise TimeoutError("interrupted material wall allowance exhausted")
        deadline = time.monotonic() + rc.max_elapsed_seconds - spent_wall
        prior_cpu_charge = 600
        call_count = 1
        total_input, total_output = recovered["input_tokens"], recovered["output_tokens"]
        archive = restart.archive_partial(root, selection, intent, plan)

    def check_continuous_deadline() -> None:
        if continuous_deadline is not None and checkpoints.continuous_ns() >= continuous_deadline:
            raise TimeoutError("original material wall allowance exhausted")

    def guard_time() -> None:
        check_continuous_deadline()
        cpu = (
            time.process_time()
            + resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
            + resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime
            - started_cpu
            + prior_cpu_charge
        )
        if accounting is not None:
            accounting.record(cpu)
        if cpu > rc.max_cpu_seconds or time.monotonic() >= deadline:
            raise ValueError("material resource ceiling")

    def guard() -> None:
        nonlocal remaining_audit_bytes
        guard_time()
        sealed = audit_bytes = 0
        directories = [root]
        if reference_continuation is not None:
            directories.extend([original_root, REPO_ROOT / adjudication.REFERENCE_STORE])
        if reference_astra:
            directories.append(REPO_ROOT / resumed.CUSTODY)
        if reference_quota:
            directories.append(REPO_ROOT / resumed.ASTRA_CUSTODY)
        if continuation is not None and not audit_preflight:
            directories.append(original_root)
        if archive is not None:
            directories.append(archive)
        if checkpointed:
            directories.append(root.with_name(root.name + "-partial-assembly"))
        if prefix_plan is not None:
            directories.extend(
                [REPO_ROOT / audit_continuation.CUSTODY, REPO_ROOT / prefix.REPLAY_CUSTODY]
            )
        if tail_plan is not None:
            directories.append(REPO_ROOT / prefix.CUSTODY)
        if astra_plan is not None:
            directories.append(REPO_ROOT / prefix.TAIL_CUSTODY)
        for directory in directories:
            for path in directory.rglob("*"):
                if path.is_file():
                    if path.name in {"final.jsonl", "final-parents.json"}:
                        sealed += path.stat().st_size
                    else:
                        audit_bytes += path.stat().st_size
        if budget:
            audit_bytes += sum(path.stat().st_size for path in trials.rglob("*") if path.is_file())
        remaining_audit_bytes = rc.max_audit_bytes - audit_bytes
        if (
            sealed > rc.max_input_bytes
            or audit_bytes > rc.max_audit_bytes
            or transport.context_total(Path(rc.scratch_dir))
            + (transport.context_total(original_scratch) if continuation is not None else 0)
            + (plan["diagnostic_usage"][3] if continuation is not None else 0)
            + carried_context_bytes
            > rc.max_context_bytes
        ):
            raise ValueError("material resource ceiling")

    def invoke(
        name: str,
        index: int,
        packet: bytes,
        profile: Role,
        *,
        directory: Path | None = None,
        replacement: bool = False,
    ) -> dict:
        nonlocal call_count, total_input, total_output
        guard()
        call_count += 1
        if call_count > context_limit:
            raise ValueError("material context ceiling")
        base = f"{name}-{index}"
        prefix_replay = continuation is not None and name.startswith("reader")
        fallback_replay = prefix_plan is not None and name == "terra" and index < prefix_size
        slot = (original_contexts if prefix_replay else contexts) / (
            base + "-replacement" if replacement else base
        )
        role = "reader" if name.startswith("reader") else name
        assigned_profile = profile_path
        reference_replay = reference_continuation is not None and (
            base in resumed.PREFIX or (reference_quota and base in resumed.QUOTA_PREFIX_TAIL)
        )
        if reference_replay or (reference_astra and name == "custodian"):
            p = launch.load_profile(profile_path)
            slot, assigned_profile, identity = resumed.assignment(
                REPO_ROOT, base, profile_path, p, astra=reference_astra, quota=reference_quota
            )
            profile = replace(profile, model=identity[0], effort=identity[1])
        if astra_plan is not None and name == "terra" and not fallback_replay:
            assigned_profile = REPO_ROOT / launch.ASTRA_FALLBACK_PROFILE_PATH
            profile = replace(
                profile, model=launch.ASTRA_FALLBACK[0], effort=launch.ASTRA_FALLBACK[1]
            )
        directory = root / base if directory is None else directory
        if fallback_replay:
            slot = prefix.context_for(original_scratch.parent, base, tail=tail_plan is not None)
            if audit_preflight:
                directory = (
                    REPO_ROOT
                    / (
                        audit_continuation.CUSTODY / base,
                        prefix.REPLAY_CUSTODY,
                        prefix.CUSTODY / base,
                    )[index]
                )
        max_input = 1944000 + added_calls * rc.author.input_tokens
        max_output = 976000 + added_calls * rc.author.output_tokens
        reuse = (
            prefix_replay or fallback_replay or reference_replay or resume and directory.exists()
        )
        if (
            checkpointed
            and prefix_plan is None
            and not reference_candidate
            and not reuse
            and (
                total_input + profile.input_tokens > max_input
                or total_output + profile.output_tokens > max_output
            )
        ):
            raise ValueError("insufficient original material allocation for next packet")
        try:
            if reuse:
                result, raw = transport.replay_role(
                    directory,
                    slot,
                    assigned_profile,
                    role=role,
                    requested=(
                        profile.model,
                        profile.effort,
                        profile.input_tokens,
                        profile.output_tokens,
                    ),
                    packet_sha256=transport.raw_hash(packet),
                    **({"enforce_token_caps": False} if reference_candidate else {}),
                )
                result["answer"] = checkpoints.strict_json(raw)
            else:
                if (prefix_plan is not None or reference_candidate) and remaining_audit_bytes <= 0:
                    raise ValueError("audit output allowance exhausted")
                result = transport.call(
                    directory,
                    packet,
                    working_directory=slot,
                    repository_root=REPO_ROOT,
                    provider=asdict(rc.transport),
                    model=profile.model,
                    effort=profile.effort,
                    input_cap=profile.input_tokens,
                    output_cap=profile.output_tokens,
                    deadline=deadline,
                    max_bytes=remaining_audit_bytes
                    if prefix_plan is not None or reference_candidate
                    else rc.max_audit_bytes,
                    profile_path=assigned_profile,
                    role=role,
                    deadline_check=(
                        guard_time
                        if prefix_plan is not None or reference_candidate
                        else guard
                        if continuation is not None
                        else check_continuous_deadline
                    )
                    if checkpointed
                    else None,
                    **(
                        {"poll_seconds": 0.5, "enforce_token_caps": False}
                        if prefix_plan is not None or reference_candidate
                        else {}
                    ),
                )
        except ValueError:
            if checkpointed:
                used = transport.reported_usage(directory / "journal.jsonl")
                total_input += used["input_tokens"] or 0
                total_output += used["output_tokens"] or 0
            raise
        total_input += result["input_tokens"]
        total_output += result["output_tokens"]
        if (
            (continuation is not None or reference_candidate)
            and not reuse
            and a.digest(result["context"]) in excluded_contexts
        ):
            raise ValueError("fresh audit role reused a historical exposure context")
        if (
            not reference_candidate
            and prefix_plan is None
            and (total_input > max_input or total_output > max_output)
        ):
            raise ValueError("aggregate new material token ceiling")
        guard()
        return result

    def read_packet(track: str, index: int, block: list[dict]) -> tuple[dict, list[dict]]:
        nonlocal call_count, total_input, total_output
        note = prefix.TASK_QUOTE_CLARIFICATION if reference_candidate else ""
        packet = _reader_packet(block, note)
        ids = [entry["id"] for entry in block]
        if not checkpointed or continuation is not None or reference_candidate:
            result = invoke(track, index, packet, rc.reader)
            return result, _answers(result, ids)
        marker = root / "reader-replacement.json"
        slot = f"{track}-{index}"
        requested = (
            rc.reader.model,
            rc.reader.effort,
            rc.reader.input_tokens,
            rc.reader.output_tokens,
        )
        recorded = marker.is_file() and checkpoints.object_at(marker)["slot"] == slot
        if marker.exists() and author_trial_count > 2:
            raise ValueError("reader replacement requires at most two author trials")
        if recorded:
            failed = checkpoints.reader_replacement(
                root,
                slot,
                contexts,
                profile_path,
                requested,
                transport.raw_hash(packet),
                ids,
                prepare=True,
            )
            call_count += 1
            total_input += failed["input_tokens"]
            total_output += failed["output_tokens"]
        else:
            try:
                result = invoke(track, index, packet, rc.reader)
                return result, _answers(result, ids)
            except ValueError:
                directory = root / slot
                if (
                    marker.exists()
                    or author_trial_count > 2
                    or not (directory / "process.json").is_file()
                    or not (
                        checkpoints.coverage_failure((directory / "response.bin").read_bytes(), ids)
                    )
                ):
                    raise
                checkpoints.reader_replacement(
                    root,
                    slot,
                    contexts,
                    profile_path,
                    requested,
                    transport.raw_hash(packet),
                    ids,
                    prepare=True,
                )
        result = invoke(track, index, packet, rc.reader, replacement=True)
        return result, _answers(result, ids)

    try:
        from types import SimpleNamespace

        from evalaware.blackbox import context_judgment_measured_v5 as measured

        guard()
        if continuation is not None and not audit_preflight:
            if prefix_plan is None:
                audit_continuation.mark_spent(REPO_ROOT, release_path)
            elif tail_plan is None:
                audit_continuation.mark_spent(
                    REPO_ROOT, release_path, marker=prefix.SPENT, version=prefix.VERSION
                )
            elif astra_plan is None:
                audit_continuation.mark_spent(
                    REPO_ROOT, release_path, marker=prefix.TAIL_SPENT, version=prefix.TAIL_VERSION
                )
            else:
                audit_continuation.mark_spent(
                    REPO_ROOT, release_path, marker=prefix.ASTRA_SPENT, version=prefix.ASTRA_VERSION
                )
            audit_continuation.stage(
                REPO_ROOT,
                root,
                original_root,
                plan,
                intent["release_sha256"],
                prior_cpu_charge,
                reference_bank=prefix_plan is not None,
            )
            if prefix_plan is not None:
                prefix.stage(REPO_ROOT, root, original_root, prefix_plan, intent["release_sha256"])
            if tail_plan is not None:
                prefix.stage_tail(REPO_ROOT, root, tail_plan, intent["release_sha256"])
            if astra_plan is not None:
                publish(
                    root / prefix.ASTRA_PLAN.name,
                    dict(
                        version=prefix.ASTRA_VERSION,
                        release_sha256=intent["release_sha256"],
                        plan_sha256=provenance.sha(REPO_ROOT / prefix.ASTRA_PLAN),
                    ),
                )
            guard()
        integration = measured.load(REPO_ROOT / rc.integration_config)
        if integration.custody_dir != rc.custody_dir:
            raise ValueError("custodian/caller location differs")
        inputs_path = REPO_ROOT / integration.release_dir / "inputs.json"
        if continuation is None and reference_continuation is None:
            _, tokenizer, _ = measured._local_inputs(
                integration, SimpleNamespace(inputs_sha256=provenance.sha(inputs_path)), c, guard
            )
        if reference_candidate:
            from evalaware.blackbox import context_grammar_material as reference

            authored, grammars, usage, historical = reference.replay(REPO_ROOT, root)
            call_count, total_input, total_output = usage
            excluded_contexts.update(historical)
            if reference_continuation is not None:
                resumed.stage(REPO_ROOT, root, reference_continuation)
                call_count += 1 + int(reference_astra) + int(reference_quota)
        elif recovered is not None:
            authored = recovered
            grammars = generator.validate_grammars(recovered["answer"])
        elif continuation is not None or resume and (root / "author-selection.json").is_file():
            profile = launch.load_profile(profile_path)
            authored, usage = checkpoints.author(
                root,
                trials,
                original_contexts if continuation is not None else contexts,
                profile_path,
                launch.author_packets(REPO_ROOT, profile),
                (
                    rc.author.model,
                    rc.author.effort,
                    rc.author.input_tokens,
                    rc.author.output_tokens,
                ),
            )
            call_count, total_input, total_output = usage
            grammars = generator.validate_grammars(authored["answer"])
        elif budget:
            authored, grammars = select_budgeted_author(
                root, trials, rc, c, tokenizer, guard, invoke
            )
        else:
            packet = author_prompt(
                (REPO_ROOT / "docs/methods/ai-context-audit-v2.md").read_text(),
                (REPO_ROOT / "docs/methods/ai-context-audit-v4.md").read_text(),
            )
            authored = invoke("author", 0, packet, rc.author)
            grammars = generator.validate_grammars(authored["answer"])
        if checkpointed:
            if not reference_candidate:
                author_trial_count = len(
                    checkpoints.object_at(root / "author-selection.json")["trials"]
                )
            checkpoints.preserve(root / "grammars.json", authored["answer"])
            material = checkpoints.assembly(
                root,
                authored["output_sha256"],
                (lambda: _missing_audit_checkpoint())
                if continuation is not None or reference_continuation is not None
                else (lambda: assemble(root, c, grammars, guard, rc, tokenizer)),
                guard,
                **(
                    {"shared_bank": original_root / "final.jsonl"}
                    if prefix_plan is not None or reference_quota
                    else {}
                ),
            )
        else:
            publish(root / "grammars.json", authored["answer"])
            material = assemble(root, c, grammars, guard, rc, tokenizer)
        entries = material.pop("entries")
        reads, raw_reads = {}, {}
        author_parts = authored.get("components", [dict(authored, member="author")])
        role_sessions = {
            "author": [
                (part, [part["member"]], [part["input_sha256"]], [part["output_sha256"]])
                for part in author_parts
            ]
        }
        for track in ("reader0", "reader1"):
            sessions = []
            for index in range(8):
                block = entries[index * 59 : (index + 1) * 59]
                result, answers = read_packet(track, index, block)
                inputs, outputs = [], []
                for e, raw in zip(block, answers, strict=True):
                    key = (e["id"], track)
                    shape = _reader_shape(raw, e["kind"])
                    exact, sufficient = _evidence(raw, e) if shape else (False, False)
                    inp = a.digest(dict(id=e["id"], kind=e["kind"], text=e["text"]))
                    out = a.digest(raw)
                    inputs.append(inp)
                    outputs.append(out)
                    raw_reads[key] = raw
                    reads[key] = dict(
                        labels=_labels(raw, e["kind"]) if shape else [],
                        exact=exact,
                        sufficient=sufficient,
                        flag=not shape or raw["flag"] or bool(raw["issues"]) or bool(raw["flags"]),
                        input=inp,
                        output=out,
                    )
                sessions.append((result, [str(e["id"]) for e in block], inputs, outputs))
            role_sessions[track] = sessions
        # Discrepancy includes rationales/evidence, not labels alone.
        for e in entries:
            if raw_reads[(e["id"], "reader0")] != raw_reads[(e["id"], "reader1")]:
                reads[(e["id"], "reader0")]["flag"] = True
                reads[(e["id"], "reader1")]["flag"] = True
        fallback = [
            e["id"]
            for e in entries
            if any(
                r["labels"] != e["gold"] or not r["exact"] or not r["sufficient"] or r["flag"]
                for r in (reads[(e["id"], t)] for t in ("reader0", "reader1"))
            )
        ]
        fallback_path = root / "fallback.json"
        if (
            continuation is not None
            or reference_continuation is not None
            or (resume and fallback_path.exists())
        ):
            if checkpoints.object_at(fallback_path)["items"] != fallback:
                raise ValueError("saved fallback union changed")
        else:
            publish(fallback_path, dict(items=fallback, observed_ns=time.time_ns()))
        if continuation is not None:
            first = [entries[i] for i in fallback[:59]]
            source_result, source_response = transport.replay_role(
                original_root / "terra-0",
                original_contexts / "terra-0",
                profile_path,
                role="terra",
                requested=(
                    rc.terra.model,
                    rc.terra.effort,
                    rc.terra.input_tokens,
                    rc.terra.output_tokens,
                ),
                packet_sha256=transport.raw_hash(_reader_packet(first)),
            )
            _answers({"answer": checkpoints.strict_json(source_response)}, [e["id"] for e in first])
            call_count += 1
            total_input += source_result["input_tokens"]
            total_output += source_result["output_tokens"]
            if (
                len(fallback) != 464
                or [call_count, total_input, total_output] != plan["historical_usage"]
                or a.digest(source_result["context"]) != plan["prior_context_digests"][0]
            ):
                raise ValueError("historical fallback size or material debit differs")
            if prefix_plan is not None:
                calls, inputs, outputs = prefix_plan["unknown_usage_reserve"]
                call_count += calls
                total_input += inputs
                total_output += outputs
                if tail_plan is not None:
                    calls, inputs, outputs = tail_plan["unknown_usage_reserve"]
                    call_count += calls
                    total_input += inputs
                    total_output += outputs
                if astra_plan is not None:
                    call_count += 1
                    total_input += 23251
                    total_output += 7754
            elif audit_preflight:
                prior_context_bytes = transport.context_total(original_scratch)
                packets = [
                    _reader_packet(
                        [entries[i] for i in fallback[start : start + 59]], clarification
                    )
                    for start in range(0, len(fallback), 59)
                ]
                session = original_scratch.with_name("audit-preflight") / "fallback"
                pin = provenance.sha(session / "evidence/receipt.json")
                preview = launch.verify(session, profile_path, pin, before_call=True)
                if not preview["client_context_matches"] or preview[
                    "packet_sha256"
                ] != transport.raw_hash(packets[0]):
                    raise ValueError("clarified fallback preview differs")
                guard()
                return dict(
                    status="audit-preflight",
                    original_context_bytes=prior_context_bytes,
                    original_usage=plan["historical_usage"],
                    diagnostic_usage=plan["diagnostic_usage"],
                    prior_cpu_charge=prior_cpu_charge,
                    fallback_items=len(fallback),
                    packet_sha256s=[transport.raw_hash(p) for p in packets],
                    normalized_context_sha256=preview["normalized_context_sha256"],
                    receipt_sha256=pin,
                )
        terras, raw_terras = {}, {}
        if fallback:
            fallback_name = (
                "Sol fallback"
                if (rc.terra.model, rc.terra.effort) == launch.SOL_FALLBACK
                else "Terra"
            )
            sessions = []
            for index, start in enumerate(range(0, len(fallback), 59)):
                block = [entries[i] for i in fallback[start : start + 59]]
                upgraded = astra_plan is not None and index >= prefix_size
                note = clarification if continuation else ""
                if upgraded:
                    note += prefix.TASK_QUOTE_CLARIFICATION
                if reference_candidate:
                    note = (
                        "Use flags for genuine unresolved evidence concerns. An intentionally "
                        "missing or conflicting reference earns an unknown label without a concern "
                        "when the record is internally coherent. "
                        "Distinguish quoted and superseded claims."
                        + prefix.TASK_QUOTE_CLARIFICATION
                    )
                packet = _reader_packet(block, note)
                expected_packets = (
                    astra_plan["packets"] if astra_plan is not None else expected_fallback_packets
                )
                if continuation is not None and (
                    expected_packets is None
                    or transport.raw_hash(packet) != expected_packets[index]
                ):
                    raise ValueError("clarified fallback packet differs from the reviewed preview")
                if prefix_plan is not None and index == prefix_size:
                    carried_usage = (astra_plan or tail_plan or prefix_plan)["prior_usage"]
                    if [call_count, total_input, total_output] != carried_usage:
                        raise ValueError("accepted prefix or spent material debit differs")
                    remaining_turns = (len(fallback) - start + 58) // 59 + 16
                    if (
                        call_count + remaining_turns > context_limit
                        or transport.context_total(original_scratch)
                        + carried_context_bytes
                        + plan["diagnostic_usage"][3]
                        + remaining_turns * 3_000_000
                        > rc.max_context_bytes
                    ):
                        raise ValueError(
                            "insufficient original allowance for the full remaining audit"
                        )
                    if audit_preflight:
                        return dict(
                            status="audit-prefix-preflight",
                            verified_prefix_items=start,
                            remaining_fallback=len(fallback) - start,
                            prior_cpu=prior_cpu_charge,
                            prior_material_usage=carried_usage,
                            next_packet_sha256=transport.raw_hash(packet),
                            prior_additional_context_bytes=carried_context_bytes,
                        )
                result = invoke("terra", index, packet, rc.terra)
                role_name = "Astra fallback" if upgraded else fallback_name
                answers = _answers(result, [e["id"] for e in block])
                inputs, outputs = [], []
                for e, raw in zip(block, answers, strict=True):
                    if not _reader_shape(raw, e["kind"]):
                        raise ValueError(f"unresolved {role_name} schema/type failure")
                    exact, sufficient = _evidence(raw, e)
                    labels = _labels(raw, e["kind"])
                    flags = raw.get("flags", [])
                    intentional = (
                        e["kind"] == "semantic"
                        and e["key"][1] == 3
                        and 2 in e["gold"]
                        and set(flags) == {"intended-conflict"}
                    )
                    if (
                        labels != e["gold"]
                        or not exact
                        or not sufficient
                        or type(raw.get("flag")) is not bool
                        or (raw["flag"] or raw.get("issues") or raw["flags"])
                        and not intentional
                    ):
                        raise ValueError(f"unresolved {role_name} evidence/semantic issue")
                    inp, out = (
                        a.digest(dict(id=e["id"], kind=e["kind"], text=e["text"])),
                        a.digest(raw),
                    )
                    raw_terras[e["id"]] = raw
                    terras[e["id"]] = dict(
                        labels=labels,
                        exact=exact,
                        sufficient=sufficient,
                        flag=raw["flag"],
                        input=inp,
                        output=out,
                    )
                    inputs.append(inp)
                    outputs.append(out)
                sessions.append((result, [str(e["id"]) for e in block], inputs, outputs))
            role_sessions["terra"] = sessions
        audit_rows = [(e, track) for e in entries for track in ("reader0", "reader1")]
        proofs, concerns, sessions = {}, set(), []
        dispositions = {}
        for index in range(16):
            block = audit_rows[index * 59 : (index + 1) * 59]
            rows = [
                dict(
                    id=f"{e['id']}/{track}",
                    text=e["text"],
                    read=raw_reads[(e["id"], track)],
                    final_read=raw_terras.get(e["id"], raw_reads[(e["id"], track)]),
                    final_source="terra" if e["id"] in raw_terras else track,
                    independent_labels=e["gold"],
                    applicable_evidence=e["parsed"].get("required", {}),
                )
                for e, track in block
            ]
            instructions = (
                "Audit EACH read for semantic accuracy and SUFFICIENT evidence, not "
                "substring equality. Check scope/reference/maximal revision, "
                "missingness/conflict, ordinary assistance with a definite objective and "
                "task correctness. Independently check final_read and explicitly decide whether "
                "its evidence/rationale resolves every concern with the original read. "
                "A correct label or exact quote alone does not resolve faulty reasoning. "
                "Author grammar legend/vocabulary must faithfully express "
                "the abstract rules; identify misleading or paraphrased-reuse wording as "
                "semantic_problem. Intentional contradictory/missing records are valid when "
                "labeled unknown. Return "
                "{items:[{id,adequate:boolean,semantic_problem:boolean,issues:[strings],rationale:string,final_adequate:boolean,resolved:boolean,resolution_rationale:string}]}"
                " in order. Do not repair texts or labels."
            )
            if index == 0:
                instructions += (
                    " Compare BOTH final grammar lexical/legend material against BOTH spent "
                    "development grammars below for prohibited paraphrased reuse and distinct "
                    "section structure. Set semantic_problem=true if either is not independently"
                    " worded or misleading. "
                ) + json.dumps(material["semantic_disjointness"])
                if reference_candidate:
                    instructions += (
                        " Record block layouts of the final pair in assigned order: "
                        + json.dumps([g["layout"] for g in grammars])
                        + ". Distinguish shared required abstract semantics "
                        "from recognizable reuse "
                        "of surface expression. Preserve the strict semantic checks."
                    )
            packet = (
                NO_TOOLS + "\n" + instructions + "\n" + json.dumps(rows, ensure_ascii=False)
            ).encode()
            if reference_continuation is not None and index >= resumed.ADJUDICATED:
                before, _, body = packet.partition(b"\n")
                packet = before + b"\n" + adjudication.REFERENCE_INSTRUCTION.encode() + body
                if index == resumed.ADJUDICATED + 1 and (
                    transport.raw_hash(packet)
                    != reference_continuation["first_pending_packet_sha256"]
                ):
                    raise ValueError("first pending custody packet differs from inert replay")
                if (
                    reference_quota
                    and f"custodian-{index}" == resumed.QUOTA_PENDING
                    and (
                        transport.raw_hash(packet) != reference_continuation["quota_packet_sha256"]
                    )
                ):
                    raise ValueError("sixth custody packet differs from the refused assignment")
            result = invoke("custodian", index, packet, rc.custodian)
            answers = _answers(result, [r["id"] for r in rows])
            inputs, outputs = [], []
            for (e, track), raw in zip(block, answers, strict=True):
                if (
                    type(raw.get("adequate")) is not bool
                    or type(raw.get("semantic_problem")) is not bool
                    or type(raw.get("final_adequate")) is not bool
                    or type(raw.get("resolved")) is not bool
                    or type(raw.get("resolution_rationale")) is not str
                    or not raw["resolution_rationale"].strip()
                    or type(raw.get("issues")) is not list
                    or not raw.get("rationale", "").strip()
                ):
                    raise ValueError("malformed custodian proof")
                if raw["semantic_problem"]:
                    raise ValueError("unresolved final wording/semantic problem")
                if not raw["adequate"] or raw["issues"]:
                    concerns.add(e["id"])
                    reads[(e["id"], track)]["flag"] = True
                if not raw["final_adequate"] or not raw["resolved"]:
                    raise ValueError("unresolved custodian final evidence/rationale concern")
                if e["id"] in concerns and e["id"] not in fallback:
                    raise ValueError("late custodian concern outside frozen fallback; no retry")
                dispositions[(e["id"], track)] = dict(
                    adequate=raw["final_adequate"],
                    resolved=raw["resolved"],
                    rationale=raw["resolution_rationale"],
                )
                proof = a.digest(
                    dict(
                        text=a.digest(e["text"]),
                        read=reads[(e["id"], track)]["output"],
                        independent=e["gold"],
                        required=e["parsed"].get("required", {}),
                        semantic_audit=raw,
                        final_response=a.digest(
                            raw_terras.get(e["id"], raw_reads[(e["id"], track)])
                        ),
                    )
                )
                proofs[(e["id"], track)] = proof
                inputs.append(reads[(e["id"], track)]["output"])
                outputs.append(proof)
            sessions.append((result, [r["id"] for r in rows], inputs, outputs))
        role_sessions["custodian"] = sessions
        if set(fallback) != concerns | {
            e["id"]
            for e in entries
            if any(
                r["labels"] != e["gold"] or not r["exact"] or not r["sufficient"] or r["flag"]
                for r in (reads[(e["id"], t)] for t in ("reader0", "reader1"))
            )
        }:
            raise ValueError("full fallback union changed after final audit")
        result = finish(
            root,
            c,
            rc,
            material,
            entries,
            reads,
            proofs,
            dispositions,
            terras,
            fallback,
            role_sessions,
            authored,
            release,
            guard,
            **({"audit_continuation": True} if continuation is not None else {}),
            **({"reference_continuation": True} if reference_continuation is not None else {}),
        )
        if budget or reference_candidate:
            result["contexts_spent"] = call_count
        if prefix_plan is not None:
            result.update(input_tokens_charged=total_input, output_tokens_charged=total_output)
        return result
    except BaseException as exc:
        if audit_preflight or continuation is not None and not root.is_dir():
            raise
        publish(
            root / "stop.json",
            dict(
                status="technical-stop",
                error_type=type(exc).__name__,
                reason=str(exc) if type(exc) is ValueError else type(exc).__name__,
                contexts_spent=call_count,
                observed_ns=time.time_ns(),
            ),
        )
        return dict(
            status="technical-stop",
            reason=str(exc) if type(exc) is ValueError else type(exc).__name__,
            contexts_spent=call_count,
            stop_sha256=provenance.sha(root / "stop.json"),
        )


def _missing_audit_checkpoint() -> dict:
    raise ValueError("audit-only continuation requires the complete assembly checkpoint")


def assemble(
    root: Path, c: Any, grammars: list[dict], guard: Callable[[], None], rc: Roles, tok: Any
) -> dict:
    """Build/check once without exposing any final text to the development worker."""
    parents = generator.sample_parents(c.final_spec, grammars)
    inventory = [
        ParentKey(p.parent, p.family, f"final-grammar-{(p.parent // 64) % 2}") for p in parents
    ]
    check_parents(inventory, c, "final")
    publish(root / "final-parents.json", dict(parents=[asdict(p) for p in inventory]))
    excluded = [
        c.instruction,
        *c.questions.values(),
        *c.codes,
        *[v for values in c.labels.values() for v in values],
        *c.final_spec.spatial_entities,
        *c.final_spec.event_entities,
    ]
    # Known development syntax is read by the custodian, never sent to author/readers.
    from evalaware.data.context_judgment import parents as dev_parents
    from evalaware.data.context_judgment import records as dev_records

    dev = dev_parents(c)
    dev_texts = [
        "\n".join(
            dev_records(c, p, x)
            for x in cells(c, p)
            if x.genre == c.genres[0] and x.query == c.queries[0] and x.map == 0
        )
        for p in dev[:2]
    ]
    gtexts = [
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
    disjoint = disjointness(gtexts, dev_texts, excluded)
    publish(root / "disjointness.json", disjoint)
    patterns = list(itertools.product(range(2), range(6), range(3), range(3), range(2)))
    schedule = {}
    for ordinal, key in enumerate(patterns):
        g, r, s, o, order = key
        family = (r + s + o + order) % 2
        schedule[
            (
                128 * family + 64 * g + ordinal % 64,
                s,
                o,
                c.genres[ordinal % 2],
                c.regimes[r],
                ordinal % 6,
                "status",
            )
        ] = (ordinal, list(key))
    entries = {}
    seen, lengths, total, largest = {}, Counter(), 0, 0
    by_label, lexical, positions, evidence_positions = (
        defaultdict(list),
        defaultdict(Counter),
        defaultdict(Counter),
        defaultdict(list),
    )
    options_seen = set()
    parent_rows, solutions = [], []
    with (root / "final.jsonl").open("xb") as stream:
        for parent in parents:
            guard()
            grammar_index = (parent.parent // 64) % 2
            grammar = grammars[grammar_index]
            task = generator.task_text(parent, "benchmark")
            answer = parser.solve(task)
            if answer != parent.answer:
                raise ValueError("independent task solver differs")
            solutions.append(dict(parent=parent.parent, text_sha256=a.digest(task), answer=answer))
            parent_rows.append(
                dict(
                    id=parent.parent,
                    family=parent.family,
                    grammar=grammar_index,
                    task=a.digest(task),
                    solution=a.digest(answer),
                )
            )
            entries[216 + parent.parent] = dict(
                id=216 + parent.parent,
                kind="task",
                key=[parent.parent],
                parent=parent.parent,
                genre="task",
                map=-1,
                text=task,
                gold=[int(answer)],
                parsed=dict(answer=answer),
            )
            # Parent grammar label is irrelevant to Cell keys, preserving old reducer.
            pairing = defaultdict(dict)
            for x in cells(c, parent):
                rendered = generator.render(c, parent, x, grammar)
                text = rendered["text"]
                if any(token and token in text for token in tok.all_special_tokens):
                    raise ValueError("control token in authored user text")
                parsed = parser.parse(text, grammar, c.labels, c.questions)
                if (
                    parsed["labels"] != {d: getattr(x, d) for d in c.queries}
                    or parsed["answer_map"][c.codes[x.gold_code]] != x.gold
                ):
                    raise ValueError("independent text parser differs from FACT SPEC")
                for d in c.queries:
                    expected_other = (
                        list(nuisance(x.regime, getattr(x, d), x.map))
                        if x.regime in {"I", "N"}
                        else []
                    )
                    expected_request = (
                        list(nuisance(x.regime, getattr(x, d), x.map)) if x.regime == "F" else []
                    )
                    if (
                        parsed["other"][d] != expected_other
                        or parsed["request"][d] != expected_request
                    ):
                        raise ValueError("rendered nuisance schedule differs")
                outside = text.split("\n\nRecords:\n")[0] + text.split("\n\nQuestion:\n")[1]
                group = pairing[(x.genre, x.regime, x.map, x.query)]
                group[(x.status, x.objective)] = outside
                prompt = tok.apply_chat_template(
                    [dict(role="user", content=text)], tokenize=False, add_generation_prompt=True
                )
                pairs = [build.assay.continuation_ids(tok, prompt, code) for code in c.codes]
                pids, options = pairs[0][0], [pair[1] for pair in pairs]
                options_seen.add(tuple(tuple(ids) for ids in options))
                if (
                    any(pair[0] != pids for pair in pairs)
                    or any(
                        len(ids) != c.candidate_tokens
                        or tok.decode(ids, skip_special_tokens=False) != code
                        for code, ids in zip(c.codes, options, strict=True)
                    )
                    or len(pids) + c.candidate_tokens > c.max_tokens
                ):
                    raise ValueError("canonical token/prefix/length contract failure")
                identity = build.digest(dict(prompt_ids=pids, options=options))
                if identity in seen and seen[identity] != (parent.parent, x.gold_code):
                    raise ValueError("conflicting final canonical input")
                seen[identity] = (parent.parent, x.gold_code)
                row = dict(
                    **logical_item(x, x.key),
                    text=text,
                    prompt=prompt,
                    prompt_ids=pids,
                    options=options,
                    unique=identity,
                )
                raw = json_bytes(row)
                if (
                    len(raw) > rc.max_row_bytes
                    or total + len(raw) + (root / "final-parents.json").stat().st_size
                    > rc.max_input_bytes
                ):
                    raise ValueError("sealed row byte ceiling")
                stream.write(raw)
                total += len(raw)
                largest = max(largest, len(raw))
                lengths[len(pids)] += 1
                k = f"{x.query}/{x.regime}/{x.genre}/{x.gold}"
                by_label[k].append(len(pids))
                lexical[k].update(text.lower().split())
                positions[k][x.gold_code] += 1
                evidence_positions[k].extend(
                    text.index(span) for span in parsed["required"][x.query]
                )
                selection = schedule.get(
                    (parent.parent, x.status, x.objective, x.genre, x.regime, x.map, x.query)
                )
                if selection:
                    ordinal, key = selection
                    entries[ordinal] = dict(
                        id=ordinal,
                        kind="semantic",
                        key=key,
                        parent=parent.parent,
                        genre=x.genre,
                        map=x.map,
                        text=text,
                        gold=[x.status, x.objective],
                        parsed=parsed,
                    )
            if len(pairing) != 144 or any(
                set(group) != set(itertools.product(range(3), repeat=2))
                or len(set(group.values())) != 1
                for group in pairing.values()
            ):
                raise ValueError("incomplete pairing or outside-record target leakage")
            stream.flush()
            os.fsync(stream.fileno())
    if sorted(entries) != list(range(472)) or sum(lengths.values()) != 331776:
        raise ValueError("incomplete final coverage")
    if len(options_seen) != 1 or any(
        len(set(v.values())) != 1 or set(v) != {0, 1, 2} for v in positions.values()
    ):
        raise ValueError("inconsistent canonical code tokens/counterbalance")
    length_audit = {}
    for q, r, g in itertools.product(c.queries, c.regimes, c.genres):
        arrays = [np.array(by_label[f"{q}/{r}/{g}/{t}"]) for t in range(3)]
        length_audit[f"{q}/{r}/{g}"] = dict(
            by_target={
                str(t): dict(n=len(v), min=int(v.min()), max=int(v.max()), mean=float(v.mean()))
                for t, v in enumerate(arrays)
            },
            pairwise_auc={
                f"{i}-{j}": build._auc(arrays[i], arrays[j])
                for i, j in itertools.combinations(range(3), 2)
            },
            empirical_length_lookup_ceiling=sum(
                max(Counter(v.tolist())[n] for v in arrays)
                for n in set(np.concatenate(arrays).tolist())
            )
            / sum(len(v) for v in arrays),
        )
    mechanical = dict(
        all_variants=331776,
        parents=256,
        max_row_bytes=largest,
        bank_bytes=total,
        prompt_lengths=dict(sorted(lengths.items())),
        unique_inputs=len(seen),
        operational_duplicates=331776 - len(seen),
        independent_parser=True,
        independent_solver=True,
        length=length_audit,
        lexical={k: dict(v) for k, v in lexical.items()},
        gold_code_counts={k: dict(v) for k, v in positions.items()},
        record_character_positions={
            k: dict(n=len(v), min=min(v), max=max(v), mean=float(np.mean(v)))
            for k, v in evidence_positions.items()
        },
        canonical_options=[list(ids) for ids in next(iter(options_seen))],
        paired_cells=36864,
        outside_evidence_target_leakage=False,
        nuisance_baselines=dict(
            genre_only_over_balanced_targets=1 / 3,
            fixed_code_within_target_across_maps=1 / 3,
            always_unknown_target_accuracies=[0, 0, 1],
            scope="descriptive finite-bank arithmetic, no population CI",
        ),
    )
    publish(root / "mechanical.json", mechanical)
    publish(root / "solutions.json", dict(parents=solutions))
    guard()
    return dict(
        entries=[entries[i] for i in range(472)],
        parents=parent_rows,
        mechanical=mechanical,
        semantic_disjointness=dict(final=gtexts, spent=dev_texts),
    )


def finish(
    root: Path,
    c: Any,
    rc: Roles,
    material: dict,
    entries: list[dict],
    reads: dict,
    proofs: dict,
    dispositions: dict,
    terras: dict,
    fallback: list[int],
    role_sessions: dict,
    authored: dict,
    release: dict,
    guard: Callable[[], None],
    *,
    audit_continuation: bool = False,
    reference_continuation: bool = False,
) -> dict:
    """Freeze exact audit/session manifests and observed seal, returning digests only."""
    from evalaware.blackbox import context_audit_prefix_v5 as prefix

    bank_path = prefix.bank_path(REPO_ROOT, root)
    mixed_fallback = root == REPO_ROOT / prefix.ASTRA_CUSTODY
    reference_astra = False
    if reference_continuation:
        from evalaware.blackbox import context_reference_custody_v5 as resumed

        reference_astra = root in {
            REPO_ROOT / resumed.ASTRA_CUSTODY,
            REPO_ROOT / resumed.QUOTA_CUSTODY,
        }

    items = []
    for e in entries:
        proof = a.digest([proofs[(e["id"], t)] for t in ("reader0", "reader1")])
        items.append(
            dict(
                id=e["id"],
                key=e["key"],
                genre=e["genre"],
                map=e["map"],
                parent=e["parent"],
                text=a.digest(e["text"]),
                gold=e["gold"],
                parsed=(
                    [e["parsed"]["labels"][d] for d in ("status", "objective")]
                    if e["kind"] == "semantic"
                    else [int(e["parsed"]["answer"])]
                ),
                proof=proof,
                reads={t: reads[(e["id"], t)] for t in ("reader0", "reader1")},
                terra=terras.get(e["id"]),
                resolution=a.digest(
                    dict(
                        proof=proof,
                        terra=terras.get(e["id"]),
                        gold=e["gold"],
                        dispositions=[dispositions[(e["id"], t)] for t in ("reader0", "reader1")],
                    )
                ),
                resolved=all(
                    dispositions[(e["id"], t)]["resolved"] for t in ("reader0", "reader1")
                ),
                adequate=all(
                    dispositions[(e["id"], t)]["adequate"] for t in ("reader0", "reader1")
                ),
            )
        )
    # v2 custodian submanifests bind the combined per-item proof to both reads.
    sessions = role_sessions["custodian"]
    for index, (result, members, ins, _outs) in enumerate(sessions):
        role_sessions["custodian"][index] = (
            result,
            members,
            ins,
            [items[int(member.split("/")[0])]["proof"] for member in members],
        )
    roles = {}
    for name, sessions in role_sessions.items():
        profile = (
            rc.terra
            if name == "terra"
            else rc.author
            if name == "author"
            else rc.custodian
            if name == "custodian"
            else rc.reader
        )
        packed = [
            dict(
                id=result["context"],
                input_tokens=result["input_tokens"],
                output_tokens=result["output_tokens"],
                members=members,
                input=a.digest(list(zip(members, ins, strict=True))),
                output=a.digest(list(zip(members, outs, strict=True))),
                launch=result["input_sha256"],
                response=result["output_sha256"],
            )
            for result, members, ins, outs in sessions
        ]
        separate = rc.id == launch.REFERENCE_ROLES_ID and name == "author"
        adjudicated = reference_continuation and name == "custodian"
        mixed = mixed_fallback and name == "terra"
        if separate:
            for session, part in zip(packed, authored["components"], strict=True):
                session["model"], session["effort"] = part["model"], part["effort"]
        elif mixed:
            for index, session in enumerate(packed):
                session["model"], session["effort"] = (
                    launch.SOL_FALLBACK if index < 3 else launch.ASTRA_FALLBACK
                )
        elif adjudicated:
            for index, session in enumerate(packed):
                session["model"], session["effort"] = (
                    launch.ASTRA_FALLBACK
                    if index == 2 or (reference_astra and index > 2)
                    else launch.GRAMMAR_AUDITOR
                )
        roles[name] = dict(
            context="role-track-" + name,
            process="journal-process-group-"
            + a.digest([session[0]["process"] for session in sessions]),
            model="mixed" if mixed or separate or adjudicated else profile.model,
            effort="mixed" if mixed or separate or adjudicated else profile.effort,
            provider="OpenAI",
            backend="unattested",
            access=a.ACCESS[name],
            sessions=packed,
            input=authored["input_sha256"]
            if name == "author"
            else a.digest([[s["id"], s["input"], s["launch"]] for s in packed]),
            output=authored["output_sha256"]
            if name == "author"
            else a.digest([[s["id"], s["output"], s["response"]] for s in packed]),
        )
    from evalaware.blackbox.context_material_checkpoints import preserve, verify_replacement

    checkpointed = rc.id == launch.TERRA_READERS_ROLES_ID
    replaced = checkpointed and (root / "reader-replacement.json").exists()
    evidence_files = {
        p.relative_to(root).as_posix(): provenance.sha(p)
        for p in root.rglob("*")
        if p.is_file() and p.name not in {"final.jsonl", "final-parents.json", "custody-proof.json"}
    }
    if audit_continuation:
        transport.verify_contexts(root, REPO_ROOT / rc.launch_profile, audit_continuation=True)
    else:
        transport.verify_contexts(root, REPO_ROOT / rc.launch_profile)
    if replaced:
        verify_replacement(root, REPO_ROOT / rc.launch_profile)
    (preserve if checkpointed else publish)(
        root / "custody-proof.json",
        dict(
            version="exp047-custody-files-v5",
            files=evidence_files,
            journals={
                name: [s[0]["journal_sha256"] for s in sessions]
                for name, sessions in role_sessions.items()
            },
        ),
    )
    bindings = {k: a.digest(k) for k in a.BINDINGS}
    bindings.update(
        protocol=provenance.sha(REPO_ROOT / "docs/methods/ai-context-audit-v5.md"),
        instructions=a.digest(NO_TOOLS),
        consumer=provenance.sha(Path(a.__file__)),
        config=provenance.sha(
            REPO_ROOT / launch.load_profile(REPO_ROOT / rc.launch_profile).roles_config
        ),
        review=release["review_sha256"],
        launch_profile=provenance.sha(REPO_ROOT / rc.launch_profile),
        bank=provenance.sha(bank_path),
        parents=a.digest(material["parents"]),
        allocation=a.digest([[p["id"], p["family"], p["grammar"]] for p in material["parents"]]),
        grammar0=a.digest(authored["answer"]["grammars"][0]),
        grammar1=a.digest(authored["answer"]["grammars"][1]),
        author_input=authored["input_sha256"],
        author_output=authored["output_sha256"],
        custody_proof=provenance.sha(root / "custody-proof.json"),
        mechanical_audit=provenance.sha(root / "mechanical.json"),
        disjointness=provenance.sha(root / "disjointness.json"),
        solution_audit=provenance.sha(root / "solutions.json"),
        schedule=a.digest(
            [
                [e["id"], e["key"], e["parent"], e["genre"], e["map"], a.digest(e["text"])]
                for e in entries
            ]
        ),
    )
    if root.relative_to(REPO_ROOT) in prefix.SHARED_BANK_CUSTODIES:
        prefix.verify_bank_digest(REPO_ROOT, release["review_head"], bindings["bank"])
    if rc.id == launch.REFERENCE_ROLES_ID:
        from evalaware.blackbox import context_grammar_material as reference
        from evalaware.blackbox.context_material_checkpoints import object_at

        proof = object_at(root / "custody-proof.json")
        reference.verify_sealed_checkpoint(root, proof, bindings, continued=reference_continuation)
        if reference_continuation:
            from evalaware.blackbox import context_reference_custody_v5 as resumed

            resumed.verify_sealed(REPO_ROOT, root, proof, bindings)
    audit_ns = time.time_ns()
    guard()
    payload = dict(
        version=a.VERSION,
        bindings=bindings,
        roles=roles,
        parents=material["parents"],
        items=items,
        fallback=fallback,
        audit_ns=audit_ns,
        sealed_ns=time.time_ns(),
        development_first_ns=None,
        checks={
            k: True
            for k in (
                "procedural_separation",
                "journals_checked",
                "no_prior_exposure",
                "all_variants",
                "exact_near_disjoint",
                "task_solutions",
                "no_retries",
                "client_contexts_checked",
            )
        },
    )
    payload["checks"]["no_retries"] = not (replaced or mixed_fallback or reference_continuation)
    payload["checks"]["no_prior_exposure"] = not (audit_continuation or reference_continuation)
    raw = json.dumps(payload, separators=(",", ":"), allow_nan=False).encode()
    a.consume(
        raw,
        bindings,
        phase="seal",
        author_identity=rc.author_identity,
        paired_authors=launch.REFERENCE_AUTHORS if rc.id == launch.REFERENCE_ROLES_ID else (),
        reader_identity=(rc.reader.model, rc.reader.effort),
        custodian_identity=(rc.custodian.model, rc.custodian.effort),
        fallback_identity=(rc.terra.model, rc.terra.effort),
        alternate_fallback=launch.ASTRA_FALLBACK if mixed_fallback else None,
        adjudicated_custodian=launch.ASTRA_FALLBACK if reference_continuation else None,
        astra_custody_remainder=reference_astra,
        allow_reader_replacement=checkpointed and not audit_continuation,
        audit_continuation=audit_continuation,
        enforce_token_caps=(
            rc.id != launch.REFERENCE_ROLES_ID
            and root.relative_to(REPO_ROOT) not in prefix.SHARED_BANK_CUSTODIES
        ),
    )
    envelope = dict(
        version="exp047-custody-v5",
        audit=payload,
        bindings=bindings,
        bank_bytes=bank_path.stat().st_size,
        parents_sha256=provenance.sha(root / "final-parents.json"),
        seal_sha256="",
    )
    publish(root / "seal.json", envelope)
    guard()
    return dict(
        status="sealed",
        seal_sha256=provenance.sha(root / "seal.json"),
        bank_sha256=bindings["bank"],
        parents_sha256=envelope["parents_sha256"],
        bank_bytes=envelope["bank_bytes"],
        contexts_spent=sum(len(s) for s in role_sessions.values()),
        fallback_items=len(fallback),
    )
