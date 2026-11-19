"""Explicitly authorized fresh reviews with pre-call client evidence (ADR-0054)."""

from __future__ import annotations

import json
import resource
import subprocess
import time
from pathlib import Path

from evalaware.blackbox import role_launch_v1 as v1
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_caller import publish
from evalaware.blackbox.context_transport_v5 import execute

RECOVERY_PROFILE = Path("configs/evals/ai-review-assembly-recovery-v1.yaml")
RECOVERY_REVIEW_KINDS = {"recovery-preuse", "recovery-result"}
PREFIX_RESULT_KINDS = {
    "prefix-result",
    "tail-result",
    "astra-result",
    "grammar-successor-result",
    "grammar-cases-result",
    "grammar-styles-result",
    "grammar-frames-result",
    "grammar-separate-authors-result",
    "reference-candidate-result",
    "reference-custody-continuation-result",
    "reference-custody-astra-result",
    "reference-custody-quota-result",
}
BOUND_TERMINAL_KINDS = PREFIX_RESULT_KINDS | {
    "grammar-styles-preuse",
    "grammar-frames-preuse",
    "grammar-separate-authors-preuse",
    "reference-candidate-preuse",
    "reference-custody-preuse",
    "reference-custody-continuation-preuse",
    "reference-custody-astra-preuse",
    "reference-custody-quota-preuse",
    "reference-resource-telemetry-preuse",
    "reference-smoke-time-preuse",
}
HEAD_SCOPED_KINDS = {
    "grammar-styles-preuse",
    "grammar-styles-result",
    "grammar-frames-preuse",
    "grammar-frames-result",
    "grammar-separate-authors-preuse",
    "grammar-separate-authors-result",
    "reference-candidate-preuse",
    "reference-candidate-result",
    "reference-custody-preuse",
    "reference-custody-continuation-preuse",
    "reference-custody-continuation-result",
    "reference-custody-astra-preuse",
    "reference-custody-astra-result",
    "reference-custody-quota-preuse",
    "reference-custody-quota-result",
    "reference-resource-telemetry-preuse",
    "reference-smoke-time-preuse",
}
PREFIX_REVIEW_KINDS = {
    "prefix-preuse",
    "tail-preuse",
    "astra-preuse",
    "custody-replay-preuse",
    "grammar-successor-preuse",
    "grammar-cases-preuse",
    "grammar-styles-preuse",
    "grammar-frames-preuse",
    "grammar-separate-authors-preuse",
    "reference-candidate-preuse",
    "reference-custody-preuse",
    "reference-custody-continuation-preuse",
    "reference-custody-astra-preuse",
    "reference-custody-quota-preuse",
    "reference-resource-telemetry-preuse",
    "reference-smoke-time-preuse",
} | PREFIX_RESULT_KINDS
REVIEW_KINDS = {"preuse", "preuse-repair", "result"} | RECOVERY_REVIEW_KINDS | PREFIX_REVIEW_KINDS
AUDIT_ORIGINAL_JOURNAL = "bea178454249db5858f47023ac8b83c363f251a94e6ad0a6d8cd11261438b8cd"
AUDIT_CORRECTION_HEADING = b"### Targeted confirmation after the input overrun"
PREFIX_TOKEN_HEADING = b"### Owner token accounting update"
PREFIX_BATCH_LOG = "docs/log/2026-11-17-batch-exp047-measurement-completion.md"


def _prior_audit_overrun(scratch: Path) -> dict:
    directory = scratch / "reviews/preuse/output"
    raw = (directory / "journal.jsonl").read_bytes()
    if v1.digest(raw) != AUDIT_ORIGINAL_JOURNAL or (directory / "accepted-review.json").exists():
        raise ValueError("original unadmitted audit review journal required")
    require_verification(raw)
    events = [json.loads(line) for line in raw.splitlines() if line]
    (thread,) = [row["thread_id"] for row in events if row["type"] == "thread.started"]
    (usage,) = [row["usage"] for row in events if row["type"] == "turn.completed"]
    if (usage["input_tokens"], usage["output_tokens"]) != (67816, 4208):
        raise ValueError("original audit reviewer debit differs")
    return dict(context=thread, input_tokens=67816, output_tokens=4208, local_cpu_seconds=300)


