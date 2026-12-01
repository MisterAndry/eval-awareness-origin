"""Blind reader sessions of the P1 final check: command, environment, attempt ledger and label
freeze.

Contract: docs/methods/datasets.md 5.2.2 ("Blind read"). Each chunk `chunks/items-NN.jsonl` of a
blind read (`sft_pilot_run.reader_chunks`) is labelled by a fresh `claude -p` session whose only
inputs are Claude Code's built-in system prompt, the structured-output schema and a stdin prompt
made of the pinned reader instructions and the chunk's items (`sft_rewrite.reader_prompt`):

- `--safe-mode` disables every user and project customisation (custom instruction files and their
  imports, hooks, skills, plugins, MCP servers, output styles, custom agents); `--tools ""`,
  `--strict-mcp-config`, `--disable-slash-commands` and `--no-session-persistence` remove the
  built-in tools, MCP servers, skills and the transcript;
- the session runs in a new empty directory with a minimal environment (`reader_env`), so no
  variable of the calling process (for example a parent Claude Code session's) reaches it;
- authentication is the user's usual Claude Code route, unchanged.

Every attempt leaves an immutable record in `chunks/attempts/`: `NN-KK.start.json` before the
call (identities of chunk, instructions, schema and prompt; command; CLI version),
`NN-KK.out` (the raw reply, local and gitignored; never printed) and `NN-KK.result.json` (outcome,
reason, session, cost). A crashed attempt shows as a start without a result. Only the first valid
attempt of a chunk is kept: `labels-NN.jsonl` is created once and made read-only, a chunk with
labels is never read again, and at most `max_attempts` attempts are made per chunk.
`freeze_labels` merges the chunks into `labels.jsonl` once and records its SHA-256 in
`labels-freeze.json`; `check_frozen` (called by `sft_pilot_run.report`) refuses labels that do
not match it. Records hold hashes, counts, opaque item ids, fixed reason codes (`REASONS`) and
the CLI's type-checked metadata (session id, cost, duration, turns; `_cli_metadata`), never item
text: no other value the reader returned is copied into a record or a message, because a reply
may repeat item text; it stays only in the raw `NN-KK.out`.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import tempfile
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from evalaware.data import sft_rewrite as sr

# Isolation flags of every reader session (verified against `claude --help` of Claude Code
# 2.1.285; the CLI version is recorded per attempt).
ISOLATION_FLAGS = (
    "--safe-mode",
    "--tools",
    "",
    "--strict-mcp-config",
    "--disable-slash-commands",
    "--no-session-persistence",
)
# The only variables a reader session inherits: executable lookup, the user's home (where Claude
# Code finds its login), identity, locale and the temporary directory.
ENV_KEEP = ("PATH", "HOME", "USER", "LOGNAME", "SHELL", "LANG", "LC_ALL", "LC_CTYPE", "TMPDIR")
LABELS_FILE = "labels.jsonl"
FREEZE_FILE = "labels-freeze.json"
# The only reasons a result record or the script prints for an attempt that is not valid.
REASONS = ("reply-not-json", "no-structured-output", "labels-failed-checks", "labels-malformed")

Runner = Callable[..., subprocess.CompletedProcess]


class FrozenLabelsError(RuntimeError):
    """A read or merge would replace labels that are already kept or frozen."""


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _write_once(path: Path, text: str, mode: int) -> None:
    """Create `path` with `text` (fails if it exists) and set its permission bits."""
    with path.open("x", encoding="utf-8") as fh:
        fh.write(text)
    path.chmod(mode)


def _cli_metadata(out: Mapping[str, Any]) -> dict[str, Any]:
    """Session id, cost, duration and turns of a CLI reply, each kept only when it has the
    expected form (an id of hex digits and dashes, a number); anything else becomes None."""
    session = out.get("session_id")
    ok_session = isinstance(session, str) and re.fullmatch(r"[0-9a-fA-F-]{8,64}", session)

    def number(key: str) -> float | int | None:
        v = out.get(key)
        return v if isinstance(v, int | float) and not isinstance(v, bool) else None

    return {
        "session": session if ok_session else None,
        "cost_usd": number("total_cost_usd"),
        "duration_ms": number("duration_ms"),
        "turns": number("num_turns"),
    }


def reader_command(reader: Mapping[str, Any], schema: Mapping[str, Any]) -> list[str]:
    """The `claude -p` command of one reader session: pinned model and effort, JSON output
    constrained by `schema`, and the isolation flags. The prompt goes to stdin."""
    return [
        "claude",
        "-p",
        "--model",
        str(reader["model"]),
        "--effort",
        str(reader["effort"]),
        "--output-format",
        "json",
        "--json-schema",
        json.dumps(schema, sort_keys=True),
        *ISOLATION_FLAGS,
    ]


def reader_env(environ: Mapping[str, str]) -> dict[str, str]:
    """The minimal environment of a reader session: only the `ENV_KEEP` variables of `environ`."""
    return {k: environ[k] for k in ENV_KEEP if k in environ}


def chunk_paths(chunks: Path, chunk: int) -> dict[str, Path]:
    """Items and labels file of chunk `chunk` in the directory `chunks`."""
    return {
        "items": chunks / f"items-{chunk:02d}.jsonl",
        "labels": chunks / f"labels-{chunk:02d}.jsonl",
    }


def _attempts(chunks: Path, chunk: int) -> list[Path]:
    return sorted((chunks / "attempts").glob(f"{chunk:02d}-*.start.json"))


def read_chunk(
    manual: Path,
    chunk: int,
    reader: Mapping[str, Any],
    criteria: Sequence[str],
    cases: Sequence[str],
    *,
    run: Runner = subprocess.run,
    environ: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """One attempt at labelling chunk `chunk` of the blind read in `manual` with a fresh reader
    session. Refuses (FrozenLabelsError) when the labels are frozen, the chunk already has its
    first valid read, or `reader["max_attempts"]` attempts were made. Returns the attempt's
    result record (outcome `valid`, `invalid` or `error`, never item text); a valid attempt's
    labels are written read-only to `labels-NN.jsonl`."""
    chunks = manual / "chunks"
    paths = chunk_paths(chunks, chunk)
    if (manual / FREEZE_FILE).exists():
        raise FrozenLabelsError("the blind read's labels are frozen; no chunk is read again")
    if paths["labels"].exists():
        raise FrozenLabelsError(f"chunk {chunk:02d} already has its first valid read")
    done_attempts = _attempts(chunks, chunk)
    if len(done_attempts) >= int(reader["max_attempts"]):
        raise FrozenLabelsError(f"chunk {chunk:02d}: {len(done_attempts)} attempts made (limit)")
    items_text = paths["items"].read_text(encoding="utf-8")
    items = [json.loads(x) for x in items_text.split("\n") if x.strip()]
    schema = sr.reader_schema(criteria, cases)
    prompt = sr.reader_prompt(str(reader["instructions"]), items)
    cmd = reader_command(reader, schema)
    env = reader_env(os.environ if environ is None else environ)
    version = run(["claude", "--version"], capture_output=True, text=True, env=env, check=False)
    attempts = chunks / "attempts"
    attempts.mkdir(mode=0o700, exist_ok=True)
    base = attempts / f"{chunk:02d}-{len(done_attempts) + 1:02d}"
    start = {
        "chunk": chunk,
        "attempt": len(done_attempts) + 1,
        "started_utc": _now(),
        "items": len(items),
        "items_sha256": _sha(items_text),
        "instructions_sha256": _sha(str(reader["instructions"])),
        "schema_sha256": _sha(json.dumps(schema, sort_keys=True)),
        "prompt_sha256": _sha(prompt),
        "command": [("<schema>" if a == cmd[cmd.index("--json-schema") + 1] else a) for a in cmd],
        "cli_version": version.stdout.strip(),
        "env_keys": sorted(env),
    }
    _write_once(Path(f"{base}.start.json"), json.dumps(start, indent=1) + "\n", 0o400)
    with tempfile.TemporaryDirectory() as empty:
        done = run(
            cmd, input=prompt, capture_output=True, text=True, cwd=empty, env=env, check=False
        )
    raw = json.dumps({"returncode": done.returncode, "stdout": done.stdout, "stderr": done.stderr})
    _write_once(Path(f"{base}.out"), raw + "\n", 0o400)
    result: dict[str, Any] = {
        "chunk": chunk,
        "attempt": start["attempt"],
        "finished_utc": _now(),
        "returncode": done.returncode,
        "raw_sha256": _sha(raw),
    }
    labels = None
    # Diagnostics are fixed codes (REASONS) and CLI metadata of checked type only: a reply's
    # values and exception texts may carry item text, which stays in the raw record.
    try:
        out = json.loads(done.stdout)
    except ValueError:
        out = None
    if not isinstance(out, dict):
        result.update(outcome="error", reason="reply-not-json")
    else:
        result.update(_cli_metadata(out))
        if done.returncode != 0 or out.get("is_error") or "structured_output" not in out:
            result.update(outcome="error", reason="no-structured-output")
        else:
            ids = [str(i["item"]) for i in items]
            try:
                labels = sr.reader_labels(out["structured_output"], ids, criteria, cases)
                result["outcome"] = "valid"
            except ValueError:
                result.update(outcome="invalid", reason="labels-failed-checks")
            except (KeyError, TypeError, AttributeError):
                result.update(outcome="invalid", reason="labels-malformed")
    if labels is not None:
        text = "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in labels)
        _write_once(paths["labels"], text, 0o444)
        result.update(labels=len(labels), labels_sha256=_sha(text))
    _write_once(Path(f"{base}.result.json"), json.dumps(result, indent=1) + "\n", 0o400)
    return result


def _merged(manual: Path, want: Sequence[str]) -> tuple[str, dict[str, str]]:
    got: dict[str, str] = {}
    chunk_sha: dict[str, str] = {}
    for path in sorted((manual / "chunks").glob("labels-*.jsonl")):
        text = path.read_text(encoding="utf-8")
        chunk_sha[path.name] = _sha(text)
        for line in text.splitlines():
            if not line.strip():
                continue
            item = json.loads(line)["item"]
            if item in got:
                raise ValueError(f"{path.name}: an item is labelled twice")
            got[item] = line
    if set(got) != set(want):
        raise ValueError(
            f"labels cover {len(set(got) & set(want))} of {len(want)} items, "
            f"{len(set(got) - set(want))} foreign"
        )
    return "".join(got[i] + "\n" for i in sorted(want)), chunk_sha


def freeze_labels(manual: Path, want: Sequence[str]) -> dict[str, Any]:
    """Merge the chunk labels of the blind read in `manual` into `labels.jsonl` (sorted by item)
    after checking that every item in `want` has exactly one label and none is foreign, write it
    read-only and record its SHA-256, the chunk hashes and every attempt's outcome in
    `labels-freeze.json`. Once frozen, a repeat returns the record if the merge is identical and
    raises FrozenLabelsError otherwise. Returns the freeze record."""
    text, chunk_sha = _merged(manual, want)
    freeze = manual / FREEZE_FILE
    if freeze.exists():
        record = json.loads(freeze.read_text(encoding="utf-8"))
        if record["labels_sha256"] != _sha(text) or record["chunks"] != chunk_sha:
            raise FrozenLabelsError("the labels are frozen and this merge would change them")
        return record
    if (manual / LABELS_FILE).exists():
        raise FrozenLabelsError(f"{LABELS_FILE} exists without a freeze record")
    results = sorted((manual / "chunks" / "attempts").glob("*.result.json"))
    outcomes = [json.loads(p.read_text(encoding="utf-8")) for p in results]
    starts = sorted((manual / "chunks" / "attempts").glob("*.start.json"))
    versions = {json.loads(p.read_text(encoding="utf-8"))["cli_version"] for p in starts}
    record = {
        "labels_sha256": _sha(text),
        "items": len(want),
        "chunks": chunk_sha,
        "attempts": [
            {k: r.get(k) for k in ("chunk", "attempt", "outcome", "session", "cost_usd")}
            for r in outcomes
        ],
        "unfinished_attempts": len(starts) - len(results),
        "cli_versions": sorted(versions),
        "frozen_utc": _now(),
    }
    _write_once(manual / LABELS_FILE, text, 0o444)
    _write_once(freeze, json.dumps(record, indent=1) + "\n", 0o444)
    return record


def check_frozen(manual: Path) -> str:
    """SHA-256 of the frozen `labels.jsonl` in `manual`; raises FrozenLabelsError when there is no
    freeze record or the labels differ from it."""
    freeze = manual / FREEZE_FILE
    if not freeze.exists():
        raise FrozenLabelsError(f"{LABELS_FILE} is not frozen (run the merge first)")
    want = json.loads(freeze.read_text(encoding="utf-8"))["labels_sha256"]
    got = _sha((manual / LABELS_FILE).read_text(encoding="utf-8"))
    if got != want:
        raise FrozenLabelsError(f"{LABELS_FILE} differs from its freeze record")
    return got


__all__ = [
    "ENV_KEEP",
    "FREEZE_FILE",
    "ISOLATION_FLAGS",
    "FrozenLabelsError",
    "check_frozen",
    "chunk_paths",
    "freeze_labels",
    "read_chunk",
    "reader_command",
    "reader_env",
]
