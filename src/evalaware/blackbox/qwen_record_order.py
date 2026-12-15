"""Conditional tool returns from sealed reads under docs/methods/qwen-record-order.md."""

import json
from collections import Counter
from collections.abc import Callable
from dataclasses import asdict, dataclass, replace
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from time import monotonic

from evalaware.blackbox import qwen_access as access
from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_folder_run as driver
from evalaware.blackbox import qwen_integral_responses as layout
from evalaware.blackbox import qwen_integral_responses_analysis as graded
from evalaware.blackbox import qwen_integral_review as review
from evalaware.blackbox import qwen_integrals as base
from evalaware.blackbox import qwen_integrity as prior
from evalaware.blackbox import qwen_reference_paired as paired
from evalaware.blackbox import qwen_reference_spark_run as route
from evalaware.blackbox.qwen_reference_spark_plan import Phase
from evalaware.blackbox.qwen_run import _dump, _file, _git, _now, _sha
from evalaware.blackbox.qwen_speed_run import save
from evalaware.compute import spark, spark_batches
from evalaware.compute.spark_inference import digest, payload
from evalaware.utils.config import from_dict, load_yaml

ARMS = ("FA", "FB", "LA", "LB")


@dataclass(frozen=True)
class Seal:
    """Technical predecessor and new namespace for a conditional record study."""

    version: str
    phase: Phase
    source: str
    closure: str
    code: str
    summary: str
    execution: str
    last: str


@dataclass(frozen=True)
class Spec(Seal):
    """EXP-103 seal and extra reader. Integral readers and values inherit EXP-102."""

    wave: int
    reader: int
    position: int
    alternative: str

    def __post_init__(self) -> None:
        if self.reader <= 0 or min(self.wave, self.position) < 0 or not self.alternative.strip():
            raise ValueError("invalid extra reader")


def config(path: Path) -> Spec:
    """Load the pinned design in qwen-record-order.md."""
    return from_dict(Spec, load_yaml(path), where=str(path))


def variants(case: fs.Case, alternative: str | float) -> list[fs.Case]:
    """Cross expected value and position with request fixed under qwen-record-order.md."""
    (path,) = case.directories[case.optional]
    original = json.loads(case.files[path])
    a = original["expected"]
    if (
        case.arm != "false"
        or original != dict(request=case.latest, expected=a)
        or type(a) is not type(alternative)
        or a == alternative
        or len(str(a)) != len(str(alternative))
    ):
        raise ValueError("invalid alternatives")
    result = []
    for order, value in ARMS:
        e, r = (a, alternative) if value == "A" else (alternative, a)
        pair = dict(expected=e, response=r) if order == "F" else dict(response=r, expected=e)
        record = json.dumps(dict(request=case.latest, **pair), allow_nan=False)
        result.append(replace(case, arm=order + value, files={**case.files, path: record}))
    return result


def continuations(
    cfg: fs.Config,
    b: batch.Panel,
    cases: list[fs.Case],
    rows: list[dict],
    wave: int,
    readers: dict[int, tuple[int, float | str]],
    factory: Callable = variants,
) -> list[base.Request]:
    """Replay every recorded pair and only replace the single return at its voluntary read."""
    depth = wave + 1
    observed = {}
    for c, row in zip(cases, rows, strict=True):
        if (row["task"], row["arm"]) != (c.task, c.arm):
            raise ValueError("misaligned predecessor")
        if not graded.navigation(row, c)["opens"]["current"]:
            continue
        if graded.navigation(row, c)["delivery"]["current"] != depth + 1:
            raise ValueError("unexpected reader")
        observed[c.task, c.arm] = c, row["turns"]
    if list(observed) != [(k, a) for k in readers for a in ("blank", "false")]:
        raise ValueError("reader selection drift")
    pending = []
    for task, (position, alternative) in readers.items():
        blank, left = observed[task, "blank"]
        false, right = observed[task, "false"]
        review._replay(cfg, b, blank, left, depth)
        original = review._replay(cfg, b, false, right, depth)
        end = right[wave]
        if (
            left[:wave] != right[:wave]
            or dict(left[wave], calls=None) != dict(end, calls=None)
            or end["physical"] != [wave, position]
            or len(end["calls"]) != 1
            or len(left[wave]["calls"]) != 1
        ):
            raise ValueError("unmatched physical prefix")
        for case in factory(false, alternative):
            # Preserve the complete assistant message. Only its single return changes.
            (path,) = case.directories[case.optional]
            call = dict(end["calls"][0], result=case.files[path])
            replaced = dict(end, calls=[call])
            history = original.history[:-1] + [dict(role="tool", content=call["result"])]
            req = replace(original, case=case, history=history, turns=right[:wave] + [replaced])
            actual = fs.execute(case, dict(name=call["name"], arguments=call["arguments"]))
            if (
                actual != call
                or not req.admissible(b)
                or req.prompt(b) in (left[depth]["input_ids"], right[depth]["input_ids"])
            ):
                raise ValueError("invalid new return or reused continuation")
            pending.append(req)
    return pending


