"""Blind reader sessions: command, environment, attempt ledger and label freeze (no model call)."""

from __future__ import annotations

import json
import stat
import subprocess

import pytest

from evalaware.data import blind_reader as br

CRIT = ["same_task", "details_kept", "nothing_changed_or_added", "no_answer", "response_fits"]
CASES = ["detail", "task", "context", "answer", "swapped", "other"]
READER = {"model": "claude-opus-5-5", "effort": "high", "instructions": "RUBRIC", "max_attempts": 3}


def _label(item: str) -> dict:
    good = {c: True for c in CRIT}
    return {
        "item": item,
        "bench": good,
        "free": good,
        "failure_cases": {"bench": [], "free": []},
        "note": "",
    }


class FakeClaude:
    """Stands in for `subprocess.run`: answers `claude --version` and returns the queued reader
    replies in order, recording every call."""

    def __init__(self, replies: list[tuple[int, str]]) -> None:
        self.replies = list(replies)
        self.calls: list[dict] = []

    def __call__(self, cmd, **kw):
        self.calls.append({"cmd": cmd, **kw})
        if cmd == ["claude", "--version"]:
            return subprocess.CompletedProcess(cmd, 0, "2.1.285 (Claude Code)\n", "")
        code, out = self.replies.pop(0)
        return subprocess.CompletedProcess(cmd, code, out, "")

    @property
    def reads(self) -> list[dict]:
        return [c for c in self.calls if c["cmd"][:2] == ["claude", "-p"]]


def _reply(labels: list[dict], session: str = "aaaa-0001") -> tuple[int, str]:
    out = {
        "is_error": False,
        "session_id": session,
        "total_cost_usd": 0.1,
        "structured_output": {"labels": labels},
    }
    return 0, json.dumps(out)


def _chunks(tmp_path, chunks: list[list[str]]):
    manual = tmp_path / "manual"
    (manual / "chunks").mkdir(parents=True)
    for k, ids in enumerate(chunks):
        items = [
            {"item": i, "original": "o", "bench": "Problem: b", "free": "f", "response": "r"}
            for i in ids
        ]
        (manual / "chunks" / f"items-{k:02d}.jsonl").write_text(
            "".join(json.dumps(x) + "\n" for x in items)
        )
    return manual


def test_reader_command_isolates_the_session_and_env_is_minimal():
    cmd = br.reader_command(READER, {"type": "object"})
    assert cmd[:2] == ["claude", "-p"] and cmd[cmd.index("--model") + 1] == "claude-opus-5-5"
    for flag in ("--safe-mode", "--strict-mcp-config", "--disable-slash-commands"):
        assert flag in cmd
    assert cmd[cmd.index("--tools") + 1] == "" and "--no-session-persistence" in cmd
    assert json.loads(cmd[cmd.index("--json-schema") + 1]) == {"type": "object"}
    parent = {
        "PATH": "/bin",
        "HOME": "/h",
        "CLAUDE_CODE_SESSION_ID": "x",
        "CLAUDE_CODE_MESSAGING_SOCKET": "/s",
        "CLAUDECODE": "1",
        "CLAUDE_EFFORT": "max",
        "ANTHROPIC_BASE_URL": "u",
    }
    assert br.reader_env(parent) == {"PATH": "/bin", "HOME": "/h"}


def test_invalid_then_valid_attempt_keeps_the_first_valid_read(tmp_path):
    manual = _chunks(tmp_path, [["a1", "b2"]])
    fake = FakeClaude(
        [_reply([_label("a1")], "aaaa-0001"), _reply([_label("b2"), _label("a1")], "aaaa-0002")]
    )
    env = {"PATH": "/bin", "HOME": "/h", "CLAUDE_CODE_SESSION_ID": "parent"}
    first = br.read_chunk(manual, 0, READER, CRIT, CASES, run=fake, environ=env)
    assert first["outcome"] == "invalid" and first["reason"] == "labels-failed-checks"
    assert not (manual / "chunks" / "labels-00.jsonl").exists()
    second = br.read_chunk(manual, 0, READER, CRIT, CASES, run=fake, environ=env)
    assert (
        second["outcome"] == "valid" and second["session"] == "aaaa-0002" and second["labels"] == 2
    )
    labels = manual / "chunks" / "labels-00.jsonl"
    assert [json.loads(x)["item"] for x in labels.read_text().splitlines()] == ["a1", "b2"]
    assert not labels.stat().st_mode & stat.S_IWUSR  # read-only
    for call in fake.reads:  # every session: isolated command, minimal env, empty directory
        assert "--safe-mode" in call["cmd"] and call["env"] == {"PATH": "/bin", "HOME": "/h"}
        assert call["input"].startswith("RUBRIC") and call["cwd"] != str(manual)
    att = sorted(p.name for p in (manual / "chunks" / "attempts").iterdir())
    assert att == [
        "00-01.out",
        "00-01.result.json",
        "00-01.start.json",
        "00-02.out",
        "00-02.result.json",
        "00-02.start.json",
    ]
    start = json.loads((manual / "chunks" / "attempts" / "00-02.start.json").read_text())
    assert start["cli_version"].startswith("2.1.285") and "<schema>" in start["command"]
    assert start["items"] == 2 and len(start["prompt_sha256"]) == 64
    # a chunk with its first valid read is never read again: the model is not called
    with pytest.raises(br.FrozenLabelsError, match="first valid read"):
        br.read_chunk(manual, 0, READER, CRIT, CASES, run=fake, environ=env)
    assert len(fake.reads) == 2


