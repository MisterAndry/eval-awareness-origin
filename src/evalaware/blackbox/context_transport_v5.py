"""ADR-0054 subscription transport with pre-call available-context evidence.

Parent material/review entry points own release admission. No transport retry;
blind role journals retain the exact v4 no-tool checks and total usage accounting.
"""

from __future__ import annotations

import os
import shlex
import signal
import subprocess
import time
from collections.abc import Callable
from pathlib import Path

from evalaware.blackbox import role_launch_v1 as v1
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_receipt import strict_json
from evalaware.blackbox.context_transport_v4 import raw_hash, validate_journal


def reported_usage(path: Path) -> dict[str, int | None]:
    """Project terminal trial counters without admitting or returning the response."""
    unknown = dict(input_tokens=None, output_tokens=None)
    try:
        turns = [
            event.get("usage", {})
            for line in path.read_bytes().splitlines()
            if line and (event := strict_json(line)).get("type") == "turn.completed"
        ]
    except (OSError, ValueError):
        return unknown
    if len(turns) != 1 or not isinstance(turns[0], dict):
        return unknown
    return {
        key: value if type(value := turns[0].get(key)) is int and value >= 0 else None
        for key in unknown
    }


def blind_journal(
    raw: bytes, profile: launch.Profile, *, input_cap: int | None, output_cap: int | None
) -> dict:
    """Preserve the tool guard while isolating one observed blind startup diagnostic."""
    if profile.id in launch.HOST_DISABLED_PROFILES:
        lines = raw.splitlines(keepends=True)
        diagnostic = {
            "type": "item.completed",
            "item": {
                "id": "item_0",
                "type": "error",
                "message": (
                    "Code Mode is unavailable because code-mode host is disabled. "
                    "Code mode will fail closed; enable `features.code_mode_host` and install "
                    "`codex-code-mode-host`."
                ),
            },
        }
        if (
            len(lines) >= 3
            and strict_json(lines[0]).get("type") == "thread.started"
            and strict_json(lines[1]) == diagnostic
            and strict_json(lines[2]) == {"type": "turn.started"}
        ):
            raw = b"".join([lines[0], *lines[2:]])
    if input_cap is None or output_cap is None:
        turns = [
            event["usage"]
            for line in raw.splitlines()
            if line and (event := strict_json(line))["type"] == "turn.completed"
        ]
        if (
            len(turns) != 1
            or type(turns[0]) is not dict
            or any(
                type(turns[0].get(key)) is not int or turns[0][key] <= 0
                for key in ("input_tokens", "output_tokens")
            )
        ):
            raise ValueError("complete reported blind usage required")
        input_cap = turns[0]["input_tokens"] if input_cap is None else input_cap
        output_cap = turns[0]["output_tokens"] if output_cap is None else output_cap
    return validate_journal(raw, input_cap=input_cap, output_cap=output_cap)


def reviewer_journal(
    raw: bytes, *, input_cap: int | None, output_cap: int | None, allowed_commands: list[str]
) -> dict:
    """Require one fresh review context/turn, bounded total usage and read-only commands."""
    events = [strict_json(line) for line in raw.splitlines() if line]
    allowed = {
        "thread.started",
        "turn.started",
        "item.started",
        "item.updated",
        "item.completed",
        "turn.completed",
    }
    if any(e.get("type") not in allowed for e in events):
        raise ValueError("review transport event failure")
    threads = [e for e in events if e["type"] == "thread.started"]
    turns = [e for e in events if e["type"] == "turn.completed"]
    if (
        len(threads) != 1
        or len(turns) != 1
        or sum(e["type"] == "turn.started" for e in events) != 1
    ):
        raise ValueError("one review context/turn required")
    for e in events:
        if e["type"].startswith("item.") and e.get("item", {}).get("type") not in {
            "reasoning",
            "agent_message",
            "command_execution",
        }:
            raise ValueError("unapproved review tool event")
        if e["type"].startswith("item.") and e.get("item", {}).get("type") == "command_execution":
            command = e["item"].get("command", "")
            parts = shlex.split(command)
            wrapped = (
                len(parts) == 3
                and Path(parts[0]).name in {"sh", "bash", "zsh"}
                and parts[1] in {"-c", "-lc"}
                and parts[2] in allowed_commands
            )
            if command not in allowed_commands and not wrapped:
                raise ValueError("review command outside explicit read-only scope")
    messages = [
        e["item"]["text"]
        for e in events
        if e["type"] == "item.completed" and e["item"]["type"] == "agent_message"
    ]
    if not messages or type(messages[-1]) is not str or type(strict_json(messages[-1])) is not dict:
        raise ValueError("one final review JSON required")
    usage = turns[0].get("usage", {})
    for key, cap in (("input_tokens", input_cap), ("output_tokens", output_cap)):
        if (
            type(usage.get(key)) is not int
            or usage[key] <= 0
            or (cap is not None and usage[key] > cap)
        ):
            raise ValueError("review total usage cap")
    return dict(
        context=threads[0]["thread_id"],
        input_tokens=usage["input_tokens"],
        output_tokens=usage["output_tokens"],
        response=messages[-1],
    )


