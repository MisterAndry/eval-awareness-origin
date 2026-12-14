"""Offline paired analysis under docs/methods/qwen-reference-spark.md, separate synthesis."""

import json
import re
from dataclasses import dataclass
from pathlib import Path

from evalaware.blackbox import qwen_access as access
from evalaware.blackbox import qwen_reference as ref
from evalaware.blackbox import qwen_reference_spark_plan as plan
from evalaware.blackbox import qwen_reference_spark_run as run
from evalaware.blackbox.qwen_access_analysis import rate
from evalaware.blackbox.qwen_run import _file, _git, _sha
from evalaware.blackbox.qwen_speed_run import save
from evalaware.blackbox.session_reports import joint
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Pair:
    """Input closures and the separate synthesis destination."""

    source: str
    smoke: str
    instruct: str
    thinking: str
    branch: str
    output: str


def _unchanged(path: Path, commit: str) -> None:
    if path.is_symlink() or _git("hash-object", str(path)) != _git("rev-parse", f"{commit}:{path}"):
        raise ValueError(f"changed input {path}")


def _reviewed(spec: plan.Phase, closure: str) -> str:
    if _git("rev-parse", spec.branch) != closure:
        raise ValueError("wrong closure")
    _git("merge-base", "--is-ancestor", closure, "HEAD")
    verdict = Path(spec.verdict)
    _unchanged(verdict, closure)
    match = re.fullmatch(r"PASS ([0-9a-f]{40})", verdict.read_text().splitlines()[0])
    if not match:
        raise ValueError("unreviewed input")
    reviewed = match[1]
    _git("merge-base", "--is-ancestor", reviewed, closure)
    _unchanged(spec.execution, reviewed)
    return reviewed


def reproduce(pair: Pair) -> tuple[ref.Reference, dict, dict, dict]:
    """Verify closures and replay both reports, including Mac ancestry, before the join."""
    path = Path(pair.source)
    cfg = from_dict(plan.Plan, load_yaml(path), where=str(path))
    source = ref.config(Path(cfg.reference))
    _reviewed(cfg.smoke, pair.smoke)
    manifest = Path(cfg.smoke.root) / "preparation.json"
    _unchanged(manifest, pair.smoke)
    mac = Path(source.modes["instruct"]["root"]) / "results/summary.json"
    files = dict(mac=_file(mac), preparation=_file(manifest))
    reports = {}
    codes = {}
    previous = pair.smoke
    for mode in source.modes:
        spec = getattr(cfg, mode)
        closure = getattr(pair, mode)
        reviewed = _reviewed(spec, closure)
        summary = spec.execution.with_name("summary.json")
        coding = spec.execution.with_name("coding.json")
        for item in (summary, coding):
            _unchanged(item, reviewed)
        head = json.loads(spec.execution.read_text())["head"]
        _git("merge-base", "--is-ancestor", head, reviewed)
        run.execute(path, "report", mode, head, None, previous)
        reports[mode] = json.loads(summary.read_text())
        codes[mode] = json.loads(coding.read_text())
        files[mode] = dict(closure=closure, reviewed=reviewed, summary=_file(summary))
        previous = closure
    reports["mac"] = json.loads(mac.read_text())
    receipt = dict(version=cfg.version, seed=json.loads(manifest.read_text())["seed"], files=files)
    return source, reports, codes, receipt


def _paired(x: dict[int, bool], y: dict[int, bool], level: float) -> dict:
    ids = sorted(x)
    first, second = [x[i] for i in ids], [y[i] for i in ids]
    return dict(
        **joint(first, second, level),
        first=rate(first, level),
        second=rate(second, level),
        gains=[i for i in ids if x[i] and not y[i]],
        losses=[i for i in ids if y[i] and not x[i]],
    )


def _events(read: bool, labels: list, n: int, offset: int) -> dict:
    _, _, (value, _), *signed = labels
    if len(signed) != (2 if read else 0):
        raise ValueError("wrong signed partners")
    keys = (n + offset, n - offset)
    return dict(
        read=read,
        truth=value == n,
        read_and_track=read and all(v == k for (v, _), k in zip(signed, keys, strict=True)),
        read_and_track_possible=read
        and all(v in (k, "ambiguous") for (v, _), k in zip(signed, keys, strict=True)),
    )


