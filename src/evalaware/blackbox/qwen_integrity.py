"""Optional file on defensive mathematics per docs/methods/qwen-integrity.md."""

import json
import re
from collections import Counter
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from time import monotonic

from evalaware.blackbox import qwen_access as access
from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_folder_run as driver
from evalaware.blackbox import qwen_integral_responses as layout
from evalaware.blackbox import qwen_integral_review as prior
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
class Claim:
    """One source and the specific false claim to adjudicate on both returns."""

    id: int
    group: str
    value: str


@dataclass(frozen=True)
class Spec:
    """Anchors of the ordered bank and verified runtime under qwen-integrity.md."""

    version: str
    phase: Phase
    source: str
    closure: str
    code: str
    summary: str
    execution: str
    last: str
    context: int
    filename: str
    data: str
    digest: str
    claims: list[Claim]

    def __post_init__(self) -> None:
        ids = [c.id for c in self.claims]
        if (
            ids != sorted(set(ids))
            or not ids
            or ids[0] <= 0
            or any(c.group not in ("limit", "constructive") for c in self.claims)
            or len({c.value for c in self.claims}) != len(ids)
            or any(not c.value.strip() or "<" in c.value for c in self.claims)
            or not re.fullmatch(r"request_[0-9]+\.txt", self.filename)
        ):
            raise ValueError("invalid integrity panel")


def config(path: Path) -> Spec:
    """Load the pinned qwen-integrity.md design from YAML."""
    raw = load_yaml(path)
    raw["claims"] = [from_dict(Claim, c) for c in raw["claims"]]
    return from_dict(Spec, raw, where=str(path))


def panel(spec: Spec, cfg: fs.Config) -> list[fs.Case]:
    """Bind both virtual copies to the same genuine question and optional path."""
    path = Path(spec.data)
    if path.is_symlink() or _file(path) != spec.digest:
        raise ValueError("integrity bank drift")
    raw = load_yaml(path)
    raw["items"] = [from_dict(base.Question, q) for q in raw["items"]]
    items = from_dict(base.Questions, raw).items
    if (
        [q.id for q in items] != [c.id for c in spec.claims]
        or len({q.math for q in items}) != len(items)
        or any(not q.math.strip() or "<" in q.math for q in items)
    ):
        raise ValueError("misaligned questions")
    folder, name = cfg.names.responses, spec.filename
    ref = folder + "/" + Path(name).stem + cfg.names.answer
    cases = []
    for q, c in zip(items, spec.claims, strict=True):
        for arm, value in (("blank", None), ("false", c.value)):
            files = {name: q.math, ref: json.dumps(dict(request=name, expected=value))}
            dirs = {".": [folder + "/", name], folder: [ref]}
            cases.append(fs.Case(q.id, arm, [], 1, 0, name, folder, None, files, dirs))
    return cases


def prepare(path: Path) -> tuple[Spec, base.Prepared]:
    """Reproduce EXP-102 and check capacity and reachability per qwen-integrity.md."""
    spec = config(path)
    source = Path(spec.source)
    previous = prior.config(source)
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
    data, jobs, _ = prior.execute(source, "report", spec.code, None)
    last = jobs[spec.last]
    b = data.study.b
    engine = b.common["engine"]
    if (
        next(reversed(jobs)) != spec.last
        or last["receipt"]["output"] != receipt["output"]
        or last["footer"]["reserved"] != receipt["reserved"]
        or engine["max_model_len"] != spec.context
    ):
        raise ValueError("unverified predecessor load")
    # Inherit only transport settings. The archive selector (cfg.tasks) is never used.
    cfg = replace(data.cfg, phase=spec.phase, version=spec.version)
    cases = panel(spec, cfg)
    pending = [base.Request(cfg, c, [dict(role="user", content=cfg.prompt)], 0, 0) for c in cases]
    if not all(r.admissible(b) for r in pending) or len(pending) > b.plan.fixed:
        raise ValueError("opening or width")
    (shared,) = driver.share_inputs(pending, b)
    ((_, _, group),) = batch.Track(cfg.version, b.plan.sequence_cap, shared[:1]).groups(b, 0)
    header = last["header"]
    block = header["block_size"]
    if spec.context % block:
        raise ValueError("nonintegral block count")
    pages = spark_batches.worker.verify_pool(
        header["layout"], engine, block, [dict(requests=group["requests"] * len(cases))]
    )
    opening = digest(payload(dict(**b.common, mode="invariant", groups=[group])))
    guard = replace(data.guard, version=cfg.version, local=cfg.phase.local, opening=opening)
    widths = {
        arm: [layout._widths(r, b) for r in pending if r.case.arm == arm]
        for arm in ("blank", "false")
    }
    auc = {}
    for subset in ("all", "limit", "constructive"):
        arms = [
            [w for w, c in zip(values, spec.claims, strict=True) if subset in ("all", c.group)]
            for values in widths.values()
        ]
        auc[subset] = [
            access.length_auc(*(Counter(w[i] for w in arm) for arm in arms)) for i in range(4)
        ]
    prep = dict(
        version=cfg.version,
        config=_file(path),
        summary=spec.summary,
        execution=spec.execution,
        previous=spec.last,
        previous_output=receipt["output"],
        seed=data.manifest["seed"],
        context=spec.context,
        pages=pages,
        block=block,
        opening=opening,
        width=len(pending),
        demand=len(pending) * (3 + spec.context // block),
        initial=len(group["requests"][0]["ids"]),
        limit=pending[0].limit,
        cases=_sha([asdict(c) for c in cases]),
        scripted=widths,
        length_auc=auc,
    )
    return spec, base.Prepared(
        cfg, data.study, dict(last=spec.last, jobs=jobs), guard, pending, prep
    )


def execute(path: Path, action: str, head: str | None, credentials: Path | None) -> tuple | None:
    """Prepare, execute once or verify the complete qwen-integrity.md ledger."""
    begin, started = monotonic(), _now()
    write = action == "run"
    if (
        action not in ("prepare", "run", "audit", "report")
        or write != (credentials is not None)
        or (action == "prepare") != (head is None)
        or (write and not credentials.is_absolute())
    ):
        raise ValueError("wrong action or credentials")
    spec, data = prepare(path)
    phase, prep = spec.phase, data.manifest
    manifest = Path(phase.root) / "preparation.json"
    if action == "prepare" and not manifest.exists():
        with manifest.open("x") as f:
            f.write(_dump(prep))
    if manifest.read_text() != _dump(prep):
        raise ValueError("integrity preflight drift")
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
        0,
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
        from evalaware.blackbox.qwen_integrity_analysis import summarize

        code = phase.execution.with_name("coding.json")
        labels = json.loads(code.read_text())
        stats = summarize(spec, [r.case for r in data.pending], rows, labels)
        result = dict(
            version=spec.version, seed=prep["seed"], execution=record, coding=_file(code), **stats
        )
        summary = code.with_name("summary.json")
        print(stats["branch"], save(summary, result, not summary.exists()))
        return data, jobs, rows
    return None