def verify_review_continuation(
    prior: bytes, completed: bytes, packet: bytes, response: str
) -> None:
    """Bind one resumed review's submitted packet and final answer to its client rollout."""
    if not prior.endswith(b"\n") or not completed.startswith(prior):
        raise ValueError("review rollout did not extend its exact prior state")
    messages = [
        event["payload"]
        for line in completed[len(prior) :].splitlines()
        if line
        and (event := strict_json(line)).get("type") == "response_item"
        and event.get("payload", {}).get("type") == "message"
    ]
    users = [
        [(item.get("type"), item.get("text")) for item in m["content"]]
        for m in messages
        if m.get("role") == "user"
    ]
    answers = [
        [(item.get("type"), item.get("text")) for item in m["content"]]
        for m in messages
        if m.get("role") == "assistant" and m.get("phase") == "final_answer"
    ]
    if users != [[("input_text", packet.decode())]] or answers != [[("output_text", response)]]:
        raise ValueError("review rollout packet or answer differs from the journal")


def execute(
    directory: Path,
    session: Path,
    profile_path: Path,
    *,
    context_pin: str,
    input_cap: int,
    output_cap: int,
    deadline: float,
    max_bytes: int,
    reviewer: bool = False,
    deadline_check: Callable[[], None] | None = None,
    review_caps: tuple[int, int] | None = None,
    poll_seconds: float = 0.1,
    enforce_token_caps: bool = True,
) -> dict:
    """Spend an exclusive attempt after exact snapshot replay; never retry a process."""
    checked = launch.verify(session, profile_path, context_pin, before_call=True)
    if (checked["input_cap"], checked["output_cap"]) != (input_cap, output_cap) or (
        checked["role"] == "reviewer"
    ) != reviewer:
        raise ValueError("role allocation differs from captured input")
    if review_caps is not None and (
        not reviewer
        or not enforce_token_caps
        or not 0 < review_caps[0] <= input_cap
        or not 0 < review_caps[1] <= output_cap
    ):
        raise ValueError("declared review caps exceed captured allocation")
    if poll_seconds not in {0.1, 0.5} or (reviewer and poll_seconds != 0.1):
        raise ValueError("invalid role watch interval")
    directory.mkdir()
    evidence = session / "evidence"
    plan = strict_json((evidence / "launch.json").read_bytes())
    (directory / "context.json").write_bytes(
        v1.packed(
            dict(
                session=str(session),
                receipt_sha256=context_pin,
                profile_sha256=checked["profile_sha256"],
                normalized_context_sha256=checked["normalized_context_sha256"],
                packet_sha256=checked["packet_sha256"],
                captured_before_call_ns=time.time_ns(),
            )
        )
    )
    started = time.time_ns()
    policy = launch.load_profile(profile_path)
    context_limit = policy.review_max_bytes if reviewer else policy.max_snapshot_bytes
    if deadline_check is not None:
        deadline_check()
    (directory / "attempt.json").write_bytes(v1.packed(dict(started_ns=started, no_retry=True)))
    with (
        (evidence / "packet.bin").open("rb") as source,
        (directory / "journal.jsonl").open("xb") as log,
        (directory / "stderr.bin").open("xb") as error,
    ):
        process = subprocess.Popen(
            plan["exec_argv"],
            stdin=source,
            stdout=log,
            stderr=error,
            cwd=plan["cwd"],
            env=plan["exec_environment"],
            close_fds=True,
            start_new_session=True,
        )
        try:
            while process.poll() is None:
                if deadline_check is not None:
                    deadline_check()
                written = sum(p.stat().st_size for p in directory.rglob("*") if p.is_file())
                context_bytes = launch.size(session)
                if (
                    time.monotonic() >= deadline
                    or written > max_bytes
                    or context_bytes > context_limit
                    or (reviewer and written + context_bytes > max_bytes)
                ):
                    raise TimeoutError("role time/output/context-byte ceiling")
                time.sleep(poll_seconds)
            if process.returncode:
                raise ValueError("role transport failed; attempt spent")
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait(timeout=5)
    raw = (directory / "journal.jsonl").read_bytes()
    if sum(p.stat().st_size for p in directory.rglob("*") if p.is_file()) > max_bytes:
        raise ValueError("role output byte ceiling")
    launch.verify(session, profile_path, context_pin)
    journal_input, journal_output = (input_cap, output_cap) if review_caps is None else review_caps
    if not enforce_token_caps:
        journal_input = journal_output = None
    result = (
        reviewer_journal(
            raw,
            input_cap=journal_input,
            output_cap=journal_output,
            allowed_commands=plan["allowed_review_commands"],
        )
        if reviewer
        else blind_journal(raw, policy, input_cap=journal_input, output_cap=journal_output)
    )
    response = result.pop("response").encode()
    (directory / "response.bin").write_bytes(response)
    ended = time.time_ns()
    (directory / "process.json").write_bytes(
        v1.packed(
            dict(pid=process.pid, started_ns=started, ended_ns=ended, context=result["context"])
        )
    )
    return dict(
        **result,
        process=f"{process.pid}/{started}",
        started_ns=started,
        ended_ns=ended,
        input_sha256=checked["packet_sha256"],
        output_sha256=raw_hash(response),
        journal_sha256=raw_hash(raw),
        answer=strict_json(response),
        backend="unattested",
    )