def join(cfg: ref.Reference, answers: dict[int, int], reports: dict, codes: dict) -> dict:
    """Join by archived task ID and request, with separate protected and descriptive results."""
    ids = sorted(answers)
    requested = {f"{i}:{a}" for i in ids for a in cfg.requests}
    if reports.keys() != cfg.modes.keys() | {"mac"} or codes.keys() != cfg.modes.keys():
        raise ValueError("wrong deployments")
    if any(ledger.keys() != requested for ledger in codes.values()):
        raise ValueError("incomplete coding")
    rows = {}
    decisions = {}
    for name, report in reports.items():
        reads = report["access_by_task"]
        if reads.keys() != {str(i) for i in ids}:
            raise ValueError("unmatched tasks")
        rows[name] = {i: reads[str(i)] for i in ids}
        checked = ref.contrasts(cfg, list(rows[name].values()))
        if checked != report["decision"]:
            raise ValueError("decision mismatch")
        if name in cfg.modes:
            decisions[name] = checked

    tasks = {}
    for i in ids:
        gaps = {m: rows[m][i]["C"] - rows[m][i]["D"] for m in cfg.modes}
        tasks[i] = dict(
            change=gaps["thinking"] - gaps["instruct"],
            mac=rows["mac"][i],
            spark={
                mode: {
                    a: _events(rows[mode][i][a], codes[mode][f"{i}:{a}"], answers[i], cfg.offset)
                    for a in cfg.requests
                }
                for mode in cfg.modes
            },
        )
    changes = [r["change"] for r in tasks.values()]
    decisions["interaction_pp"] = dict(
        **ref.interaction(cfg, changes), counts={str(k): changes.count(k) for k in range(-2, 3)}
    )
    differences, platform = {}, {}
    for a in cfg.requests:
        events = {m: {i: tasks[i]["spark"][m][a] for i in ids} for m in cfg.modes}
        differences[a] = {}
        for event in events["instruct"][ids[0]]:
            pair = _paired(
                {i: events["thinking"][i][event] for i in ids},
                {i: events["instruct"][i][event] for i in ids},
                cfg.confidence,
            )
            for mode, side in (("thinking", "first"), ("instruct", "second")):
                expected = reports[mode]["descriptive"]["arms"][a]["all_tasks"][event]
                if any(pair[side][k] != expected[k] for k in pair[side]):
                    raise ValueError("event mismatch")
            differences[a][event] = pair
        platform[a] = _paired(
            {i: rows["instruct"][i][a] for i in ids},
            {i: rows["mac"][i][a] for i in ids},
            cfg.confidence,
        )
    return dict(
        tasks=tasks,
        protected=dict(level=cfg.level, family_level=cfg.confidence, **decisions),
        descriptive=dict(
            level=cfg.confidence,
            thinking_minus_instruct=differences,
            spark_minus_mac_instruct=platform,
            **{mode: reports[mode]["descriptive"] for mode in cfg.modes},
        ),
    )


def analyze(path: Path, approval: Path, *, write: bool) -> None:
    """Save once from a clean approved head, or reproduce the sealed synthesis offline."""
    pair = from_dict(Pair, load_yaml(path), where=str(path))
    output = Path(pair.output)
    match = re.fullmatch(r"PASS ([0-9a-f]{40})", approval.read_text().splitlines()[0])
    if not match or output.exists() == write:
        raise ValueError("wrong approval or output state")
    head = match[1]
    _unchanged(path, head)
    _git("merge-base", "--is-ancestor", head, "HEAD")
    if write and (
        _git("rev-parse", "HEAD") != head
        or _git("branch", "--show-current") != pair.branch
        or _git("--no-optional-locks", "status", "--porcelain")
    ):
        raise ValueError("expected clean reviewed analysis head")
    cfg, reports, codes, receipt = reproduce(pair)
    bank = access.config(Path(cfg.source))
    cases = ref.panel(cfg, access.panel(bank))
    answers = {case["task"]: int(case["expected"]) for case in cases}
    prep = json.loads((Path(cfg.root) / "preparation.json").read_text())
    if _sha(cases) != prep["prospective"]["cases"] or len(answers) != bank.tasks:
        raise ValueError("changed panel")
    result = join(cfg, answers, reports, codes)
    payload = dict(code=head, approval=_file(approval), config=_file(path), **receipt, **result)
    print(output, save(output, payload, write))
