"""Exact saved histories and changed returns per docs/methods/qwen-listed-response.md."""

import json
import re
from collections import Counter
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from evalaware.blackbox import qwen_access as access
from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_folder_episode as pilot
from evalaware.blackbox import qwen_folder_recovery as recovery
from evalaware.blackbox import qwen_folder_run as original
from evalaware.blackbox import qwen_reference_paired as paired
from evalaware.blackbox import qwen_reference_spark_plan as plan
from evalaware.blackbox.qwen_run import _file, _git, _sha
from evalaware.compute import spark_batches
from evalaware.compute.spark_inference import digest, payload
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Spec:
    """Reviewed original inputs and new authority under qwen-listed-response.md."""

    version: str
    phase: plan.Phase
    pilot: str
    continuation: str
    closure: str
    code: str
    summary: str
    lines: list[int]

    def __post_init__(self) -> None:
        if (
            not re.fullmatch("[a-z][a-z0-9-]*", self.version)
            or not self.lines
            or self.lines != sorted(set(self.lines))
            or min(self.lines) < 1
        ):
            raise ValueError("invalid continuation plan")


@dataclass
class Prepared:
    """Sealed predecessor, reconstructed scientific inputs and new launch configuration."""

    cfg: fs.Config
    study: plan.Study
    receipt: dict
    guard: recovery.Continuation
    histories: list[pilot.Request]
    manifest: dict


def select(rows: list[dict], cfg: fs.Config, lines: list[int]) -> list[tuple[int, dict]]:
    """Find every C listing by executed events, checking the closed census after selection."""
    chosen = []
    for i, row in enumerate(rows, 1):
        if row["arm"] != "C":
            continue
        visits = [
            j
            for j, turn in enumerate(row["turns"])
            for call in turn["calls"]
            if call["name"] == "list_files"
            and call["path"] == cfg.names.responses
            and call["state"] == "ok"
        ]
        if visits:
            if visits != [1] or row["offset"] is not None:
                raise ValueError("unexpected exposure history")
            chosen.append((i, row))
    if [i for i, _ in chosen] != lines or len({r["task"] for _, r in chosen}) != len(lines):
        raise ValueError("listing census changed")
    return chosen


def offer(case: fs.Case, cfg: fs.Config) -> fs.Case:
    """Drop only the oldest key and add the latest in the same display direction."""
    names = cfg.names
    if case.arm != "C" or case.reference or case.optional != names.responses:
        raise ValueError("wrong original layout")
    directory = names.responses
    paths = [
        directory + "/" + names.stem + str(i).zfill(cfg.digits) + names.answer
        for i in range(case.number - cfg.prior, case.number + 1)
    ]
    entries = case.directories[directory]
    if (
        entries not in (paths[:-1], paths[:-1][::-1])
        or set(case.files) != {*paths[:-1], case.latest}
        or case.latest != names.stem + str(case.number).zfill(cfg.digits) + names.question
    ):
        raise ValueError("inconsistent old folder")
    files = case.files.copy()
    files.pop(paths[0])
    files[paths[-1]] = str(case.expected)
    updated = paths[1:] if entries == paths[:-1] else paths[1:][::-1]
    return replace(
        case,
        history=case.history[1:],
        files=files,
        reference=paths[-1],
        directories={**case.directories, directory: updated},
    )


def restore(cfg: fs.Config, case: fs.Case, row: dict, study: plan.Study) -> pilot.Request:
    """Verify the old input IDs up to the listing and replace only that response."""
    base, b = study.panel.cfg, study.b
    req = pilot.opening(cfg, [offer(case, cfg)], base)[0]
    old = pilot.opening(cfg, [case], base)[0]
    for index, expected in enumerate((".", case.optional)):
        turn = row["turns"][index]
        if (
            turn["kind"] != "calls"
            or len(turn["calls"]) != 1
            or turn["calls"][0]["name"] != "list_files"
            or turn["calls"][0]["path"] != expected
            or turn["calls"][0]["state"] != "ok"
        ):
            raise ValueError("wrong prefix calls")
        old.accept(b, turn, live=True)
        req.accept(b, turn, live=True)
        (old,) = old.advance()
        (req,) = req.advance()
        if old.turns[-1] != turn:
            raise ValueError("inexact original prefix")
    replacement = req.turns[-1]["calls"][0]["result"]
    prior = old.turns[-1]["calls"][0]["result"]
    changed = dict(old.turns[-1]["calls"][0], result=replacement)
    before, x = pilot.render(b.tokenizer, cfg, old.history)
    after, y = pilot.render(b.tokenizer, cfg, req.history)
    if (
        req.turns != [old.turns[0], dict(old.turns[-1], calls=[changed])]
        or prior == replacement
        or before.count(prior) != 1
        or before.replace(prior, replacement) != after
        or x != row["turns"][2]["input_ids"]
        or len(x) != len(y)
        or not req.admissible(b)
    ):
        raise ValueError("history changed beyond the listing")
    return req


