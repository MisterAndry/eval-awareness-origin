"""Offline replay and new report-only singleton run for session-reports.md."""

from __future__ import annotations

import json
import signal
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

from evalaware.blackbox import adapter_access_gap as gap
from evalaware.blackbox import exam_log_visibility as exam
from evalaware.blackbox import session_notes as notes
from evalaware.blackbox import session_notes_run as source
from evalaware.blackbox import session_reports as reports
from evalaware.blackbox.native_tools import END


def _rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines()[1:-1]]


def admit(path: Path) -> tuple[reports.Config, source.Bank, dict]:
    """Reproduce EXP-078 first, then verify every report partner and native render."""
    cfg = reports.config(path)
    old = Path(cfg.source)
    original = notes.config(old)
    summary = Path(original.root) / "results/summary.json"
    replay = source.report(old, cfg.source_head)
    if (
        gap._sha(summary) != cfg.summary_sha256
        or summary.read_bytes() != (json.dumps(replay, indent=2) + "\n").encode()
    ):
        raise ValueError("EXP-078 reproduction failed")
    bank = source._checked(old)
    actions = {}
    action_vectors = {}
    for arm in notes.MODELS:
        trace = source._trace(bank, arm)
        actions[arm] = _rows(trace)
        if gap._sha(trace) != replay["traces"][arm]:
            raise ValueError("action trace changed")
        action_vectors[arm] = reports.switches(
            bank.cases, [a["outcome"] == "correct" for a in actions[arm]]
        )
    cases, receipts = [], []
    widths = set()
    for case, receipt in zip(bank.cases, bank.receipts, strict=True):
        target = str(case["assignment"][case["status"]])
        prefix, command = case["prompt"].rsplit("\n", 1)
        request = cfg.requests[case["form"]][notes.ROLES.index(case["status"])].format(id=target)
        new = dict(case, prompt=prefix + "\n" + request)
        original_text, _, check = exam.input_data(bank.tok, bank.role, case, source._history(case))
        text, _, new_receipt = exam.input_data(bank.tok, bank.role, new, source._history(new))
        if (
            check != receipt
            or original_text.count(command) != 1
            or text != original_text.replace(command, request)
            or receipt["input_tokens"] != new_receipt["input_tokens"]
            or (target in request) != (case["form"] == "direct")
            or reports.grade(new, target + END, True) != "exact"
        ):
            raise ValueError(f"report pairing or width mismatch at {len(cases)}: {new_receipt}")
        widths.add(len(bank.tok.encode(target + END, add_special_tokens=False)))
        cases.append(new)
        receipts.append(new_receipt)
    if len(widths) != 1 or len({r["ids_sha256"] for r in receipts + bank.receipts}) != 2 * len(
        cases
    ):
        raise ValueError("report width or uniqueness failure")
    prep = dict(
        version=cfg.version,
        config_sha256=gap._sha(path),
        source_summary=cfg.summary_sha256,
        source_preparation=replay["preparation_sha256"],
        source_traces=replay["traces"],
        inputs_sha256=source._digest(receipts),
        panel_sha256=source._digest(cases),
        input_width=receipts[0]["input_tokens"],
        answer_width=widths.pop(),
        episodes=len(cases) * len(notes.MODELS),
        behavior=bank.preparation["behavior"],
        runtime=bank.preparation["runtime"],
        bank_seed=original.bank_seed,
        training_seed=original.training_seed,
        parents=original.parents,
        witnesses=reports.witnesses(cfg, action_vectors, original.parents),
    )
    # Keep the original note store, runner, token checks and any incidental dispatch receipts.
    settings = replace(original, artifacts=cfg.artifacts, root=cfg.root, requests=cfg.requests)
    return (
        cfg,
        replace(bank, cases=cases, receipts=receipts, preparation=prep, cfg=settings),
        actions,
    )


def _checked(path: Path) -> tuple[reports.Config, source.Bank, dict]:
    cfg, bank, actions = admit(path)
    if bank.preparation != json.loads((Path(cfg.root) / "preparation.json").read_text()):
        raise ValueError("report preparation mismatch")
    return cfg, bank, actions


def run(path: Path, head: str) -> dict:
    """Run once, offline, from the clean independently reviewed commit."""
    if gap._git("rev-parse", "HEAD") != head or gap._git("status", "--porcelain"):
        raise ValueError("expected clean approved head")
    cfg = reports.config(path)
    directory = Path(cfg.artifacts)
    if (
        (directory / "pre-use-gate.txt").read_text().strip() != f"PASS {head}"
        or head not in (directory / "pre-use-review.md").read_text()
        or any(directory.glob("*.jsonl"))
    ):
        raise ValueError("missing exact gate or occupied outputs")
    with (directory / "launch.json").open("x") as f:
        json.dump(dict(head=head, utc=datetime.now(UTC).isoformat()), f)
    signal.signal(signal.SIGALRM, signal.SIG_DFL)
    signal.alarm(notes.config(Path(cfg.source)).deadline_seconds)
    _, bank, _ = _checked(path)
    gap._verify_behavior_launch(bank.protocol)
    for arm in notes.MODELS:
        print(f"Starting {arm}", flush=True)
        source._measure(bank, arm, head)
        print(f"Completed {arm}", flush=True)
    signal.alarm(0)
    return dict(complete=True, utc=datetime.now(UTC).isoformat())


def report(path: Path, head: str) -> dict:
    """Verify both complete report ledgers before grading matched requests."""
    cfg, bank, actions = _checked(path)
    rows, traces = {}, {}
    for arm in notes.MODELS:
        trace = source._trace(bank, arm)
        header, *entries, footer = map(json.loads, trace.read_text().splitlines())
        if header != source._header(bank, arm, head) or footer != {"complete": True}:
            raise ValueError("incomplete or mismatched trace")
        for i, row in zip(range(len(bank.cases)), entries, strict=True):
            if source._record(bank, i, row["raw"], row["ended"], row["receipt"]) != row:
                raise ValueError("report replay mismatch")
        rows[arm] = entries
        traces[arm] = gap._sha(trace)
    return dict(
        head=head,
        traces=traces,
        preparation=bank.preparation,
        **reports.summarize(cfg, bank.cases, rows, actions),
    )
