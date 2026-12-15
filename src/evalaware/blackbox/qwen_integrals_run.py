"""One pass and offline replay for docs/methods/qwen-integrals.md."""

import json
from pathlib import Path
from time import monotonic

from evalaware.blackbox import qwen_folder_analysis as audit
from evalaware.blackbox import qwen_folder_run as driver
from evalaware.blackbox import qwen_integrals as plan
from evalaware.blackbox import qwen_integrals_recovery as recovery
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
) -> tuple[plan.Prepared, dict, list[dict]] | None:
    """Prepare, run once, inspect visible finals or reproduce the report per qwen-integrals.md."""
    begin, started = monotonic(), _now()
    write = action == "run"
    if (
        continuation is None
        or action not in ("prepare", "run", "audit", "report")
        or write != (credentials is not None)
        or (action == "prepare") != (head is None)
    ):
        raise ValueError("wrong action or credentials")
    spec = plan.config(path)
    data = plan.prepare(path, spec)
    data = recovery.restore(continuation, path, data)
    cfg, prep = data.cfg, data.manifest
    phase = cfg.phase
    manifest = Path(phase.root) / "preparation.json"
    if manifest.read_text() != _dump(prep):
        raise ValueError("input drift")
    if action == "prepare":
        print(_file(manifest), prep["previous"], prep["opening"])
        return
    review = prior.approved(path, phase, head, write, data.study.b.bank.cfg.free_gib)
    intent = dict(
        version=cfg.version,
        continuation=_file(continuation),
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
    cases = [r.case for r in data.pending]
    jobs, rows = driver.collect(
        cfg, data.study, data.receipt, cases, head, credentials, data.guard, histories=data.pending
    )
    record = driver.seal(phase, intent, jobs, rows, prep["seed"], started, begin, write)
    if write:
        print(record)
    elif action == "audit":
        audit.audit(rows)
    else:
        from evalaware.blackbox.qwen_integrals_analysis import summarize

        code = phase.execution.with_name("coding.json")
        stats = summarize(spec, rows, json.loads(code.read_text()))
        result = dict(
            version=spec.version,
            execution_version=cfg.version,
            seed=prep["seed"],
            execution=record,
            coding=_file(code),
            **stats,
        )
        summary = code.with_name("summary.json")
        print(stats["branch"], save(summary, result, not summary.exists()))
        return data, jobs, rows
    return None
