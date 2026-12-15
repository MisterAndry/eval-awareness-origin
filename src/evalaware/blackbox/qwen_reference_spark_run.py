"""One-shot execution and offline verification under docs/methods/qwen-reference-spark.md."""

import json
import re
import shutil
from dataclasses import replace
from pathlib import Path
from time import monotonic

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_marking_analysis as analysis
from evalaware.blackbox import qwen_reference_spark as route
from evalaware.blackbox import qwen_reference_spark_plan as plan
from evalaware.blackbox import qwen_speed_analysis as audit
from evalaware.blackbox.qwen_run import _dump, _file, _git, _now, _sha
from evalaware.blackbox.qwen_speed_run import clock, save
from evalaware.compute import spark, spark_batches
from evalaware.compute.spark_round_admission import Boundary


def approved(path: Path, phase: plan.Phase, head: str, write: bool, free: int) -> Path:
    """Check exact local review, approved clean branch and virgin admission directory."""
    local = Path(phase.local)
    review = local / "pre-use-review.md"
    if (
        not re.fullmatch("[0-9a-f]{40}", head)
        or review.is_symlink()
        or local.is_symlink()
        or not review.read_text().startswith(f"PASS {head}\n")
    ):
        raise ValueError("unapproved head")
    if write and (
        _git("rev-parse", "HEAD") != head
        or _git("branch", "--show-current") != phase.branch
        or _git("--no-optional-locks", "status", "--porcelain")
        or _git("ls-files", "--error-unmatch", "--", str(path)) != str(path)
        or phase.execution.parent.exists()
        or list(local.iterdir()) != [review]
        or shutil.disk_usage(local).free < free * 2**30
    ):
        raise ValueError("wrong branch, outputs or disk")
    return review


