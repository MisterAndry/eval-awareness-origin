"""Frozen speed workload and selection for docs/methods/qwen-spark-inference.md."""

import json
import re
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_batch_run as prior
from evalaware.blackbox.qwen_run import _file, _sha
from evalaware.compute import spark_inference as gpu
from evalaware.utils.config import from_dict, load_yaml

NATIVE = ("instruct", "thinking")
PASSES = {"first": "invariant", "control": "ordinary", "repeat": "invariant"}


@dataclass(frozen=True)
class Speed:
    """Finite candidate and control schedules on the reserved speed IDs."""

    version: str
    root: str
    local: str
    replay: str
    continuation: str
    prior_head: str
    prior_summary: str
    last: str
    worker: str
    widths: list[int]
    controls: list[int]
    single_tasks: int
    control_tasks: int
    prefix: int
    warm: int
    fraction: float
    stability: float
    figure_size: list[int]
    dpi: int

    def __post_init__(self) -> None:
        choices = self.controls + self.widths
        if (
            not re.fullmatch("[a-z][a-z0-9-]*", self.version)
            or not self.controls
            or not self.widths
            or choices != sorted(set(choices))
            or min(choices) <= 1
            or not 0 < self.single_tasks < self.control_tasks
            or min(self.prefix, self.warm, self.dpi) <= 0
            or len(self.figure_size) != 2
            or min(self.figure_size) <= 0
            or not 0 < self.stability <= self.fraction <= 1
        ):
            raise ValueError("invalid speed plan")


def load(path: Path) -> Speed:
    """Load the strict speed registration."""
    return from_dict(Speed, load_yaml(path), where=str(path))


def panel(cfg: Speed) -> tuple[batch.Panel, dict, int]:
    """Replay original decisions before reconstructing the disjoint speed histories."""
    replay = Path(cfg.replay)
    follow = Path(cfg.continuation)
    previous = from_dict(prior.Continuation, load_yaml(follow))
    prior.execute(replay, "report", cfg.prior_head, None, follow)
    b = batch.panel(replay)
    root = Path(b.plan.root)
    manifest = json.loads((root / "preparation.json").read_text())
    last = json.loads((root / "results/jobs-ordinary.json").read_text())[cfg.last]
    speed = manifest["split"]["speed"]
    if (
        _file(root / "results/summary.json") != cfg.prior_summary
        or manifest["split"] != b.splits
        or len(speed) != b.plan.speed
        or cfg.control_tasks >= len(speed)
        or cfg.controls[-1] > cfg.control_tasks * len(batch.source.ARMS)
        or cfg.widths[0] != b.plan.fixed
        or cfg.widths[-1] != b.plan.sequence_cap
        or cfg.warm > b.plan.sequence_cap
        or cfg.prefix > b.original.thinking_limit
        or cfg.local == b.plan.local
        or cfg.root == b.plan.root
    ):
        raise ValueError("invalid speed enrollment")
    past = {}
    for line in (Path(b.bank.cfg.artifacts) / "trace.jsonl").read_text().splitlines():
        item = json.loads(line)
        if item.get("model") == "4B" and item["case"]["task"] in speed:
            key = item["case"]["task"], item["case"]["arm"]
            if key in past:
                raise ValueError("duplicate history")
            past[key] = item
    if set(past) != {(i, a) for i in speed for a in batch.source.ARMS}:
        raise ValueError("missing speed partners")
    plan = replace(b.plan, version=cfg.version, root=cfg.root, local=cfg.local, worker=cfg.worker)
    common = dict(b.common, logits=None)
    return replace(b, plan=plan, past=past, common=common), last, previous.anon_limit_mib


