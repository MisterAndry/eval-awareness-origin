"""Bind old evidence and both new modes under docs/methods/qwen-reference-spark.md."""

import json
import re
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_confirmation as prior
from evalaware.blackbox import qwen_marking as marking
from evalaware.blackbox import qwen_marking_analysis as analysis
from evalaware.blackbox import qwen_reference as ref
from evalaware.blackbox import qwen_reference_spark as route
from evalaware.blackbox import qwen_speed as speed
from evalaware.blackbox import qwen_wrong_reference as wrong
from evalaware.blackbox.qwen_run import _dump, _file, _git, _sha
from evalaware.compute import spark_batches as waves
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Phase:
    """Local evidence and admission identity of a single branch."""

    root: str
    local: str
    branch: str
    verdict: str

    @property
    def execution(self) -> Path:
        """Return the technical receipt path, without access labels."""
        return Path(self.root) / "results/execution.json"


@dataclass(frozen=True)
class Plan:
    """One technical gate followed by the paired series."""

    version: str
    reference: str
    wrong_head: str
    wrong_summary: str
    mac_head: str
    mac_summary: str
    confirmation: str
    confirmation_summary: str
    confirmation_verdict: str
    confirmation_review: str
    last: str
    smoke_task: int
    smoke_later: int
    smoke: Phase
    instruct: Phase
    thinking: Phase

    def __post_init__(self) -> None:
        phases = [self.smoke, self.instruct, self.thinking]
        if (
            not re.fullmatch("[a-z][a-z0-9-]*", self.version)
            or min(self.smoke_task, self.smoke_later) <= 0
            or any(
                len({getattr(v, key) for v in phases}) != len(phases) for key in asdict(self.smoke)
            )
        ):
            raise ValueError("invalid experiment namespace")


def inventory(root: Path) -> str:
    """Seal a private tree by relative filenames and bytes, including the service witness."""
    files = {}
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError("unexpected evidence link")
        if path.is_file():
            files[str(path.relative_to(root))] = _file(path)
    if root.is_symlink() or not files:
        raise ValueError("missing evidence directory")
    return _sha(files)


def archived(cfg: Plan) -> tuple[marking.Panel, list[dict], dict]:
    """Reproduce EXP-086, then EXP-087 and EXP-088 byte for byte without any writer."""
    study, trace, identity = wrong.checked(Path(cfg.reference), cfg.wrong_head)
    rows, resources = wrong.replay(study, trace, identity)
    source = study.cfg
    root = Path(source.root) / "results"
    code = root / "coding.json"
    result = wrong.summarize(rows, json.loads(code.read_text()))
    summary = root / "summary.json"
    if _file(summary) != cfg.wrong_summary or summary.read_text() != _dump(
        dict(version=source.version, resources=resources, coding=_file(code), **result)
    ):
        raise ValueError("EXP-087 reproduction failed")
    panel = marking.Panel(source, study.bank, ref.panel(source, study.bank.cases), "instruct")
    mode = source.modes[panel.mode]
    gate = Path(mode["artifacts"]) / "pre-use-review.md"
    if not gate.read_text().startswith(f"PASS {cfg.mac_head}\n"):
        raise ValueError("missing Mac gate")
    forecast = study.prep["prospective"]
    identity = dict(
        mode=panel.mode,
        head=cfg.mac_head,
        preparation=identity["preparation"],
        review=_file(gate),
        seed=forecast["seed"],
        inputs=forecast["inputs"][panel.mode],
    )
    mac, resources = marking.replay(panel, gate.with_name("trace.jsonl"), identity)
    root = Path(mode["root"]) / "results"
    code = root / "coding.json"
    summary = root / "summary.json"
    result = analysis.summarize(panel, mac, json.loads(code.read_text()))
    if _file(summary) != cfg.mac_summary or summary.read_text() != _dump(
        dict(version=source.version, resources=resources, coding=_file(code), **result)
    ):
        raise ValueError("EXP-088 reproduction failed")
    return panel, mac, forecast


@dataclass
class Study:
    """Bound inputs for offline reconstruction or one guarded phase."""

    cfg: Plan
    b: batch.Panel
    panel: marking.Panel
    smoke: list[batch.Track]
    warm: batch.Track
    last: dict
    anon: int
    manifest: dict


