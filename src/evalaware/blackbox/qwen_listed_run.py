"""One guarded execution or local verification under docs/methods/qwen-listed-response.md."""

import json
from dataclasses import replace
from pathlib import Path
from time import monotonic

from evalaware.blackbox import qwen_folder_analysis as analysis
from evalaware.blackbox import qwen_folder_run as driver
from evalaware.blackbox import qwen_listed as listed
from evalaware.blackbox import qwen_listed_recovery as recovery
from evalaware.blackbox import qwen_reference_spark_run as prior
from evalaware.blackbox.qwen_run import _dump, _file, _now
from evalaware.blackbox.qwen_speed_run import save
from evalaware.compute import spark


def execute(
    path: Path,
    action: str,
    head: str | None,
    credentials: Path | None,
    continuation: Path | None = None,
) -> tuple[listed.Prepared, recovery.State, dict, list[dict]] | None:
    """Continue the sealed listings once or reconstruct them locally per qwen-listed-response.md."""
    begin, started = monotonic(), _now()
    write = action == "run"
    if (
        action not in ("prepare", "run", "audit", "report")
        or write != (credentials is not None)
        or (action == "prepare") != (head is None)
    ):
        raise ValueError("wrong action or credentials")
    data = listed.prepare(path)
    cfg, prep = data.cfg, data.manifest
    phase = cfg.phase
    manifest = Path(phase.root) / "preparation.json"
    if action == "prepare" and not manifest.exists():
        with manifest.open("x") as stream:
            stream.write(_dump(prep))
    if manifest.read_text() != _dump(prep):
        raise ValueError("input drift")
    if continuation is None:
        if action != "prepare":
            raise ValueError("original run closed")
        print(_file(manifest), prep["previous"], cfg.version)
        return
    state = recovery.restore(continuation, path, data)
    phase = replace(cfg.phase, local=state.spec.local)
    cfg = replace(cfg, version=state.spec.version, phase=phase)
    previous = state.receipt["last"]
    if action == "prepare":
        print(_file(manifest), previous, cfg.version, state.spec.pending)
        return
    review = prior.approved(path, phase, head, write, data.study.b.bank.cfg.free_gib)
    local = Path(phase.local)
    intent = dict(
        version=cfg.version,
        head=head,
        review=_file(review),
        manifest=_file(manifest),
        previous=previous,
        previous_output=state.spec.completed[-1],
        continuation=_file(continuation),
        old_inventory=state.spec.inventory,
        old_head=state.spec.head,
        source=prep["summary"],
        opening=state.spec.pending,
    )
    gate = local / "launch.json"
    if write:
        spark.publish_record(gate, intent)
    if gate.read_text() != json.dumps(intent, indent=1) + "\n":
        raise ValueError("wrong launch")
    cases = [req.case for req in data.histories]
    jobs, rows = driver.collect(
        cfg,
        data.study,
        state.receipt,
        cases,
        head,
        credentials,
        state.guard,
        histories=state.pending,
        finished=state.finished,
    )
    record = driver.seal(phase, intent, jobs, rows, prep["seed"], started, begin, write)
    if write:
        print(record)
    elif action == "audit":
        analysis.audit(rows)
    else:
        from evalaware.blackbox.qwen_listed_analysis import summarize

        code = phase.execution.with_name("coding.json")
        stats = summarize(cases, rows, json.loads(code.read_text()), prep["offset"])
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
        return data, state, jobs, rows
    return None