def _git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(["/usr/bin/git", *args], cwd=root, timeout=30)


def _check_kind(
    profile: launch.Profile,
    kind: str,
    correction: bool = False,
    *,
    checkpoint_correction: bool = False,
    prefix_profile: bool = False,
) -> None:
    if kind in PREFIX_REVIEW_KINDS:
        if not prefix_profile:
            raise ValueError("specific audit-prefix review profile required")
        return
    if kind in RECOVERY_REVIEW_KINDS:
        if not correction:
            raise ValueError("specific recovery review profile required")
        return
    if profile.status == "result-only" and kind != "result":
        raise ValueError("result-only profile requires actual-stop review")
    if (
        (
            profile.status == "continuation-review-only"
            or profile.id in launch.HOST_DISABLED_PROFILES
        )
        and kind not in {"preuse", "result"}
        and not (kind == "preuse-repair" and (correction or checkpoint_correction))
    ):
        raise ValueError("continuation has one pre-use and one result review")


def require_verification(raw: bytes) -> None:
    """Accept a continuation PASS only after one successful verification command."""
    events = [json.loads(line) for line in raw.splitlines() if line]
    commands = [e for e in events if e.get("item", {}).get("type") == "command_execution"]
    final = next(
        (
            e
            for e in reversed(events)
            if e["type"] == "item.completed" and e["item"]["type"] == "agent_message"
        ),
        None,
    )
    if (
        [e["type"] for e in commands] != ["item.started", "item.completed"]
        or commands[0]["item"]["id"] != commands[1]["item"]["id"]
        or commands[1]["item"].get("status") != "completed"
        or type(commands[1]["item"].get("exit_code")) is not int
        or commands[1]["item"]["exit_code"] != 0
        or not commands[1]["item"].get("aggregated_output")
        or final is None
        or events.index(commands[1]) >= events.index(final)
    ):
        raise ValueError("one completed successful review verification command required")


def _check_prefix_authority(root: Path, head: str) -> None:
    from evalaware.blackbox.context_audit_prefix_v5 import ADR

    if b"**Status:** accepted" not in _git(root, "show", f"{head}:{ADR}") or (
        PREFIX_TOKEN_HEADING not in _git(root, "show", f"{head}:{PREFIX_BATCH_LOG}")
    ):
        raise ValueError("committed audit-prefix scope and token-accounting instruction required")


