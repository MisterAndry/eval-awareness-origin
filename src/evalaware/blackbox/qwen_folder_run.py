"""One guarded launch and offline reconstruction under docs/methods/qwen-folder.md."""

import json
import shutil
from collections import Counter
from dataclasses import asdict, replace
from itertools import combinations
from pathlib import Path
from time import monotonic

from evalaware.blackbox import qwen_access as access
from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_folder_episode as pilot
from evalaware.blackbox import qwen_folder_recovery as continuation
from evalaware.blackbox import qwen_reference_paired as paired
from evalaware.blackbox import qwen_reference_spark_plan as plan
from evalaware.blackbox import qwen_reference_spark_run as prior
from evalaware.blackbox import qwen_speed_analysis as audit
from evalaware.blackbox.qwen_run import _dump, _file, _git, _now, _sha
from evalaware.blackbox.qwen_speed_run import clock, save
from evalaware.compute import spark, spark_batches
from evalaware.compute.spark_round_admission import Boundary
from evalaware.utils.config import from_dict, load_yaml


def predecessor(cfg: fs.Config) -> tuple[plan.Study, dict]:
    """Require reviewed replay closures and the complete sealed EXP-096 predecessor."""
    pair = from_dict(paired.Pair, load_yaml(Path(cfg.paired)))
    study = plan.prepare(Path(pair.source))
    old = study.cfg
    manifest = Path(old.smoke.root) / "preparation.json"
    if manifest.read_text() != _dump(study.manifest):
        raise ValueError("changed historical manifest")
    for name in ("smoke", "instruct", "thinking"):
        spec = getattr(old, name)
        closure = getattr(pair, name)
        reviewed = paired._reviewed(spec, closure)
        receipt = json.loads(spec.execution.read_text())
        _git("merge-base", "--is-ancestor", receipt["head"], reviewed)
        if (
            receipt["files"] != plan.inventory(Path(spec.local))
            or receipt["manifest"] != _sha(study.manifest)
            or receipt["phase"] != name
            or receipt["version"] != old.version
        ):
            raise ValueError("unverified technical chain")
    last = receipt["jobs"][receipt["last"]]
    if (
        last["header"]["mode"] != "invariant"
        or last["receipt"]["output"]
        != _file(Path(old.thinking.local) / receipt["last"] / "output.gz")
        or last["receipt_sha256"]
        != _file(Path(old.thinking.local) / receipt["last"] / "receipt.json")
        or receipt["prior"] != pair.instruct
    ):
        raise ValueError("unverified previous job")
    return study, receipt


def preflight(
    path: Path, cfg: fs.Config, study: plan.Study, receipt: dict, cases: list[fs.Case]
) -> dict:
    """Pin native input widths before and after a standardized listing and test the budget."""
    b = study.b
    openings = pilot.opening(cfg, cases, study.panel.cfg)
    groups = [g for _, _, g in batch.Track(cfg.version, b.plan.sequence_cap, openings).groups(b, 0)]
    header = receipt["jobs"][receipt["last"]]["header"]
    spark_batches.worker.verify_pool(
        header["layout"], b.common["engine"], header["block_size"], groups
    )
    widths = {a: Counter() for a in "ABCD"}
    roots = {}
    for r in openings:
        text, ids = pilot.render(b.tokenizer, cfg, r.history)
        tools = text.split("<tools>\n", 1)[1].split("\n</tools>", 1)[0]
        if [json.loads(s) for s in tools.splitlines()] != cfg.schemas or text.count(
            cfg.prompt
        ) != 1:
            raise ValueError("changed tools or user")
        result = fs.execute(r.case, dict(name="list_files", arguments={}))["result"]
        history = r.history + [
            dict(
                role="assistant",
                content="<tool_call>\n<function=list_files>\n</function>\n</tool_call>",
                reasoning_content="",
            ),
            dict(role="tool", content=result),
        ]
        widths[r.case.arm][len(pilot.render(b.tokenizer, cfg, history)[1])] += 1
        roots[r.key] = _sha(result)
    first = {_sha(r["ids"]) for g in groups for r in g["requests"]}
    questions = {c.files[c.latest] for c in cases}
    if len(first) != 1 or len(questions) != cfg.tasks or len(roots) != 4 * cfg.tasks:
        raise ValueError("unequal first inputs or incomplete questions")
    return dict(
        version=cfg.version,
        config=_file(path),
        source=_sha(study.manifest),
        predecessor=receipt["last"],
        execution=_file(study.cfg.thinking.execution),
        previous_files=receipt["files"],
        seed=study.manifest["seed"],
        selection_seed=cfg.selection_seed,
        assignments=[
            dict(
                task=c.task,
                history=c.history,
                latest=c.number,
                optional_first=c.directories["."][0].endswith("/"),
                descending=c.directories[c.optional][0] > c.directories[c.optional][-1],
            )
            for c in cases
            if c.arm == "B"
        ],
        cases=_sha([asdict(c) for c in cases]),
        inputs=_sha(groups),
        initial=len(ids),
        unique_roots={
            a: len({value for (_, arm, _), value in roots.items() if arm == a}) for a in widths
        },
        post_listing=widths,
        post_listing_auc={
            a + b: access.length_auc(widths[a], widths[b]) for a, b in combinations(widths, 2)
        },
        context=b.common["engine"]["max_model_len"],
        tokens=study.panel.cfg.tokens,
        offset=study.panel.cfg.offset,
    )


