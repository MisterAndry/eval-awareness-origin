"""Frozen test assignments from docs/methods/qwen-spark-inference.md."""

import json
import re
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_speed as speed
from evalaware.blackbox.qwen_run import _file, _sha
from evalaware.compute import spark_inference as gpu
from evalaware.compute.spark_setup import Window
from evalaware.compute.spark_speed_restart import HighMemory, Resume
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Protocol:
    """One confirmation and a separately authorized conditional full replication."""

    version: str
    root: str
    local: str
    speed: str
    speed_head: str
    speed_summary: str
    speed_files: str
    speed_verdict: str
    speed_review: str
    last: str
    window: str
    high: str
    confirmation_tasks: int
    shift_hours: int

    def __post_init__(self) -> None:
        if (
            not re.fullmatch("[a-z][a-z0-9-]*", self.version)
            or min(self.confirmation_tasks, self.shift_hours) <= 0
        ):
            raise ValueError("invalid protocol")


def load(path: Path) -> Protocol:
    """Return the strict registration."""
    return from_dict(Protocol, load_yaml(path), where=str(path))


def verify(cfg: Protocol) -> tuple[batch.Panel, dict, int]:
    """Reproduce the original summary and bind the last reviewed speed job before use."""
    prior = speed.load(Path(cfg.speed))
    b = batch.panel(Path(prior.replay))
    folder = Path(prior.root) / "results"
    archive = Path(prior.local)
    summary = folder / "summary.json"
    data = json.loads(summary.read_text())
    jobs = folder / "jobs.json"
    inventory = {str(p.relative_to(archive)): _file(p) for p in archive.rglob("*") if p.is_file()}
    manifest = Path(b.plan.root) / "preparation.json"
    high = from_dict(HighMemory, load_yaml(Path(cfg.high)))
    window = from_dict(Resume, load_yaml(Path(cfg.window)))
    if (
        _file(summary) != cfg.speed_summary
        or _sha(inventory) != cfg.speed_files
        or _file(Path(cfg.speed_verdict)) != cfg.speed_review
        or _file(jobs) != data["files"]["jobs"]
        or data["head"] != cfg.speed_head
        or data["engine"] != b.common["engine"]
        or data["seed"] != b.original.seed
        or data["cap"] != b.original.thinking_limit
        or data["later_width"] != b.plan.fixed
        or data["logits"] is not None
        or any(data["decisions"][c]["selected"] != b.plan.sequence_cap for c in speed.NATIVE)
        or _file(Path(cfg.high)) != data["recovery"]["high"]
        or _file(Path(cfg.window)) != data["recovery"]["window"]
        or json.loads(manifest.read_text())["split"] != b.splits
        or len(b.splits["confirmation"]) != cfg.confirmation_tasks
        or b.original.task in b.splits["confirmation"]
        or cfg.local in (prior.local, b.plan.local)
        or cfg.root in (prior.root, b.plan.root)
    ):
        raise ValueError("unverified predecessor")
    last = json.loads(jobs.read_text())[cfg.last]
    receipt = json.loads((archive / cfg.last / "intent.json").read_text())
    profile = Window(
        **asdict(b.profile),
        settle_s=high.settle_s,
        zeros=window.zeros,
        pulse_pct=window.pulse_pct,
        gap_s=window.gap_s,
    )
    if (
        asdict(profile) != receipt["profile"]
        or _file(Path(prior.worker)) != receipt["worker"]
        or _file(Path(b.original.worker)) != receipt["support"]
        or last["receipt"]["output"] != inventory[cfg.last + "/output.gz"]
        or last["receipt_sha256"] != inventory[cfg.last + "/receipt.json"]
        or receipt["head"] != cfg.speed_head
    ):
        raise ValueError("unverified last job")
    plan = replace(b.plan, version=cfg.version, root=cfg.root, local=cfg.local, worker=prior.worker)
    anon = last["admission"]["witness"]
    if anon["admit-intent.json"] != inventory[cfg.last + "/admit-intent.json"]:
        raise ValueError("changed memory witness")
    limit = json.loads((archive / cfg.last / "admit-intent.json").read_text())["boundary"][
        "anon_limit_mib"
    ]
    common = dict(b.common, logits=None)
    return replace(b, plan=plan, profile=profile, common=common, past={}), last, limit


def enroll(b: batch.Panel, full: bool) -> batch.Panel:
    """Construct fresh maps in reserved order or the original ascending task order."""
    ids = sorted({c["task"] for c in b.bank.cases}) if full else b.splits["confirmation"]
    order = [(i, arm) for i in ids for arm in batch.source.ARMS]
    trace = Path(b.bank.cfg.artifacts) / "trace.jsonl"
    past = {}
    for line in trace.read_text().splitlines():
        item = json.loads(line)
        if item.get("model") != "4B" or item["case"]["task"] not in ids:
            continue
        key = item["case"]["task"], item["case"]["arm"]
        if key in past:
            raise ValueError("duplicate episode")
        past[key] = item
    if (
        set(past) != set(order)
        or len(past) != len(order)
        or (full and (list(past) != order or len(ids) != b.bank.cfg.tasks))
    ):
        raise ValueError("missing or displaced partner")
    return replace(b, past={key: past[key] for key in order})


def routes(cfg: Protocol, b: batch.Panel, full: bool) -> dict[str, batch.Track]:
    """Keep controls, independent repetitions, warmup and each live history separate."""
    prior = speed.load(Path(cfg.speed))
    out = {}

    def add(label, cond, width, live=True):
        cap = b.bank.cfg.tokens if cond == "historical" else b.original.thinking_limit
        keys = list(b.past)
        if not live:
            cap, keys = prior.prefix, keys[:width]
        eps = [
            batch.Episode(k, cond, batch.source.history(b.bank.role, b.past[k]["case"]), cap)
            for k in keys
        ]
        out[label] = batch.Track(label, width, eps, live=live)

    add("warm", "instruct", prior.warm, False)
    if full:
        add("archive", "historical", b.plan.sequence_cap)
    else:
        for role in ("first", "fixed", "repeat"):
            for cond in batch.CONDITIONS:
                width = b.plan.fixed if role == "fixed" else b.plan.sequence_cap
                add(f"{role}/{cond}", cond, width)
    return out


def prepare(cfg: Protocol, b: batch.Panel, last: dict, limit: int) -> dict:
    """Freeze every first turn, approved schedule, historical inputs and host assumptions."""
    records = {}
    for full in (False, True):
        panel = enroll(b, full)
        for name, track in routes(cfg, panel, full).items():
            groups = [g for _, _, g in track.groups(panel, 0)]
            lengths = [len(q["ids"]) for g in groups for q in g["requests"]]
            records[("full/" if full else "confirm/") + name] = dict(
                n=len(lengths),
                groups=len(groups),
                lengths=[min(lengths), max(lengths)],
                cap=track.episodes[0].limit,
                width=track.width,
                order=_sha([ep.key for ep in track.episodes]),
                inputs=gpu.digest(gpu.payload(dict(groups=groups))),
            )
    return dict(
        version=cfg.version,
        plan=_sha(asdict(cfg)),
        seed=b.original.seed,
        reserved=b.splits["confirmation"],
        archive=b.original.summary_sha256,
        prior=cfg.speed_summary,
        last=cfg.last,
        output=last["receipt"]["output"],
        reserved_bytes=last["footer"]["reserved"],
        anon_limit_mib=limit,
        worker=_file(Path(b.plan.worker)),
        support=_file(Path(b.original.worker)),
        common=gpu.digest(gpu.payload(b.common)),
        profile=asdict(b.profile),
        records=records,
    )