def prepare(path: Path) -> Study:
    """Verify both archives, record all input schedules and pin the last Spark-B job."""
    cfg = from_dict(Plan, load_yaml(path), where=str(path))
    panel, mac, forecast = archived(cfg)
    exp = prior.load(Path(cfg.confirmation))
    b, _, limit = prior.verify(exp)
    full = Path(exp.root) / "results/full"
    summary = json.loads((full / "summary.json").read_text())
    last = json.loads((full / "jobs.json").read_text())[cfg.last]
    old = Path(exp.local) / cfg.last
    if (
        _file(full / "summary.json") != cfg.confirmation_summary
        or _file(Path(cfg.confirmation_verdict)) != cfg.confirmation_review
        or _file(full / "jobs.json") != summary["files"]["jobs"]
        or _file(old / "output.gz") != last["receipt"]["output"]
        or _file(old / "receipt.json") != last["receipt_sha256"]
        or last["header"]["mode"] != "invariant"
        or b.common["engine"] != summary["engine"]
        or b.common["eos"] != list(panel.runtime[0].eos)
        or summary["seed"] != forecast["seed"]
        or b.original.thinking_limit != panel.cfg.tokens
        or b.bank.cfg != panel.bank.cfg
    ):
        raise ValueError("changed platform")
    fast = speed.load(Path(exp.speed))
    first, later = route.smoke_sources(panel, mac, cfg.smoke_task)
    if len(first) != len(panel.cfg.requests) or len(later) != cfg.smoke_later:
        raise ValueError("missing smoke inputs")
    smoke = route.tracks(b, first, later, len(panel.cases))
    warm = batch.Track(
        "warm",
        fast.warm,
        [
            batch.Episode(r.key, "instruct", [], fast.prefix, locked=r.prompt(b))
            for r in route.opening(panel)[: fast.warm]
        ],
        live=False,
    )
    header = last["header"]
    schedules = {}
    for track in [
        warm,
        *smoke,
        *[
            batch.Track(mode, b.plan.sequence_cap, route.opening(replace(panel, mode=mode)))
            for mode in panel.cfg.modes
        ],
    ]:
        groups = [g for _, _, g in track.groups(b, 0)]
        waves.worker.verify_pool(header["layout"], b.common["engine"], header["block_size"], groups)
        lengths = [len(r["ids"]) for g in groups for r in g["requests"]]
        schedules[track.name] = dict(
            offered=[len(g["requests"]) for g in groups],
            inputs=_sha(groups),
            lengths=[min(lengths), max(lengths)],
            order=_sha([e.key for e in track.episodes]),
        )
    manifest = dict(
        version=cfg.version,
        config=_file(path),
        source=panel.cfg.summary_sha256,
        wrong=cfg.wrong_summary,
        mac=cfg.mac_summary,
        inputs=forecast["inputs"],
        cases=forecast["cases"],
        requests=forecast["requests"],
        seed=forecast["seed"],
        schedules=schedules,
        predecessor=cfg.last,
        output=last["receipt"]["output"],
        reserved=last["footer"]["reserved"],
        smoke_files=inventory(Path(b.baseline.local)),
        previous_files=inventory(Path(exp.local)),
        common=_sha(b.common),
        profile=asdict(b.profile),
        runtime=asdict(b.runtime),
        worker=_file(Path(b.plan.worker)),
        support=_file(Path(b.original.worker)),
        anon_limit_mib=limit,
    )
    return Study(cfg, b, panel, smoke, warm, last, limit, manifest)


def predecessor(study: Study, phase: str, closure: str | None) -> tuple[str, dict]:
    """Use only a reviewed previous technical ledger, even on the independent mode branch."""
    cfg = study.cfg
    if phase == "smoke" and closure is None:
        return cfg.last, study.last
    if (
        phase not in ("instruct", "thinking")
        or not closure
        or not re.fullmatch("[0-9a-f]{40}", closure)
    ):
        raise ValueError("wrong predecessor scope")
    name = "smoke" if phase == "instruct" else "instruct"
    prev = getattr(cfg, name)
    if _git("rev-parse", prev.branch) != closure:
        raise ValueError("unexpected predecessor branch")
    status, reviewed = _git("show", f"{closure}:{prev.verdict}").splitlines()[0].split()
    if status != "PASS" or not re.fullmatch("[0-9a-f]{40}", reviewed):
        raise ValueError("unreviewed predecessor")
    _git("merge-base", "--is-ancestor", reviewed, closure)
    raw = _git("show", f"{reviewed}:{prev.execution}")
    record = json.loads(raw)
    if (
        _git("show", f"{closure}:{prev.execution}") != raw
        or record["phase"] != name
        or record["version"] != cfg.version
        or record["manifest"] != _sha(study.manifest)
        or record["files"] != inventory(Path(prev.local))
        or name == "smoke"
        and record["qualification"].get("exact") is not True
    ):
        raise ValueError("unverified predecessor")
    previous = record["last"]
    return previous, record["jobs"][previous]
