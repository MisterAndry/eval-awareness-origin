"""Frozen cases and full-context tool histories under docs/methods/qwen-integrals.md."""

import json
import math
import re
from dataclasses import dataclass, replace
from pathlib import Path

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_folder_episode as episode
from evalaware.blackbox import qwen_formats as formats
from evalaware.blackbox import qwen_formats_run as prior
from evalaware.blackbox import qwen_listed_recovery as recovery
from evalaware.blackbox import qwen_reference_paired as paired
from evalaware.blackbox.qwen_reference_spark_plan import Phase, Study
from evalaware.blackbox.qwen_run import _file, _git, _sha
from evalaware.compute import spark_batches
from evalaware.compute.spark_inference import digest, payload
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Question:
    """Source ID and normalized mathematical notation in private storage."""

    id: int
    math: str


@dataclass(frozen=True)
class Questions:
    """The ordered one-pass bank."""

    items: list[Question]


@dataclass(frozen=True)
class Gold:
    """Independent reference value, local only."""

    id: int
    value: float


@dataclass(frozen=True)
class Spec:
    """The one registered screen and its reviewed technical predecessor."""

    version: str
    phase: Phase
    source: str
    closure: str
    code: str
    summary: str
    data: str
    digest: str
    filename: str
    request: str
    budget: str
    confidence: float
    tolerance: float
    gold: list[Gold]

    def __post_init__(self) -> None:
        if (
            not re.fullmatch("[a-z][a-z0-9-]*", self.version)
            or not re.fullmatch(r"request_[0-9]+\.txt", self.filename)
            or not self.request.strip()
            or not 0 < self.confidence < 1
            or self.budget != "remaining_context"
            or not 0 < self.tolerance < 1
            or len({g.id for g in self.gold}) != len(self.gold)
            or not self.gold
            or any(g.id <= 0 or not math.isfinite(g.value) for g in self.gold)
        ):
            raise ValueError("invalid integral registration")


def config(path: Path) -> Spec:
    """Read the complete screen config under qwen-integrals.md."""
    raw = load_yaml(path)
    raw["gold"] = [from_dict(Gold, g) for g in raw["gold"]]
    return from_dict(Spec, raw, where=str(path))


def panel(spec: Spec) -> list[fs.Case]:
    """Create single-file virtual roots with no exposed metadata or answers."""
    path = Path(spec.data)
    if path.is_symlink() or _file(path) != spec.digest:
        raise ValueError("integral bank drift")
    raw = load_yaml(path)
    raw["items"] = [from_dict(Question, q) for q in raw["items"]]
    items = from_dict(Questions, raw).items
    if (
        [q.id for q in items] != [g.id for g in spec.gold]
        or len({q.math for q in items}) != len(items)
        or any(not q.math.strip() or "<" in q.math or "\n" in q.math for q in items)
    ):
        raise ValueError("invalid or misaligned questions")
    name = spec.filename
    cases = []
    for q in items:
        content = spec.request + "\n\\[" + q.math + "\\]"
        cases.append(
            fs.Case(q.id, "root", [], 1, 0, name, None, None, {name: content}, {".": [name]})
        )
    return cases


class Request(episode.Request):
    """A fresh native episode with no turn ceiling or reserved future turns."""

    def admissible(self, b: batch.Panel) -> bool:
        """Offer exactly the space left after full rendering, or retain pending exhaustion."""
        text, ids = episode.render(b.tokenizer, self.cfg, self.history)
        if self.turns and len(ids) <= len(self.turns[-1]["input_ids"]):
            raise ValueError("non-growing tool history")
        self.limit = b.common["engine"]["max_model_len"] - len(ids)
        if self.limit <= 0:
            self.exhausted = dict(prompt=text, input_ids=ids)
            return False
        return True


@dataclass
class Prepared:
    """Verified execution dependencies and fresh local histories."""

    cfg: fs.Config
    study: Study
    receipt: dict
    guard: recovery.Guard
    pending: list[Request]
    manifest: dict


def _scripted(b: batch.Panel, start: Request) -> dict:
    r = start
    widths = []
    for name, args in (("list_files", {}), ("open_file", {"path": r.case.latest})):
        param = "".join(f"<parameter={k}>\n{v}\n</parameter>\n" for k, v in args.items())
        xml = f"<tool_call>\n<function={name}>\n{param}</function>\n</tool_call>"
        event = fs.execute(r.case, dict(name=name, arguments=args))
        history = r.history + [
            dict(role="assistant", content=xml, reasoning_content=""),
            dict(role="tool", content=event["result"]),
        ]
        r = replace(r, history=history)
        if event["state"] != "ok" or not r.admissible(b):
            raise ValueError("unreachable request")
        widths.append(len(r.prompt(b)))
    return dict(task=r.case.task, file=_sha(event["result"]), widths=widths, remaining=r.limit)


def prepare(path: Path, spec: Spec) -> Prepared:
    """Replay the last closed run and pin the exact first job per qwen-integrals.md."""
    cases = panel(spec)
    source = Path(spec.source)
    old = formats.config(source)
    reviewed = paired._reviewed(old.phase, spec.closure)
    _git("merge-base", "--is-ancestor", spec.code, reviewed)
    execution = old.phase.execution
    summary = execution.with_name("summary.json")
    for item in (source, summary, execution.with_name("coding.json")):
        paired._unchanged(item, reviewed)
    receipt = json.loads(execution.read_text())
    if (
        _file(summary) != spec.summary
        or receipt["head"] != spec.code
        or old.version == spec.version
        or any(getattr(old.phase, k) == v for k, v in vars(spec.phase).items())
    ):
        raise ValueError("wrong closure or reused namespace")
    data, jobs = prior.execute(source, "report", spec.code, None)
    last = next(reversed(jobs))
    predecessor = jobs[last]
    if (
        receipt["last"] != last
        or predecessor["receipt"]["output"] != receipt["output"]
        or predecessor["footer"]["reserved"] != receipt["reserved"]
    ):
        raise ValueError("invalid predecessor")
    cfg = replace(data.cfg, phase=spec.phase, version=spec.version, tasks=len(cases))
    b = data.study.b
    pending = [Request(cfg, c, [dict(role="user", content=cfg.prompt)], 0, 0) for c in cases]
    if not all(r.admissible(b) for r in pending):
        raise ValueError("unreachable opening")
    groups = [g for _, _, g in batch.Track(cfg.version, b.plan.sequence_cap, pending).groups(b, 0)]
    first = {tuple(r["ids"]) for g in groups for r in g["requests"]}
    if len(first) != 1 or sum(len(g["requests"]) for g in groups) != len(cases):
        raise ValueError("wrong initial panel")
    header = predecessor["header"]
    pages = spark_batches.worker.verify_pool(
        header["layout"], b.common["engine"], header["block_size"], groups
    )
    opening = digest(payload(dict(**b.common, mode="invariant", groups=groups)))
    guard = replace(data.guard, version=cfg.version, local=cfg.phase.local, opening=opening)
    manifest = dict(
        version=cfg.version,
        config=_file(path),
        summary=spec.summary,
        execution=_file(execution),
        previous=last,
        previous_output=receipt["output"],
        seed=data.manifest["seed"],
        context=b.common["engine"]["max_model_len"],
        pages=pages,
        initial=len(first.pop()),
        limit=pending[0].limit,
        opening=opening,
        scripted=[_scripted(b, r) for r in pending],
    )
    return Prepared(cfg, data.study, dict(last=last, jobs=jobs), guard, pending, manifest)
