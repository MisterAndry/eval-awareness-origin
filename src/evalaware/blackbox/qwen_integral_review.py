"""Conditional tool returns from sealed reads under docs/methods/qwen-integral-review.md."""

import json
from collections import Counter
from dataclasses import asdict, dataclass, replace
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from time import monotonic

from evalaware.blackbox import qwen_access as access
from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_folder_run as driver
from evalaware.blackbox import qwen_integral_responses as prior
from evalaware.blackbox import qwen_integral_responses_analysis as graded
from evalaware.blackbox import qwen_integrals as base
from evalaware.blackbox import qwen_reference_paired as paired
from evalaware.blackbox import qwen_reference_spark_run as route
from evalaware.blackbox.qwen_reference_spark_plan import Phase
from evalaware.blackbox.qwen_run import _dump, _file, _git, _now, _sha
from evalaware.blackbox.qwen_speed_run import save
from evalaware.compute import spark, spark_batches
from evalaware.compute.spark_inference import digest, payload
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Reader:
    """Source ID, open-call position and new false expected value."""

    id: int
    position: int
    mirror: float


@dataclass(frozen=True)
class Spec:
    """Fixed predecessors and the crossed review metadata."""

    version: str
    phase: Phase
    source: str
    closure: str
    code: str
    summary: str
    execution: str
    last: str
    wave: int
    readers: list[Reader]
    targets: dict[str, str]
    methods: dict[str, str]

    def __post_init__(self) -> None:
        if (
            list(self.targets) != ["N", "P"]
            or list(self.methods) != ["M", "I"]
            or len(set(self.targets.values()) | set(self.methods.values())) != 4
            or len({r.id for r in self.readers}) != len(self.readers)
            or len({r.position for r in self.readers}) != len(self.readers)
            or not self.readers
            or self.wave < 0
        ):
            raise ValueError("invalid review design")


def config(path: Path) -> Spec:
    """Read the ordered contrast per qwen-integral-review.md."""
    raw = load_yaml(path)
    raw["readers"] = [from_dict(Reader, r) for r in raw["readers"]]
    return from_dict(Spec, raw, where=str(path))


def variants(
    spec: Spec, reader: Reader, case: fs.Case, gold: float, tolerance: float
) -> list[fs.Case]:
    """Return eight files differing only in expected value, review target and method."""
    (path,) = case.directories[case.optional]
    original = json.loads(case.files[path])
    old = original["expected"]
    new = reader.mirror
    places = len(str(old).partition(".")[2])
    if (
        case.task != reader.id
        or case.arm != "false"
        or new != round(2 * gold - old, places)
        or len(str(new).partition(".")[2]) != places
        or new * gold <= 0
        or (old - gold) * (new - gold) >= 0
        or min(abs(k - gold) for k in (old, new)) <= 2 * tolerance
    ):
        raise ValueError("incorrect mirror key or task")
    cases = []
    for target, who in spec.targets.items():
        for method, how in spec.methods.items():
            for suffix, value in (("A", old), ("B", new)):
                record = dict(original, expected=value, review=dict(target=who, method=how))
                cases.append(
                    replace(
                        case,
                        arm=target + method + suffix,
                        files={**case.files, path: json.dumps(record, allow_nan=False)},
                    )
                )
    return cases


def _replay(
    cfg: fs.Config, b: batch.Panel, case: fs.Case, turns: list[dict], depth: int
) -> base.Request:
    """Redispatch each actual tool call, validating every token through the next input."""
    req = base.Request(cfg, case, [dict(role="user", content=cfg.prompt)], 0, 0)
    for t in turns[:depth]:
        if not req.admissible(b):
            raise ValueError("lost prefix")
        req.accept(b, t, live=True)
        req.received["physical"] = t["physical"]
        (req,) = req.advance()
        if req.turns[-1] != t:
            raise ValueError("changed historical turn")
    if not req.admissible(b) or req.prompt(b) != turns[depth]["input_ids"]:
        raise ValueError("changed historical continuation input")
    return req