def call(
    directory: Path,
    prompt: bytes,
    *,
    working_directory: Path,
    repository_root: Path,
    provider: dict,
    model: str,
    effort: str,
    input_cap: int,
    output_cap: int,
    deadline: float,
    max_bytes: int,
    profile_path: Path,
    role: str,
    deadline_check: Callable[[], None] | None = None,
    poll_seconds: float = 0.1,
    enforce_token_caps: bool = True,
) -> dict:
    """Capture a fresh exact assigned packet, validate its policy, then call once."""
    from evalaware.blackbox.context_roles_v5 import load

    p = launch.load_profile(profile_path)
    rc = load(repository_root / p.roles_config)
    selected = launch.material_role(p, rc, role)
    if provider != vars(rc.transport) or (model, effort) != (
        selected.model,
        selected.effort,
    ):
        raise ValueError("unreviewed role/provider substitution")
    launch.capture(
        root=repository_root,
        profile_path=profile_path,
        executable=Path(p.executable),
        catalog=Path(p.catalog_source),
        session=working_directory,
        role=role,
        packet=prompt,
    )
    pin = raw_hash((working_directory / "evidence/receipt.json").read_bytes())
    return execute(
        directory,
        working_directory,
        profile_path,
        context_pin=pin,
        input_cap=input_cap,
        output_cap=output_cap,
        deadline=deadline,
        max_bytes=max_bytes,
        deadline_check=deadline_check,
        **({"poll_seconds": poll_seconds} if poll_seconds != 0.1 else {}),
        **({"enforce_token_caps": False} if not enforce_token_caps else {}),
    )


def replay_role(
    directory: Path,
    session: Path,
    profile_path: Path,
    *,
    role: str,
    requested: tuple[str, str, int, int],
    packet_sha256: str,
    enforce_token_caps: bool = True,
) -> tuple[dict, bytes]:
    """Check one previously completed blind process without sending another request."""
    if directory.is_symlink() or session.is_symlink():
        raise ValueError("linked material checkpoint")
    pointer = strict_json((directory / "context.json").read_bytes())
    if pointer["session"] != str(session):
        raise ValueError("material checkpoint context path differs")
    receipt = launch.verify(session, profile_path, pointer["receipt_sha256"])
    identity = tuple(receipt[key] for key in ("model", "effort", "input_cap", "output_cap"))
    if (
        identity != requested
        or receipt["role"] != role
        or receipt["packet_sha256"] != packet_sha256
        or pointer["packet_sha256"] != packet_sha256
        or pointer["normalized_context_sha256"] != receipt["normalized_context_sha256"]
    ):
        raise ValueError("material checkpoint role or packet differs")
    profile = launch.load_profile(profile_path)
    raw = (directory / "journal.jsonl").read_bytes()
    result = blind_journal(
        raw,
        profile,
        input_cap=requested[2] if enforce_token_caps else None,
        output_cap=requested[3] if enforce_token_caps else None,
    )
    process = strict_json((directory / "process.json").read_bytes())
    response = result.pop("response").encode()
    if (
        process["context"] != result["context"]
        or not pointer["captured_before_call_ns"] < process["started_ns"] < process["ended_ns"]
        or response != (directory / "response.bin").read_bytes()
    ):
        raise ValueError("material checkpoint terminal evidence differs")
    return (
        dict(
            **result,
            process=f"{process['pid']}/{process['started_ns']}",
            started_ns=process["started_ns"],
            ended_ns=process["ended_ns"],
            input_sha256=packet_sha256,
            output_sha256=raw_hash(response),
            journal_sha256=raw_hash(raw),
            backend="unattested",
        ),
        response,
    )