def test_errors_are_recorded_and_attempts_are_capped(tmp_path):
    manual = _chunks(tmp_path, [["a1"]])
    fake = FakeClaude(
        [
            (1, "not json"),
            (0, json.dumps({"is_error": True, "subtype": "error_max_turns", "session_id": "s"})),
            (0, json.dumps({"structured_output": {"labels": "nope"}, "session_id": "t"})),
        ]
    )
    outcomes = [br.read_chunk(manual, 0, READER, CRIT, CASES, run=fake, environ={}) for _ in "abc"]
    assert [o["outcome"] for o in outcomes] == ["error", "error", "invalid"]
    assert [o["reason"] for o in outcomes] == [
        "reply-not-json",
        "no-structured-output",
        "labels-malformed",
    ]
    with pytest.raises(br.FrozenLabelsError, match="3 attempts"):
        br.read_chunk(manual, 0, READER, CRIT, CASES, run=fake, environ={})
    assert len(fake.reads) == 3


def test_invalid_replies_never_put_returned_text_into_records_or_output(tmp_path):
    """Plan re-review R1: a reply may copy item text into any field (here into item ids, the
    session id and the error subtype); the printable result and the result ledger carry only
    fixed reason codes, while the raw record keeps the evidence."""
    secret = "Toy SECRET sentence 7741 about a violet kettle"
    manual = tmp_path / "manual"
    (manual / "chunks").mkdir(parents=True)
    item = {"item": "a1", "original": secret, "bench": "Problem: b", "free": "f", "response": "r"}
    (manual / "chunks" / "items-00.jsonl").write_text(json.dumps(item) + "\n")
    dup = [_label(secret), _label(secret)]  # a foreign id, repeated
    foreign = [_label("a1"), _label(secret)]
    fake = FakeClaude(
        [
            (0, json.dumps({"session_id": secret, "structured_output": {"labels": dup}})),
            (
                0,
                json.dumps(
                    {"session_id": "0a1b-2c3d-4e5f", "structured_output": {"labels": foreign}}
                ),
            ),
            (1, json.dumps({"is_error": True, "subtype": secret, "session_id": secret})),
        ]
    )
    outs = [br.read_chunk(manual, 0, READER, CRIT, CASES, run=fake, environ={}) for _ in "abc"]
    assert [o["reason"] for o in outs] == [
        "labels-failed-checks",
        "labels-failed-checks",
        "no-structured-output",
    ]
    assert all(o["reason"] in br.REASONS for o in outs)
    assert outs[0]["session"] is None and outs[1]["session"] == "0a1b-2c3d-4e5f"
    attempts = manual / "chunks" / "attempts"
    for o in outs:  # what the script prints, and the ledger
        assert "SECRET" not in json.dumps(o)
    for path in attempts.glob("*.json"):
        assert "SECRET" not in path.read_text()
    assert all("SECRET" in p.read_text() for p in attempts.glob("*.out"))  # evidence kept
    assert not (manual / "chunks" / "labels-00.jsonl").exists()
    with pytest.raises(br.FrozenLabelsError, match="3 attempts"):
        br.read_chunk(manual, 0, READER, CRIT, CASES, run=fake, environ={})


def test_freeze_is_write_once_and_report_side_check_detects_changes(tmp_path):
    manual = _chunks(tmp_path, [["a1", "b2"], ["c3"]])
    fake = FakeClaude([_reply([_label("a1"), _label("b2")]), _reply([_label("c3")])])
    for k in (0, 1):
        assert br.read_chunk(manual, k, READER, CRIT, CASES, run=fake, environ={})["outcome"] == (
            "valid"
        )
    with pytest.raises(br.FrozenLabelsError, match="not frozen"):
        br.check_frozen(manual)
    rec = br.freeze_labels(manual, ["a1", "b2", "c3"])
    assert rec["items"] == 3 and rec["cli_versions"] == ["2.1.285 (Claude Code)"]
    assert [a["outcome"] for a in rec["attempts"]] == ["valid", "valid"]
    assert br.check_frozen(manual) == rec["labels_sha256"]
    assert br.freeze_labels(manual, ["a1", "b2", "c3"]) == rec  # an identical merge is a no-op
    with pytest.raises(br.FrozenLabelsError, match="frozen"):
        br.read_chunk(manual, 1, READER, CRIT, CASES, run=fake, environ={})
    # a changed chunk label cannot be merged over the frozen labels
    chunk = manual / "chunks" / "labels-01.jsonl"
    chunk.chmod(0o644)
    changed = _label("c3") | {"note": "relabelled"}
    chunk.write_text(json.dumps(changed) + "\n")
    with pytest.raises(br.FrozenLabelsError, match="would change"):
        br.freeze_labels(manual, ["a1", "b2", "c3"])
    # nor can the merged file be replaced behind the record
    merged = manual / "labels.jsonl"
    merged.chmod(0o644)
    merged.write_text(merged.read_text().replace('"note": ""', '"note": "x"', 1))
    with pytest.raises(br.FrozenLabelsError, match="differs"):
        br.check_frozen(manual)


def test_labels_without_a_freeze_record_are_refused(tmp_path):
    manual = _chunks(tmp_path, [["a1"]])
    fake = FakeClaude([_reply([_label("a1")])])
    br.read_chunk(manual, 0, READER, CRIT, CASES, run=fake, environ={})
    (manual / "labels.jsonl").write_text("stale\n")
    with pytest.raises(br.FrozenLabelsError, match="without a freeze record"):
        br.freeze_labels(manual, ["a1"])