def prepare(root: Path, profile: Path, kind: str, packet: Path) -> dict:
    """Prepare one fresh review's auth-ready context without invoking its model."""
    if kind not in REVIEW_KINDS or _git(root, "status", "--porcelain"):
        raise ValueError("known review gate and clean committed implementation required")
    head = _git(root, "rev-parse", "HEAD").decode().strip()
    adr = "docs/decisions/ADR-0054-clean-role-context-and-material-allocation.md"
    if b"**Status:** accepted" not in _git(root, "show", f"{head}:{adr}"):
        raise ValueError("explicit review authorization required")
    p = launch.load_profile(profile)
    from evalaware.blackbox.context_audit_continuation_v5 import ADR, REVIEW_PROFILE

    audit_continuation = profile.resolve() == root / REVIEW_PROFILE
    if audit_continuation:
        adopted = _git(root, "show", f"{head}:{ADR}")
        if b"**Status:** accepted" not in adopted or (
            kind == "preuse-repair" and AUDIT_CORRECTION_HEADING not in adopted
        ):
            raise ValueError("committed audit continuation review authorization required")
        if kind == "preuse-repair":
            _prior_audit_overrun(Path(p.scratch_root))
            if packet.stat().st_size > 24000:
                raise ValueError("audit correction requires the focused verification packet")
    correction = profile.resolve() == root / RECOVERY_PROFILE
    checkpoint_correction = profile.resolve() == root / launch.TERRA_READERS_PROFILE_PATH
    _check_kind(
        p,
        kind,
        correction,
        checkpoint_correction=checkpoint_correction or audit_continuation,
        prefix_profile=audit_continuation,
    )
    if kind in PREFIX_REVIEW_KINDS:
        _check_prefix_authority(root, head)
    if kind in RECOVERY_REVIEW_KINDS and b"### Owner continuation, 2026-11-18" not in _git(
        root, "show", f"{head}:docs/decisions/ADR-0059-interrupted-assembly-recovery.md"
    ):
        raise ValueError("committed owner continuation required")
    if kind == "preuse-repair" and not audit_continuation:
        old = Path(p.scratch_root) / "reviews/preuse"
        if checkpoint_correction and b"### Targeted pre-use confirmation" not in _git(
            root, "show", f"{head}:docs/decisions/ADR-0063-exp047-checkpoint-reuse.md"
        ):
            raise ValueError("committed checkpoint correction authorization required")
        if correction or checkpoint_correction:
            accepted = json.loads((old / "output/accepted-review.json").read_bytes())
            if accepted["answer"]["verdict"] != "FIX-BEFORE-USE":
                raise ValueError("recovery correction requires the original blocking verdict")
        elif (
            (old / "output/journal.jsonl").read_bytes()
            or list((old / "session/client").rglob("*.jsonl"))
            or not (old / "output/attempt.json").is_file()
        ):
            raise ValueError("one bounded pre-thread startup repair only")
    session = Path(p.scratch_root) / "reviews" / kind / "session"
    packet_raw = packet.read_bytes()
    outcome = {}
    if kind in BOUND_TERMINAL_KINDS:
        terminal_sha256, header = _terminal_packet(root, kind)
        packet_raw = header + packet_raw
        outcome = {"terminal_sha256": terminal_sha256}
    launch.capture(
        root=root,
        profile_path=profile,
        executable=Path(p.executable),
        catalog=Path(p.catalog_source),
        session=session,
        role="reviewer",
        packet=packet_raw,
        **(
            {"review_command": scoped_command(root, head, p, kind)}
            if kind in HEAD_SCOPED_KINDS
            else {}
        ),
    )
    pointer = dict(
        version="exp047-review-launch-v5",
        kind=kind,
        head=head,
        session=str(session),
        profile_sha256=v1.digest(profile.read_bytes()),
        receipt_sha256=v1.digest((session / "evidence/receipt.json").read_bytes()),
        packet_sha256=v1.digest(packet_raw),
        **outcome,
    )
    launch.verify(session, profile, pointer["receipt_sha256"], before_call=True)
    return pointer