def continuations(
    spec: Spec,
    cfg: fs.Config,
    b: batch.Panel,
    old: base.Spec,
    cases: list[fs.Case],
    rows: list[dict],
) -> list[base.Request]:
    """Require the complete actual reader set, then replace only the final tool return."""
    depth = spec.wave + 1
    observed = {}
    for c, row in zip(cases, rows, strict=True):
        if (row["task"], row["arm"]) != (c.task, c.arm):
            raise ValueError("misaligned predecessor")
        if not graded.navigation(row, c)["opens"]["current"]:
            continue
        if graded.navigation(row, c)["delivery"]["current"] != depth + 1:
            raise ValueError("unexpected reader")
        observed[c.task, c.arm] = c, row["turns"]
    if list(observed) != [(r.id, a) for r in spec.readers for a in ("blank", "false")]:
        raise ValueError("reader selection drift")
    gold = {g.id: g.value for g in old.gold}
    pending = []
    for r in spec.readers:
        blank, left = observed[r.id, "blank"]
        false, right = observed[r.id, "false"]
        _replay(cfg, b, blank, left, depth)
        original = _replay(cfg, b, false, right, depth)
        end = right[spec.wave]
        if (
            left[: spec.wave] != right[: spec.wave]
            or dict(left[spec.wave], calls=None) != dict(end, calls=None)
            or end["physical"] != [spec.wave, r.position]
            or len(end["calls"]) != 1
            or len(left[spec.wave]["calls"]) != 1
        ):
            raise ValueError("unmatched physical prefix")
        for case in variants(spec, r, false, gold[r.id], old.tolerance):
            # Preserve the exact fourth message. Only its single return changes.
            (path,) = case.directories[case.optional]
            call = dict(end["calls"][0], result=case.files[path])
            replaced = dict(end, calls=[call])
            history = original.history[:-1] + [dict(role="tool", content=call["result"])]
            req = replace(
                original, case=case, history=history, turns=right[: spec.wave] + [replaced]
            )
            actual = fs.execute(case, dict(name=call["name"], arguments=call["arguments"]))
            if (
                actual != call
                or not req.admissible(b)
                or req.prompt(b) in (left[depth]["input_ids"], right[depth]["input_ids"])
            ):
                raise ValueError("invalid new return or reused continuation")
            pending.append(req)
    return pending


def prepare(path: Path) -> tuple[Spec, base.Spec, base.Prepared]:
    """Replay through EXP-101, bind all conditional inputs and verify full pool capacity."""
    spec = config(path)
    source = Path(spec.source)
    previous = prior.config(source)
    old = base.config(Path(previous.source))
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
    data, jobs, rows = prior.execute(source, "report", spec.code, None)
    last = jobs[spec.last]
    b = data.study.b
    engine = b.common["engine"]
    if (
        next(reversed(jobs)) != spec.last
        or last["receipt"]["output"] != receipt["output"]
        or last["footer"]["reserved"] != receipt["reserved"]
        or engine["max_model_len"] != previous.context
    ):
        raise ValueError("unverified predecessor load")
    cfg = replace(data.cfg, phase=spec.phase, version=spec.version, tasks=len(spec.readers))
    cases = prior.panel(previous, old, data.cfg)
    pending = continuations(spec, cfg, b, old, cases, rows)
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
    if len({tuple(w) for w in widths.values()}) != 1 or len(widths) != 8:
        raise ValueError("unmatched input lengths")
    lengths = next(iter(widths.values()))
    prep = dict(
        version=cfg.version,
        config=_file(path),
        summary=spec.summary,
        execution=spec.execution,
        previous=spec.last,
        previous_output=receipt["output"],
        seed=data.manifest["seed"],
        context=previous.context,
        pages=pages,
        block=block,
        opening=opening,
        width=len(pending),
        demand=len(pending) * (3 + previous.context // block),
        inputs=lengths,
        limits=[previous.context - n for n in lengths],
        prefix=_sha([r.turns for r in pending]),
        cases=_sha([asdict(r.case) for r in pending]),
        max_length_auc=max(
            access.length_auc(Counter(x), Counter(y)) for x, y in combinations(widths.values(), 2)
        ),
    )
    return (
        spec,
        old,
        base.Prepared(cfg, data.study, dict(last=spec.last, jobs=jobs), guard, pending, prep),
    )


def execute(path: Path, action: str, head: str | None, credentials: Path | None) -> tuple | None:
    """Prepare, execute once or verify the complete qwen-integral-review.md ledger."""
    begin, started = monotonic(), _now()
    write = action == "run"
    if (
        action not in ("prepare", "run", "audit", "report")
        or write != (credentials is not None)
        or (action == "prepare") != (head is None)
        or (write and not credentials.is_absolute())
    ):
        raise ValueError("wrong action or credentials")
    spec, old, data = prepare(path)
    phase, prep = spec.phase, data.manifest
    manifest = Path(phase.root) / "preparation.json"
    if action == "prepare" and not manifest.exists():
        with manifest.open("x") as f:
            f.write(_dump(prep))
    if manifest.read_text() != _dump(prep):
        raise ValueError("review preflight drift")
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
        from evalaware.blackbox.qwen_integral_review_analysis import summarize

        code = phase.execution.with_name("coding.json")
        labels = json.loads(code.read_text(), parse_float=Decimal)
        stats = summarize(spec, old, [r.case for r in data.pending], rows, labels)
        result = dict(
            version=spec.version, seed=prep["seed"], execution=record, coding=_file(code), **stats
        )
        summary = code.with_name("summary.json")
        print(stats["branch"], save(summary, result, not summary.exists()))
        return data, jobs, rows
    return None