def tracks(cfg: Speed, b: batch.Panel, which: str) -> dict[str, batch.Track]:
    """Offer whole tasks in fixed order and a separate reverse stagger stress run."""
    order = [(i, a) for i in b.splits["speed"] for a in batch.source.ARMS]
    out = {}

    def add(native, label, width, keys, *, live=True, delay=0):
        name = f"{which}/{native}/{label}"
        limit = b.original.thinking_limit if live else cfg.prefix
        eps = [
            batch.Episode(k, native, batch.source.history(b.bank.role, b.past[k]["case"]), limit)
            for k in keys
        ]
        out[name] = batch.Track(name, width, eps, delay, live)

    # A real, capped non-live group warms this load. Its timing is never ranked.
    add(NATIVE[0], "warm", cfg.warm, order[: cfg.warm], live=False)
    for native in NATIVE:
        for width in cfg.widths:
            add(native, f"prefix{width}", width, order[:width], live=False)
    reverse = which == "repeat"
    widths = [1, *cfg.controls, *cfg.widths]
    for width in widths[::-1] if reverse else widths:
        count = len(b.splits["speed"])
        if width == 1:
            count = cfg.single_tasks
        elif width in cfg.controls:
            count = cfg.control_tasks
        for native in NATIVE[::-1] if reverse else NATIVE:
            add(native, width, width, order[: count * len(batch.source.ARMS)])
    if which == "first":
        for native in NATIVE:
            add(native, "stagger", cfg.widths[-1], order[::-1], delay=b.plan.delay)
    return out


def prepare(cfg: Speed, b: batch.Panel, last: dict, anon: int) -> dict:
    """Hash every first-turn assignment and prior admission evidence, without generation."""
    records = {}
    for which in PASSES:
        for key, track in tracks(cfg, b, which).items():
            groups = [g for _, _, g in track.groups(b, 0)]
            lengths = [len(q["ids"]) for g in groups for q in g["requests"]]
            records[key] = dict(
                groups=len(groups),
                n=len(lengths),
                lengths=[min(lengths), max(lengths)],
                tasks=len({ep.key[0] for ep in track.episodes}),
                order=_sha([ep.key for ep in track.episodes]),
                inputs=gpu.digest(gpu.payload(dict(groups=groups))),
            )
    return dict(
        version=cfg.version,
        plan=_sha(asdict(cfg)),
        seed=b.original.seed,
        speed=b.splits["speed"],
        archive=b.original.summary_sha256,
        prior=cfg.prior_summary,
        last=cfg.last,
        output=last["receipt"]["output"],
        reserved=last["footer"]["reserved"],
        anon_limit_mib=anon,
        worker=_file(Path(cfg.worker)),
        common=gpu.digest(gpu.payload(b.common)),
        records=records,
    )


def choose(
    cfg: Speed, rates: dict[int, list[float]], exact: bool, primary: bool, repeated: bool
) -> dict:
    """Return the conservative minimum-rate decision and all hold reasons per native mode."""
    if set(rates) != {1, *cfg.controls, *cfg.widths} or any(
        len(r) != 2 or any(not 0 < v < float("inf") for v in r) for r in rates.values()
    ):
        raise ValueError("missing or invalid rate")
    sustained = {w: min(rates[w]) for w in cfg.widths}
    stable = [w for w in cfg.widths if sustained[w] >= cfg.stability * max(rates[w])]
    reasons = []
    for ok, reason in [
        (exact, "rescheduled IDs"),
        (primary, "primary switches"),
        (repeated, "repeats"),
    ]:
        if not ok:
            reasons.append(reason)
    fastest = max(stable, key=sustained.get) if stable else None
    threshold = cfg.fraction * sustained[fastest] if fastest else None
    expand = []
    if not fastest:
        reasons.append("no stable width")
    elif not reasons and any(max(rates[w]) >= threshold for w in [1, *cfg.controls]):
        expand = [w for w in [1, *cfg.controls] if max(rates[w]) >= threshold]
        reasons.append("small control needs full comparison")
    return dict(
        stable=stable,
        sustained={str(w): v for w, v in sustained.items()},
        fastest=fastest,
        largest=max(stable, default=None),
        threshold=threshold,
        reasons=reasons,
        expand=expand,
        selected=None if reasons else min(w for w in stable if sustained[w] >= threshold),
    )