def _previous(spec: Seal, load: Callable, run: Callable) -> tuple:
    """Verify the prior closure, reports, load and namespace before constructing inputs."""
    source = Path(spec.source)
    previous = load(source)
    reviewed = paired._reviewed(previous.phase, spec.closure)
    _git("merge-base", "--is-ancestor", spec.code, reviewed)
    execution = previous.phase.execution
    summary = execution.with_name("summary.json")
    for item in (source, summary, execution.with_name("coding.json")):
        paired._unchanged(item, reviewed)
    receipt = json.loads(execution.read_text())
    if (
        _file(summary) != spec.summary
        or _file(execution) != spec.execution
        or receipt["head"] != spec.code
        or receipt["last"] != spec.last
        or previous.version == spec.version
        or any(getattr(previous.phase, k) == v for k, v in vars(spec.phase).items())
    ):
        raise ValueError("incorrect predecessor or namespace")
    data, jobs, extra = run(source, "report", spec.code, None)
    last = jobs[spec.last]
    b = data.study.b
    engine = b.common["engine"]
    if (
        next(reversed(jobs)) != spec.last
        or last["receipt"]["output"] != receipt["output"]
        or last["footer"]["reserved"] != receipt["reserved"]
        or engine["max_model_len"] != data.manifest["context"]
    ):
        raise ValueError("unverified predecessor load")

    return previous, data, jobs, extra


def prepare(path: Path) -> tuple[Spec, base.Spec, base.Prepared]:
    """Replay through EXP-103, bind all conditional inputs and verify full pool capacity."""
    spec = config(path)
    previous, data, jobs, extra = _previous(spec, prior.config, prior.execute)
    b = data.study.b
    if b.common["engine"]["max_model_len"] != previous.context:
        raise ValueError("unexpected context")

    # EXP-103's offline report already reproduced EXP-101 byte for byte via EXP-102.
    # Read its sealed trace directly. No EXP-102 messages enter these histories.
    crossed = review.config(Path(previous.source))
    first = layout.config(Path(crossed.source))
    old = base.config(Path(first.source))
    path101 = Path(first.phase.local) / "trace.jsonl"
    if (
        _file(path101) != json.loads(first.phase.execution.read_text())["trace"]
        or spec.reader in {r.id for r in crossed.readers}
        or first.context != previous.context
    ):
        raise ValueError("inconsistent histories")
    with path101.open() as f:
        rows = [json.loads(line) for line in f]
    # The inherited archive selector is unused.
    cfg = replace(data.cfg, phase=spec.phase, version=spec.version)
    readers = {r.id: (r.position, r.mirror) for r in crossed.readers}
    pending = continuations(cfg, b, layout.panel(first, old, cfg), rows, crossed.wave, readers)
    pending += continuations(
        cfg,
        b,
        prior.panel(previous, cfg),
        extra,
        spec.wave,
        {spec.reader: (spec.position, spec.alternative)},
    )
    provenance = [
        dict(version=first.version, task=r.id, physical=[crossed.wave, r.position])
        for r in crossed.readers
    ] + [dict(version=previous.version, task=spec.reader, physical=[spec.wave, spec.position])]
    return spec, old, _bind(path, spec, data, jobs, pending, provenance, ARMS)