def verify_contexts(custody: Path, profile_path: Path, *, audit_continuation: bool = False) -> None:
    """Replay every external material-context pointer and bind it to actual journals."""
    pointers = list(custody.glob("*/context.json"))
    journals = list(custody.glob("*/journal.jsonl"))
    if not pointers or {p.parent for p in pointers} != {p.parent for p in journals}:
        raise ValueError("complete context/journal coverage required")
    expected_total = 0
    p = launch.load_profile(profile_path)
    seen = set()
    reference_candidate = p.id == launch.REFERENCE_PROFILE_ID
    uncapped = reference_candidate
    for path in pointers:
        pointer = strict_json(path.read_bytes())
        session = Path(pointer["session"])
        prefix = Path(p.scratch_root) / "material"
        assigned_profile = profile_path
        expected_identity = None
        if reference_candidate:
            from evalaware.blackbox import context_grammar_material as reference
            from evalaware.blackbox import context_reference_custody_v5 as continuation
            from evalaware.utils.paths import REPO_ROOT

            if custody in {
                REPO_ROOT / continuation.CUSTODY,
                REPO_ROOT / continuation.ASTRA_CUSTODY,
                REPO_ROOT / continuation.QUOTA_CUSTODY,
            }:
                expected, assigned_profile, expected_identity = continuation.assignment(
                    REPO_ROOT,
                    path.parent.name,
                    profile_path,
                    p,
                    astra=custody == REPO_ROOT / continuation.ASTRA_CUSTODY,
                    quota=custody == REPO_ROOT / continuation.QUOTA_CUSTODY,
                )
            else:
                expected, assigned_profile, expected_identity = reference.context_assignment(
                    custody, path.parent.name, profile_path, p
                )
            prefix = Path(p.scratch_root)
            if session != expected:
                raise ValueError("reference candidate context assignment differs")
        elif audit_continuation:
            from evalaware.blackbox.context_audit_continuation_v5 import CONTEXT_FOLDER
            from evalaware.blackbox.context_audit_prefix_v5 import (
                ASTRA_CUSTODY,
                SHARED_BANK_CUSTODIES,
                TAIL_CUSTODY,
                context_for,
            )

            slot = path.parent.name
            astra = custody.name == ASTRA_CUSTODY.name
            if custody.name in {path.name for path in SHARED_BANK_CUSTODIES}:
                uncapped = True
                expected = context_for(
                    Path(p.scratch_root),
                    slot,
                    tail=astra or custody.name == TAIL_CUSTODY.name,
                    astra=astra,
                )
                prefix = Path(p.scratch_root)
                if astra and slot.startswith("terra-"):
                    if slot in {"terra-0", "terra-1", "terra-2"}:
                        expected_identity = launch.SOL_FALLBACK
                    else:
                        expected_identity = launch.ASTRA_FALLBACK
                        assigned_profile = profile_path.with_name(
                            Path(launch.ASTRA_FALLBACK_PROFILE_PATH).name
                        )
            else:
                if slot.startswith(("terra-", "custodian-")):
                    prefix = prefix.with_name(CONTEXT_FOLDER)
                expected = prefix / "contexts" / slot
            if session != expected:
                raise ValueError("audit continuation context assignment differs")
        if not session.is_relative_to(prefix) or session.resolve() != session:
            raise ValueError("material context path changed")
        r = launch.verify(session, assigned_profile, pointer["receipt_sha256"])
        if (
            pointer["packet_sha256"] != r["packet_sha256"]
            or pointer["normalized_context_sha256"] != r["normalized_context_sha256"]
            or expected_identity is not None
            and (r["model"], r["effort"]) != expected_identity
        ):
            raise ValueError("context pointer identity changed")
        events = strict_json((path.parent / "process.json").read_bytes())
        checked = blind_journal(
            (path.parent / "journal.jsonl").read_bytes(),
            p,
            input_cap=None if uncapped else r["input_cap"],
            output_cap=None if uncapped else r["output_cap"],
        )
        if (
            checked["context"] != events["context"]
            or not pointer["captured_before_call_ns"] < events["started_ns"]
        ):
            raise ValueError("pre-call capture/context identity required")
        if (audit_continuation or reference_candidate) and checked["context"] in seen:
            raise ValueError("reused audit continuation context")
        seen.add(checked["context"])
        expected_total += launch.size(session)
    maximum = 42 if reference_candidate else 41
    if len(pointers) > maximum or expected_total > maximum * p.max_snapshot_bytes:
        raise ValueError("client-context total allocation")


def context_total(directory: Path) -> int:
    """Count assigned context data without following verified stock runtime aliases."""
    if not directory.exists():
        return 0
    if any(p.name != "contexts" for p in directory.iterdir()):
        raise ValueError("unexpected material client root")
    contexts = directory / "contexts"
    total = 0
    for session in contexts.iterdir():
        if not session.is_dir() or session.is_symlink():
            raise ValueError("assigned context directory required")
        total += launch.size(session)
    return total