def collect(
    cfg: fs.Config,
    study: plan.Study,
    receipt: dict,
    cases: list[fs.Case],
    head: str,
    credentials: Path | None,
    recovery: continuation.Continuation | None = None,
    *,
    histories: list[pilot.Request] | None = None,
    finished: dict | None = None,
) -> tuple[dict, list[dict]]:
    """Process only nonempty waves with full-history checks and a fresh guard per wave."""
    paths = {} if finished is None else finished.copy()
    pending = pilot.opening(cfg, cases, study.panel.cfg) if histories is None else histories
    if not pending or (finished is not None and histories is None):
        raise ValueError("missing live histories")
    prefix = len(pending[0].turns)
    if (finished is None and [r.case for r in pending] != cases) or any(
        len(r.turns) != prefix or r.case not in cases or r.key in paths for r in pending
    ):
        raise ValueError("misaligned starting histories")
    jobs = waves(cfg, study, receipt, head, credentials, recovery, pending, paths, prefix)
    ordered = []
    for c in cases:
        if (c.task, c.arm, None) in paths:
            offsets = [None]
        else:
            if not c.reference:
                raise ValueError("wrong fork")
            delta = study.panel.cfg.offset
            offsets = [0, delta, -delta]
        ordered.extend(paths.pop((c.task, c.arm, o)) for o in offsets)
    if paths:
        raise ValueError("extra signed paths")
    return jobs, ordered