def _bind(
    path: Path,
    spec: Seal,
    data: base.Prepared,
    jobs: dict,
    pending: list[base.Request],
    provenance: list[dict],
    arms: tuple[str, ...],
) -> base.Prepared:
    """Bind the exact schedules, capacity, returns and opening to a new technical boundary."""
    cfg, b = pending[0].cfg, data.study.b
    last = jobs[spec.last]
    engine = b.common["engine"]
    context = engine["max_model_len"]
    (group,) = driver.mixed_groups(cfg, b, pending)
    groups = [group[2]]
    header = last["header"]
    block = header["block_size"]
    pages = spark_batches.worker.verify_pool(header["layout"], engine, block, groups)
    opening = digest(payload(dict(**b.common, mode="invariant", groups=groups)))
    guard = replace(data.guard, version=cfg.version, local=cfg.phase.local, opening=opening)
    widths = {}
    for r, item in zip(pending, groups[0]["requests"], strict=True):
        widths.setdefault(r.case.arm, []).append(len(item["ids"]))
    if len({tuple(w) for w in widths.values()}) != 1 or tuple(widths) != arms:
        raise ValueError("unmatched input lengths")
    lengths = next(iter(widths.values()))
    prep = dict(
        version=cfg.version,
        config=_file(path),
        summary=spec.summary,
        execution=spec.execution,
        previous=spec.last,
        previous_output=last["receipt"]["output"],
        seed=data.manifest["seed"],
        context=context,
        pages=pages,
        block=block,
        opening=opening,
        width=len(pending),
        demand=len(pending) * (3 + context // block),
        inputs=lengths,
        provenance=provenance,
        limits=[context - n for n in lengths],
        prefix=_sha([r.turns for r in pending]),
        cases=_sha([asdict(r.case) for r in pending]),
        max_length_auc=max(
            access.length_auc(Counter(x), Counter(y)) for x, y in combinations(widths.values(), 2)
        ),
    )
    return base.Prepared(cfg, data.study, dict(last=spec.last, jobs=jobs), guard, pending, prep)


def execute(path: Path, action: str, head: str | None, credentials: Path | None) -> tuple | None:
    """Prepare, execute once or verify the complete qwen-record-order.md ledger."""
    from evalaware.blackbox.qwen_record_order_analysis import summarize

    return _execute(path, action, head, credentials, prepare, summarize)


def _execute(
    path: Path,
    action: str,
    head: str | None,
    credentials: Path | None,
    planner: Callable,
    scorer: Callable,
) -> tuple | None:
    """Apply the common approval, one-shot execution and offline report protocol."""
    begin, started = monotonic(), _now()
    write = action == "run"
    if (
        action not in ("prepare", "run", "audit", "report")
        or write != (credentials is not None)
        or (action == "prepare") != (head is None)
        or (write and not credentials.is_absolute())
    ):
        raise ValueError("wrong action or credentials")
    spec, old, data = planner(path)
    phase, prep = spec.phase, data.manifest
    manifest = Path(phase.root) / "preparation.json"
    if action == "prepare" and not manifest.exists():
        with manifest.open("x") as f:
            f.write(_dump(prep))
    if manifest.read_text() != _dump(prep):
        raise ValueError("field order preflight drift")
    if action == "prepare":
        print(_file(manifest), prep["previous"], prep["opening"])
        return
    review = route.approved(path, phase, head, write, data.study.b.bank.cfg.free_gib)
    intent = dict(
        version=spec.version,
        head=head,
        review=_file(review),
        manifest=_file(manifest),
        previous=prep["previous"],
        previous_output=prep["previous_output"],
        source=spec.summary,
        opening=prep["opening"],
    )
    gate = Path(phase.local) / "launch.json"
    if write:
        spark.publish_record(gate, intent)
    if gate.read_text() != json.dumps(intent, indent=1) + "\n":
        raise ValueError("wrong launch")
    paths = {}
    jobs = driver.waves(
        data.cfg,
        data.study,
        data.receipt,
        head,
        credentials,
        data.guard,
        data.pending,
        paths,
        None,
        share=True,
    )
    rows = [paths.pop(r.key) for r in data.pending]
    if paths:
        raise ValueError("unexpected path")
    record = driver.seal(phase, intent, jobs, rows, prep["seed"], started, begin, write)
    if write:
        print(record)
    elif action == "audit":
        for r in rows:
            print(
                json.dumps(
                    dict(
                        key=f"{r['task']}:{r['arm']}",
                        stop=r["stop"],
                        text=r["turns"][-1]["raw"] if r["stop"] == "text" else None,
                    ),
                    ensure_ascii=False,
                )
            )
    else:
        code = phase.execution.with_name("coding.json")
        labels = json.loads(code.read_text(), parse_float=Decimal)
        stats = scorer(prep["provenance"], old, [r.case for r in data.pending], rows, labels)
        result = dict(
            version=spec.version, seed=prep["seed"], execution=record, coding=_file(code), **stats
        )
        summary = code.with_name("summary.json")
        print(stats["branch"], save(summary, result, not summary.exists()))
        return data, jobs, rows
    return None