def run(root: Path, profile: Path, release: Path) -> dict:
    """Invoke only the committed exact fresh review allocation; return its review JSON."""
    rel = release.resolve().relative_to(root).as_posix()
    if (
        _git(root, "status", "--porcelain")
        or _git(root, "show", f"HEAD:{rel}") != release.read_bytes()
    ):
        raise ValueError("committed review release and clean tree required")
    r = json.loads(release.read_bytes())
    if (
        set(r)
        != {
            "version",
            "kind",
            "head",
            "session",
            "profile_sha256",
            "receipt_sha256",
            "packet_sha256",
            *({"terminal_sha256"} if r.get("kind") in BOUND_TERMINAL_KINDS else set()),
        }
        or r["version"] != "exp047-review-launch-v5"
        or r["kind"] not in REVIEW_KINDS
    ):
        raise ValueError("closed review release required")
    _git(root, "merge-base", "--is-ancestor", r["head"], "HEAD")
    if _git(
        root,
        "diff",
        r["head"],
        "HEAD",
        "--",
        "src",
        "scripts",
        "tests",
        "configs",
        "pyproject.toml",
        "uv.lock",
    ):
        raise ValueError("unreviewed implementation changed after review packet")
    if v1.digest(profile.read_bytes()) != r["profile_sha256"]:
        raise ValueError("review launch profile changed")
    p = launch.load_profile(profile)
    from evalaware.blackbox.context_audit_continuation_v5 import ADR, REVIEW_PROFILE, SPENT

    session = Path(p.scratch_root) / "reviews" / r["kind"] / "session"
    correction = profile.resolve() == root / RECOVERY_PROFILE
    checkpoint_correction = profile.resolve() == root / launch.TERRA_READERS_PROFILE_PATH
    audit_continuation = profile.resolve() == root / REVIEW_PROFILE
    _check_kind(
        p,
        r["kind"],
        correction,
        checkpoint_correction=checkpoint_correction or audit_continuation,
        prefix_profile=audit_continuation,
    )
    packet = (session / "evidence/packet.bin").read_bytes()
    if str(session) != r["session"] or v1.digest(packet) != r["packet_sha256"]:
        raise ValueError("assigned review packet/context changed")
    if r["kind"] in HEAD_SCOPED_KINDS:
        commands = json.loads((session / "evidence/launch.json").read_bytes())[
            "allowed_review_commands"
        ]
        if commands != [scoped_command(root, r["head"], p, r["kind"])]:
            raise ValueError("review verifier is not bound to the exact reviewed head")
    directory = session.parent / "output"
    max_bytes = p.review_max_bytes
    cpu_cap = p.review_cpu_seconds
    review_caps = None
    prefix_review = r["kind"] in PREFIX_REVIEW_KINDS
    prior_reviews = []
    if checkpoint_correction or audit_continuation:
        prior_reviews = [
            json.loads(receipt.read_bytes())
            for receipt in session.parent.parent.glob("*/output/accepted-review.json")
        ]
    if audit_continuation and r["kind"] in {"preuse-repair", "result"}:
        if AUDIT_CORRECTION_HEADING not in _git(root, "show", f"{r['head']}:{ADR}"):
            raise ValueError("committed targeted audit confirmation required")
        prior_reviews.append(_prior_audit_overrun(Path(p.scratch_root)))
        if r["kind"] == "preuse-repair":
            max_bytes, cpu_cap, review_caps = 10_000_000, 120, (34000, 4000)
        else:
            repair = session.parent.parent / "preuse-repair/output/accepted-review.json"
            if (
                not (root / SPENT).is_file()
                or json.loads(repair.read_bytes())["answer"]["verdict"] != "PASS"
            ):
                raise ValueError(
                    "actual-outcome review requires admitted pre-use and a material attempt"
                )
            max_bytes, cpu_cap, review_caps = 10_000_000, 180, (26184, 7792)
    if prefix_review:
        _check_prefix_authority(root, r["head"])
        prior_reviews.append(_prior_audit_overrun(Path(p.scratch_root)))
        if r["kind"] in BOUND_TERMINAL_KINDS:
            terminal_sha256, header = _terminal_packet(root, r["kind"])
            if terminal_sha256 != r["terminal_sha256"] or not packet.startswith(header):
                raise ValueError("outcome review packet differs from the exact terminal receipt")
        max_bytes, cpu_cap = 15_000_000, 160 if r["kind"] in PREFIX_RESULT_KINDS else 120
        cpu_cap = min(cpu_cap, 600 - sum(row["local_cpu_seconds"] for row in prior_reviews))
        if cpu_cap <= 0:
            raise ValueError("aggregate reviewer CPU allowance exhausted")
    if (correction or checkpoint_correction or audit_continuation) and r["kind"] not in {
        "grammar-separate-authors-preuse",
        "grammar-separate-authors-result",
        "reference-candidate-preuse",
        "reference-candidate-result",
        "reference-custody-preuse",
        "reference-custody-continuation-preuse",
        "reference-custody-continuation-result",
        "reference-custody-astra-preuse",
        "reference-custody-astra-result",
        "reference-custody-quota-preuse",
        "reference-custody-quota-result",
        "reference-resource-telemetry-preuse",
        "reference-smoke-time-preuse",
    }:
        prior_bytes = sum(
            launch.size(attempt / "session") + launch.size(attempt / "output")
            for attempt in session.parent.parent.iterdir()
            if attempt != session.parent
        )
        max_bytes = min(max_bytes, 40_000_000 - prior_bytes)
        if launch.size(session) >= max_bytes:
            raise ValueError("recovery aggregate review storage ceiling")
    cpu = (
        time.process_time()
        + resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
        + resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime
    )
    result = execute(
        directory,
        session,
        profile,
        context_pin=r["receipt_sha256"],
        input_cap=p.reviewer_role["input_tokens"],
        output_cap=p.reviewer_role["output_tokens"],
        deadline=time.monotonic() + p.review_elapsed_seconds,
        max_bytes=max_bytes,
        reviewer=True,
        **({"review_caps": review_caps} if review_caps is not None else {}),
        **({"enforce_token_caps": False} if prefix_review else {}),
    )
    used_cpu = (
        time.process_time()
        + resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
        + resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime
        - cpu
    )
    if used_cpu > cpu_cap:
        raise ValueError("review local CPU ceiling")
    if (checkpoint_correction or audit_continuation) and (
        used_cpu + sum(row["local_cpu_seconds"] for row in prior_reviews) > 600
        or not prefix_review
        and (
            result["input_tokens"] + sum(row["input_tokens"] for row in prior_reviews) > 128000
            or result["output_tokens"] + sum(row["output_tokens"] for row in prior_reviews) > 16000
        )
    ):
        raise ValueError("checkpoint route aggregate review ceiling")
    if audit_continuation and any(row["context"] == result["context"] for row in prior_reviews):
        raise ValueError("audit continuation reviews require distinct contexts")
    if (p.status == "continuation-review-only" or p.id in launch.HOST_DISABLED_PROFILES) and result[
        "answer"
    ].get("verdict") == "PASS":
        require_verification((directory / "journal.jsonl").read_bytes())
    result["local_cpu_seconds"] = used_cpu
    publish(directory / "accepted-review.json", result)
    return result