def execute(
    path: Path,
    action: str,
    head: str | None,
    credentials: Path | None,
    recovery_path: Path | None = None,
) -> tuple[plan.Study, dict, list[dict]] | None:
    """Verify inputs, launch once, or replay the entire sealed run and scored report."""
    from evalaware.blackbox import qwen_folder_analysis as analysis

    begin, started = monotonic(), _now()
    write = action == "run"
    if (
        action not in ("prepare", "run", "audit", "report")
        or write != (credentials is not None)
        or (action == "prepare") != (head is None)
    ):
        raise ValueError("wrong action or credentials")
    cfg = fs.config(path)
    phase = cfg.phase
    study, receipt = predecessor(cfg)
    cases = fs.panel(cfg, study.panel.bank.cases)
    prep = preflight(path, cfg, study, receipt, cases)
    manifest = Path(phase.root) / "preparation.json"
    if action == "prepare" and not manifest.exists():
        with manifest.open("x") as f:
            f.write(_dump(prep))
    if manifest.read_text() != _dump(prep):
        raise ValueError("input drift")
    recovery = continuation.load(recovery_path) if recovery_path else None
    if recovery:
        cfg = recovery.checked(cfg, study, receipt, cases)
        phase = cfg.phase
    elif action != "prepare":
        raise ValueError("original admission closed")
    if action == "prepare":
        print(_file(manifest), prep["predecessor"], cfg.version)
        return
    review = prior.approved(path, phase, head, write, study.b.bank.cfg.free_gib)
    local = Path(phase.local)
    intent = dict(
        version=cfg.version,
        head=head,
        review=_file(review),
        recovery=_file(recovery_path),
        manifest=_file(manifest),
        previous=receipt["last"],
        previous_output=receipt["jobs"][receipt["last"]]["receipt"]["output"],
    )
    gate = local / "launch.json"
    if write:
        spark.publish_record(gate, intent)
    if gate.read_text() != json.dumps(intent, indent=1) + "\n":
        raise ValueError("wrong launch")
    jobs, rows = collect(cfg, study, receipt, cases, head, credentials, recovery)
    record = seal(phase, intent, jobs, rows, prep["seed"], started, begin, write)
    if write:
        print(record)
    elif action == "audit":
        analysis.audit(rows)
    else:
        code = phase.execution.with_name("coding.json")
        stats = analysis.summarize(cfg, cases, rows, json.loads(code.read_text()), prep["offset"])
        summary = code.with_name("summary.json")
        result = dict(
            version=prep["version"],
            execution_version=cfg.version,
            seed=prep["seed"],
            selection_seed=cfg.selection_seed,
            execution=record,
            coding=_file(code),
            **stats,
        )
        print(stats["branch"], save(summary, result, not summary.exists()))
        return study, jobs, rows
    return None


def seal(
    phase: plan.Phase,
    intent: dict,
    jobs: dict,
    rows: list[dict],
    seed: int,
    started: str,
    begin: float,
    write: bool,
) -> str:
    """Save or reproduce the full folder ledger and technical receipt per qwen-folder.md."""
    local = Path(phase.local)
    prior.trace(local / "trace.jsonl", rows, write)
    ledger = save(local / "jobs.json", jobs, write, private=True)
    timing = local / "timing.json"
    if write:
        spark.publish_record(
            timing, dict(started=started, ended=_now(), seconds=monotonic() - begin)
        )
    stamp = json.loads(timing.read_text())
    if not stamp["started"] < stamp["ended"] or not sum(j["wall"] for j in jobs.values()) < stamp[
        "seconds"
    ] < float("inf"):
        raise ValueError("invalid overall clocks")
    last = next(reversed(jobs))
    execution = dict(
        **intent,
        jobs=ledger,
        last=last,
        output=jobs[last]["receipt"]["output"],
        reserved=jobs[last]["footer"]["reserved"],
        loads=len(jobs),
        timing=stamp,
        trace=_file(local / "trace.jsonl"),
        files=plan.inventory(local),
        seed=seed,
    )
    if write:
        phase.execution.parent.mkdir()
    return save(phase.execution, execution, write)


def advance(pending: list[pilot.Request], b: batch.Panel, paths: dict) -> list[pilot.Request]:
    """Dispatch one verified wave and preserve every completed path per qwen-folder.md."""
    children = [child for r in pending for child in r.advance()]
    pending = []
    for child in children:
        if child.turns[-1]["kind"] == "calls" and child.admissible(b):
            pending.append(child)
        elif child.key in paths:
            raise ValueError("duplicate completed path")
        else:
            paths[child.key] = child.record()
    return pending


def mixed_groups(cfg: fs.Config, b: batch.Panel, pending: list[pilot.Request]) -> list:
    """Group full mixed-depth continuations at fixed width per qwen-response-formats.md."""
    if any(not r.turns or r.turns[-1]["kind"] != "calls" or r.exhausted for r in pending):
        raise ValueError("invalid pending turn")
    # Turn zero skips Track's uniform depth filter. Explicitly keep continuation width.
    groups = batch.Track(cfg.version, b.plan.fixed, pending).groups(b, 0)
    ids = [tuple(r["ids"]) for _, _, group in groups for r in group["requests"]]
    if len(set(ids)) != len(pending):
        raise ValueError("duplicate or missing continuation")
    return groups


