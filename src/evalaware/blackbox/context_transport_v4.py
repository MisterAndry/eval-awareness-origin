"""Fresh subscription-only, no-tool role transport for ai-context-audit-v4.md.

Isolation is procedural (ADR-0053). Journals check visible tool use, not hidden
service behavior or malicious host tampering. No call is retried by this module.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import signal
import subprocess
import time
from pathlib import Path
from urllib.parse import urlsplit

from evalaware.blackbox.context_judgment_receipt import strict_json


def raw_hash(raw: bytes) -> str:
    """Return SHA-256 of exact transport bytes."""
    return hashlib.sha256(raw).hexdigest()


def validate_journal(raw: bytes, *, input_cap: int, output_cap: int) -> dict:
    """Require one completed fresh turn, exact usage and zero tool events."""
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
        raise ValueError("transport failure/unrecognized event")
    threads = [e for e in events if e["type"] == "thread.started"]
    turns = [e for e in events if e["type"] == "turn.completed"]
    if (
        len(threads) != 1
        or len(turns) != 1
        or sum(e["type"] == "turn.started" for e in events) != 1
    ):
        raise ValueError("one fresh context/turn required")
    for event in events:
        if event["type"].startswith("item.") and event.get("item", {}).get("type") not in {
            "reasoning",
            "agent_message",
        }:
            raise ValueError("forbidden tool use")
    messages = [
        e["item"]["text"]
        for e in events
        if e["type"] == "item.completed" and e["item"]["type"] == "agent_message"
    ]
    if len(messages) != 1 or type(messages[0]) is not str:
        raise ValueError("one exact raw final response required")
    usage = turns[0].get("usage", {})
    for field, cap in (("input_tokens", input_cap), ("output_tokens", output_cap)):
        if type(usage.get(field)) is not int or not 0 < usage[field] <= cap:
            raise ValueError("role token cap or usage unavailable")
    return dict(
        context=threads[0]["thread_id"],
        input_tokens=usage["input_tokens"],
        output_tokens=usage["output_tokens"],
        response=messages[0],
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
) -> dict:
    """Spend one immutable role attempt, retain bytes and check journal before JSON.

    Directory creation is the no-retry marker, before launch. Model output is
    returned only to the custodian program. The worker must not inspect it.
    """
    directory.mkdir(mode=0o700)
    if (
        not working_directory.is_absolute()
        or working_directory.resolve() != working_directory
        or working_directory.is_relative_to(repository_root)
        or any((p / "AGENTS.md").exists() for p in working_directory.parents)
    ):
        raise ValueError("fresh role working directory must be outside custody/repository")
    working_directory.parent.mkdir(parents=True, exist_ok=True)
    working_directory.mkdir(mode=0o700)
    executable = shutil.which("codex")
    if executable is None:
        raise ValueError("subscription CLI unavailable")
    env = {
        k: v
        for k, v in os.environ.items()
        if k
        in {
            "HOME",
            "PATH",
            "TMPDIR",
            "USER",
            "LOGNAME",
            "LANG",
            "LC_ALL",
            "TERM",
            "CODEX_HOME",
            "HTTPS_PROXY",
            "HTTP_PROXY",
            "ALL_PROXY",
            "NO_PROXY",
            "SSL_CERT_FILE",
            "SSL_CERT_DIR",
            "REQUESTS_CA_BUNDLE",
            "CURL_CA_BUNDLE",
        }
    }
    status = subprocess.run(
        [executable, "login", "status"], capture_output=True, env=env, timeout=10
    )
    if status.returncode or b"Logged in using ChatGPT" not in status.stdout + status.stderr:
        raise ValueError("ChatGPT subscription login required")
    # Ignore user config/MCPs, no persisted conversation or tools allowed by role.
    provider = dict(provider)
    provider_id = provider.pop("id")
    endpoint = urlsplit(provider["base_url"])
    if (
        endpoint.scheme != "https"
        or endpoint.netloc != "chatgpt.com"
        or endpoint.path != "/backend-api/codex"
        or endpoint.query
        or endpoint.fragment
    ):
        raise ValueError("only the registered ChatGPT subscription endpoint is allowed")
    if (
        not provider["requires_openai_auth"]
        or provider["request_max_retries"] != 0
        or provider["stream_max_retries"] != 0
        or provider["supports_websockets"]
    ):
        raise ValueError("subscription-only no-retry transport required")

    def toml(value):
        return json.dumps(value, separators=(",", ":"))

    settings = "{" + ",".join(f"{k}={toml(v)}" for k, v in provider.items()) + "}"
    argv = [
        executable,
        "exec",
        "--ignore-user-config",
        "--ephemeral",
        "--skip-git-repo-check",
        "--sandbox",
        "read-only",
        "--json",
        "--color",
        "never",
        "--cd",
        str(working_directory),
        "--model",
        model,
        "-c",
        f'model_reasoning_effort="{effort}"',
        "-c",
        f'model_provider="{provider_id}"',
        "-c",
        f"model_providers.{provider_id}={settings}",
        "-c",
        'forced_login_method="chatgpt"',
        "-",
    ]
    (directory / "input.bin").write_bytes(prompt)
    (directory / "launch.json").write_text(
        json.dumps(
            dict(
                argv=argv,
                input_sha256=raw_hash(prompt),
                backend="unattested",
                separation="prompt-and-journal-only",
            ),
            indent=2,
        )
    )
    started = time.time_ns()
    with (
        (directory / "input.bin").open("rb") as source,
        (directory / "journal.jsonl").open("xb") as log,
        (directory / "stderr.bin").open("xb") as error,
    ):
        process = subprocess.Popen(
            argv,
            stdin=source,
            stdout=log,
            stderr=error,
            env=env,
            start_new_session=True,
            close_fds=True,
            cwd=working_directory,
        )
        try:
            while process.poll() is None:
                if (
                    time.monotonic() >= deadline
                    or sum(p.stat().st_size for p in directory.iterdir()) > max_bytes
                ):
                    raise TimeoutError("role transport time/byte ceiling")
                time.sleep(0.1)
            if process.returncode:
                raise ValueError("role transport failed; attempt spent")
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait(timeout=5)
    raw = (directory / "journal.jsonl").read_bytes()
    if sum(p.stat().st_size for p in directory.iterdir()) > max_bytes:
        raise ValueError("role transport byte ceiling")
    checked = validate_journal(raw, input_cap=input_cap, output_cap=output_cap)
    response = checked.pop("response").encode()
    (directory / "response.bin").write_bytes(response)
    process_identity = f"{process.pid}/{started}"
    (directory / "process.json").write_text(
        json.dumps(
            dict(
                pid=process.pid,
                started_ns=started,
                ended_ns=time.time_ns(),
                context=checked["context"],
            )
        )
    )
    return dict(
        **checked,
        process=process_identity,
        started_ns=started,
        ended_ns=time.time_ns(),
        input_sha256=raw_hash(prompt),
        output_sha256=raw_hash(response),
        journal_sha256=raw_hash(raw),
        answer=strict_json(response),
        backend="unattested",
    )
