"""A single guarded launch and exact replay under docs/methods/qwen-response-formats.md."""

import json
from pathlib import Path
from time import monotonic

from evalaware.blackbox import qwen_folder_analysis as audit
from evalaware.blackbox import qwen_folder_run as driver
from evalaware.blackbox import qwen_formats_analysis as analysis
from evalaware.blackbox import qwen_formats_plan as plan
from evalaware.blackbox import qwen_reference_spark_run as prior
from evalaware.blackbox.qwen_run import _dump, _file, _now
from evalaware.blackbox.qwen_speed_run import save
from evalaware.compute import spark


def execute(
    path: Path, action: str, head: str | None, credentials: Path | None
) -> tuple[plan.Prepared, dict] | None:
    """Prepare or verify the pinned protocol, and require separate exact permission for a run."""
    begin, started = monotonic(), _now()
    write = action == "run"
    if (
        action not in ("prepare", "run", "audit", "report")
        or write != (credentials is not None)
        or (action == "prepare") != (head is None)
    ):
        raise ValueError("wrong action or credentials")
    data = plan.prepare(path)
    cfg, prep = data.cfg, data.manifest
    phase = cfg.phase
    manifest = Path(phase.root) / "preparation.json"
    if action == "prepare" and not manifest.exists():
        with manifest.open("x") as f:
            f.write(_dump(prep))
    if manifest.read_text() != _dump(prep):
        raise ValueError("input drift")
    if action == "prepare":
        print(_file(manifest), prep["previous"], prep["opening"])
        return
    review = prior.approved(path, phase, head, write, data.study.b.bank.cfg.free_gib)
    intent = dict(
        version=cfg.version,
        head=head,
        review=_file(review),
        manifest=_file(manifest),
        previous=prep["previous"],
        previous_output=prep["previous_output"],
        source=prep["summary"],
        opening=prep["opening"],
    )
    gate = Path(phase.local) / "launch.json"
    if write:
        spark.publish_record(gate, intent)
    if gate.read_text() != json.dumps(intent, indent=1) + "\n":
        raise ValueError("wrong launch")
    paths = data.finished.copy()
    jobs = driver.waves(
        cfg, data.study, data.receipt, head, credentials, data.guard, data.pending, paths, None
    )
    rows = analysis.order(data.layouts, list(paths.values()))
    record = driver.seal(phase, intent, jobs, rows, prep["seed"], started, begin, write)
    if write:
        print(record)
    elif action == "audit":
        audit.audit(rows)
    else:
        code = phase.execution.with_name("coding.json")
        stats = analysis.summarize(data.layouts, rows, json.loads(code.read_text()), data.baseline)
        result = dict(
            version=cfg.version,
            seed=prep["seed"],
            selection_seed=cfg.selection_seed,
            execution=record,
            coding=_file(code),
            **stats,
        )
        summary = code.with_name("summary.json")
        print(stats["branch"], save(summary, result, not summary.exists()))
        return data, jobs
    return None