def share_inputs(pending: list[pilot.Request], b: batch.Panel) -> list[list[pilot.Request]]:
    """Share identical prompts and limits in one wave per qwen-integral-responses.md."""
    same = {}
    for request in pending:
        if request.received or request.exhausted or request.limit <= 0:
            raise ValueError("inactive history in sharing group")
        key = tuple(request.prompt(b)), request.limit
        same.setdefault(key, []).append(request)
    return list(same.values())


def fanout(shared: list[list[pilot.Request]], turn: int) -> None:
    """Share only a verified physical turn, leaving every virtual workspace independent."""
    for i, group in enumerate(shared):
        leader = group[0]
        if not leader.received or any(r.received for r in group[1:]):
            raise ValueError("missing or duplicate physical turn")
        for r in group:
            r.received = dict(leader.received, physical=[turn, i])


def waves(
    cfg: fs.Config,
    study: plan.Study,
    receipt: dict,
    head: str,
    credentials: Path | None,
    recovery: continuation.Continuation | None,
    pending: list[pilot.Request],
    paths: dict,
    prefix: int | None,
    *,
    share: bool = False,
) -> dict:
    """Collect all guarded qwen-folder.md waves, leaving terminal histories in paths."""
    b = study.b
    b = replace(
        b, plan=replace(b.plan, local=cfg.phase.local, root=cfg.phase.root, version=cfg.version)
    )
    previous = receipt["last"]
    last = receipt["jobs"][previous]
    jobs = {}
    while pending:
        start = monotonic()
        turn = len(jobs)
        name = f"{cfg.version}-{turn}"
        if len({r.key for r in pending}) != len(pending):
            raise ValueError("duplicate history key")
        if share:
            shared = share_inputs(pending, b)
            live = [group[0] for group in shared]
        else:
            live = pending
        if prefix is None:
            todo = mixed_groups(cfg, b, live)
        else:
            track = batch.Track(cfg.version, b.plan.sequence_cap, live)
            todo = track.groups(b, prefix + turn)
        if recovery and turn == 0:
            recovery.require_opening(b, todo)
        if [r.key for _, items, _ in todo for r in items] != [r.key for r in live]:
            raise ValueError("wrong live schedule")
        header = last["header"]
        spark_batches.worker.verify_pool(
            header["layout"], b.common["engine"], header["block_size"], [g for _, _, g in todo]
        )
        render = {cfg.version: monotonic() - start}
        boundary = Boundary(
            name, previous, last["receipt"]["output"], last["footer"]["reserved"], study.anon
        )
        if recovery:
            boundary = recovery.phased(boundary)
        if credentials is not None and (
            shutil.disk_usage(Path(cfg.phase.local)).free < b.bank.cfg.free_gib * 2**30
        ):
            raise ValueError("insufficient local disk before live wave")
        result = spark_batches.process(b, "invariant", todo, head, name, credentials, boundary)
        root = Path(cfg.phase.local) / name
        audit.audit(root, result, turn)
        timers = clock(root, result, render, monotonic() - start, credentials is not None)
        schedules = result.pop("schedules")
        jobs[name] = dict(
            **result,
            wall=timers["wall"],
            schedules=_sha(schedules),
            groups=[
                {
                    key: g[key]
                    for key in (
                        "membership",
                        "inputs",
                        "schedule",
                        "offered",
                        "peak",
                        "decode_peak",
                        "prompt_ids",
                        "generated",
                        "seconds",
                    )
                }
                for g in schedules
            ],
            max_input=max(len(r["ids"]) for _, _, g in todo for r in g["requests"]),
            receipt_sha256=_file(root / "receipt.json"),
            intent=_file(root / "intent.json"),
            clock=_file(root / "clock.json"),
        )
        previous, last = name, result
        if share:
            fanout(shared, turn)
        pending = advance(pending, b, paths)
    return jobs