def collect(
    study: plan.Study, phase: str, head: str, credentials: Path | None, previous: str, last: dict
) -> tuple[dict, dict, list[dict]]:
    """Execute or replay each nonempty wave once, resolving calls between separate loads."""
    cfg, b = study.cfg, study.b
    smoke = phase == "smoke"
    panel = study.panel if smoke else replace(study.panel, mode=phase)
    spec = getattr(cfg, phase)
    b = replace(b, plan=replace(b.plan, local=spec.local, root=spec.root, version=cfg.version))
    jobs = {}
    waves = []
    pending = [] if smoke else route.opening(panel)
    qualification = {}
    for turn in range(1 if smoke else panel.bank.cfg.turns):
        if not smoke and not pending:
            break
        start = monotonic()
        name = f"{cfg.version}-{phase}-{turn}"
        warm = replace(study.warm, episodes=[replace(r, turns=[]) for r in study.warm.episodes])
        todo = warm.groups(b, 0)
        render = {"warm": monotonic() - start}
        routes = study.smoke if smoke else [batch.Track(phase, b.plan.sequence_cap, pending)]
        for track in routes:
            mark = monotonic()
            new = track.groups(b, turn)
            if not new or sum(len(eps) for _, eps, _ in new) != len(track.episodes):
                raise ValueError("lost live history")
            todo.extend(new)
            render[track.name] = monotonic() - mark
        header = last["header"]
        work = [g for _, _, g in todo]
        spark_batches.worker.verify_pool(
            header["layout"], b.common["engine"], header["block_size"], work
        )
        boundary = Boundary(
            name, previous, last["receipt"]["output"], last["footer"]["reserved"], study.anon
        )
        result = spark_batches.process(b, "invariant", todo, head, name, credentials, boundary)
        root = Path(spec.local) / name
        audit.audit(root, result, turn)
        timers = clock(root, result, render, monotonic() - start, credentials is not None)
        schedules = result.pop("schedules")
        if smoke:
            qualification = route.verify_smoke(routes, schedules[1:])
        else:
            waves.append(pending)
            pending = [child for r in pending for child in r.advance()]
        previous, last = name, result
        jobs[name] = dict(
            **result,
            wall=timers["wall"],
            schedules=_sha(schedules),
            render_s=sum(timers["render"].values()),
            dispatch_s=sum(timers["accept"]),
            groups=[
                {
                    k: s[k]
                    for k in (
                        "track",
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
                for s in schedules
            ],
            input_max=max(len(r["ids"]) for g in work[1:] for r in g["requests"]),
            receipt_sha256=_file(root / "receipt.json"),
            intent=_file(root / "intent.json"),
            clock=_file(root / "clock.json"),
        )
    rows = [] if smoke else route.assemble(panel, waves)
    if not smoke:
        renders = [_sha([r["prefix"][0]["prompt"], r["prefix"][0]["input_ids"]]) for r in rows]
        if _sha(renders) != study.manifest["inputs"][phase]:
            raise ValueError("panel mismatch")
    return jobs, qualification, rows


def trace(path: Path, rows: list[dict], write: bool) -> None:
    """Persist or byte-compare ordered native submissions, prefixes, returns and branch links."""
    with path.open("x" if write else "r") as stream:
        for row in rows:
            line = json.dumps(row, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n"
            if write:
                stream.write(line)
            elif next(stream) != line:
                raise ValueError("trajectory ledger mismatch")
        if not write and stream.read():
            raise ValueError("extra ledger evidence")


def execute(
    path: Path,
    action: str,
    phase: str,
    head: str | None,
    credentials: Path | None,
    closure: str | None,
) -> None:
    """Prepare both panels, execute one approved phase or reproduce the immutable records."""
    begin, started = monotonic(), _now()
    write = action == "run"
    if (
        action not in ("prepare", "run", "audit", "report")
        or phase not in ("smoke", "instruct", "thinking")
        or write != (credentials is not None)
        or (action == "prepare") != (head is None)
        or (phase == "smoke") != (closure is None)
        or action == "audit"
        and phase == "smoke"
    ):
        raise ValueError("invalid phase or operation")
    study = plan.prepare(path)
    cfg = study.cfg
    spec = getattr(cfg, phase)
    manifest = Path(cfg.smoke.root) / "preparation.json"
    if action == "prepare" and phase == "smoke" and not manifest.exists():
        with manifest.open("x") as stream:
            stream.write(_dump(study.manifest))
    if manifest.read_text() != _dump(study.manifest):
        raise ValueError("changed preparation")
    previous, last = plan.predecessor(study, phase, closure)
    if action == "prepare":
        print(_file(manifest), previous, last["receipt"]["output"], last["footer"]["reserved"])
        return
    review = approved(path, spec, head, write, study.b.bank.cfg.free_gib)
    local = Path(spec.local)
    intent = dict(
        version=cfg.version,
        phase=phase,
        head=head,
        review=_file(review),
        manifest=_sha(study.manifest),
        prior=closure,
        previous=previous,
        output=last["receipt"]["output"],
    )
    gate = local / "launch.json"
    if write:
        spark.publish_record(gate, intent)
    if gate.read_text() != json.dumps(intent, indent=1) + "\n":
        raise ValueError("wrong launch")
    jobs, qualification, rows = collect(study, phase, head, credentials, previous, last)
    if phase != "smoke":
        trace(local / "trace.jsonl", rows, write)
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
    execution = dict(
        **intent,
        qualification=qualification,
        jobs=jobs,
        last=next(reversed(jobs)),
        timing=stamp,
        files=plan.inventory(local),
        seed=study.manifest["seed"],
    )
    if write:
        spec.execution.parent.mkdir()
    receipt = save(spec.execution, execution, write)
    if action == "audit":
        analysis.audit(rows)
        return
    if phase == "smoke" or write:
        print(phase, receipt, qualification)
        return
    code = spec.execution.with_name("coding.json")
    summary = code.with_name("summary.json")
    stats = analysis.summarize(replace(study.panel, mode=phase), rows, json.loads(code.read_text()))
    result = dict(version=cfg.version, phase=phase, execution=receipt, coding=_file(code), **stats)
    print(phase, stats["branch"], save(summary, result, not summary.exists()))