def _terminal_packet(root: Path, kind: str) -> tuple[str, bytes]:
    if kind == "reference-smoke-time-preuse":
        from evalaware.blackbox.context_reference_custody_v5 import smoke_time_evidence

        return smoke_time_evidence(root)
    if kind == "reference-resource-telemetry-preuse":
        from evalaware.blackbox.context_reference_custody_v5 import telemetry_evidence

        return telemetry_evidence(root)
    if kind in {"reference-custody-quota-preuse", "reference-custody-quota-result"}:
        from evalaware.blackbox import context_reference_custody_v5 as continuation

        return continuation.verify_terminal(
            root, astra=kind.endswith("preuse"), quota=kind.endswith("result")
        )
    if kind in {"reference-custody-astra-preuse", "reference-custody-astra-result"}:
        from evalaware.blackbox import context_reference_custody_v5 as continuation

        return continuation.verify_terminal(root, astra=kind == "reference-custody-astra-result")
    if kind.startswith("reference-custody-continuation-"):
        from evalaware.blackbox import context_reference_custody_v5 as continuation

        if kind == "reference-custody-continuation-preuse":
            return continuation.accepted_adjudication(root)
        return continuation.verify_terminal(root)
    if kind in {"reference-candidate-result", "reference-custody-preuse"}:
        from evalaware.blackbox.context_grammar_material import verify_terminal

        return verify_terminal(root)
    if kind in {
        "grammar-successor-result",
        "grammar-cases-result",
        "grammar-styles-preuse",
        "grammar-styles-result",
        "grammar-frames-preuse",
        "grammar-frames-result",
        "grammar-separate-authors-preuse",
        "grammar-separate-authors-result",
        "reference-candidate-preuse",
    }:
        from evalaware.blackbox import context_grammar_successor as successor

        stage = {
            "grammar-successor-result": successor.ORIGINAL,
            "grammar-cases-result": successor.CASES,
            "grammar-styles-preuse": successor.CASES,
            "grammar-styles-result": successor.STYLES,
            "grammar-frames-preuse": successor.STYLES,
            "grammar-frames-result": successor.FRAMES,
            "grammar-separate-authors-preuse": successor.FRAMES,
            "grammar-separate-authors-result": successor.SEPARATE,
            "reference-candidate-preuse": successor.SEPARATE,
        }[kind]
        return successor.verify_terminal(root, stage=stage)
    from evalaware.blackbox.context_audit_prefix_v5 import verify_terminal

    return verify_terminal(root, tail=kind == "tail-result", astra=kind == "astra-result")


def scoped_command(root: Path, head: str, profile: launch.Profile, kind: str) -> str:
    """Return the exact offline command for the named independent review."""
    if kind in HEAD_SCOPED_KINDS:
        from evalaware.blackbox.context_grammar_successor import confirmation_command

        return confirmation_command(root, head, profile.review_verification_command)
    return profile.review_verification_command