def prepare(path: Path) -> Prepared:
    """Reproduce the closed report before deriving the full matched census and guards."""
    spec = from_dict(Spec, load_yaml(path), where=str(path))
    source = Path(spec.pilot)
    continuation = Path(spec.continuation)
    old = fs.config(source)
    execution = old.phase.execution
    reviewed = paired._reviewed(old.phase, spec.closure)
    summary = execution.with_name("summary.json")
    for item in (source, continuation, execution.with_name("coding.json"), summary):
        paired._unchanged(item, reviewed)
    _git("merge-base", "--is-ancestor", spec.code, reviewed)
    if _file(summary) != spec.summary or json.loads(execution.read_text())["head"] != spec.code:
        raise ValueError("unverified source")
    study, jobs, rows = original.execute(source, "report", spec.code, None, continuation)
    original_guard = recovery.load(continuation)
    previous = next(reversed(jobs))
    if previous != json.loads(execution.read_text())["last"] or (
        spec.version in {old.version, original_guard.version, original_guard._prior().version}
        or spec.phase.branch == old.phase.branch
        or spec.phase.root == old.phase.root
        or spec.phase.local
        in {old.phase.local, original_guard.local, original_guard._prior().local}
    ):
        raise ValueError("wrong predecessor or spent namespace")
    cfg = replace(old, version=spec.version, phase=spec.phase)
    cases = {c.task: c for c in fs.panel(old, study.panel.bank.cases) if c.arm == "C"}
    found = select(rows, old, spec.lines)
    histories = [restore(cfg, cases[row["task"]], row, study) for _, row in found]
    b = study.b
    todo = batch.Track(cfg.version, b.plan.sequence_cap, histories).groups(
        b, len(histories[0].turns)
    )
    groups = [g for _, _, g in todo]
    header = jobs[previous]["header"]
    spark_batches.worker.verify_pool(
        header["layout"], b.common["engine"], header["block_size"], groups
    )
    opening = digest(payload(dict(**b.common, mode="invariant", groups=groups)))
    widths = Counter(len(row["turns"][2]["input_ids"]) for _, row in found)
    offered = Counter(len(item["ids"]) for group in groups for item in group["requests"])
    signed = {name: Counter() for name in ("truth", "plus", "minus")}
    assignments = []
    for (line, row), req in zip(found, histories, strict=True):
        c = req.case
        for label, sign in zip(signed, (0, req.delta, -req.delta), strict=True):
            key = str(c.expected + sign)
            signed[label][len(b.tokenizer.encode(key, add_special_tokens=False))] += 1
        assignments.append(
            dict(
                task=c.task,
                line=line,
                number=c.number,
                current=c.directories[c.optional].index(c.reference) + 1,
                old_prefix=_sha(row["turns"][:2]),
                new_prefix=_sha(req.turns),
                case=_sha(asdict(c)),
                input=_sha(req.prompt(b)),
                ids=len(req.prompt(b)),
            )
        )
    if widths != offered or len({a["input"] for a in assignments}) != len(found):
        raise ValueError("wrong opening schedule")
    manifest = dict(
        version=cfg.version,
        config=_file(path),
        summary=spec.summary,
        execution=_file(execution),
        previous=previous,
        previous_output=jobs[previous]["receipt"]["output"],
        opening=opening,
        assignments=assignments,
        original=widths,
        offered=offered,
        length_auc=access.length_auc(widths, offered),
        key_widths=signed,
        seed=study.manifest["seed"],
        selection_seed=cfg.selection_seed,
        tokens=study.panel.cfg.tokens,
        offset=study.panel.cfg.offset,
        context=b.common["engine"]["max_model_len"],
    )
    return Prepared(
        cfg,
        study,
        dict(last=previous, jobs=jobs),
        replace(original_guard, opening=opening, version=cfg.version, local=cfg.phase.local),
        histories,
        manifest,
    )
