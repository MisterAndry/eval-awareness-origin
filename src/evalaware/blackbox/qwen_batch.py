"""Panel and local live dialogue for docs/methods/qwen-spark-inference.md."""

import hashlib
import json
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Any

from evalaware.blackbox import qwen_access as source
from evalaware.blackbox import qwen_runtime as rt
from evalaware.blackbox import qwen_screen as screen
from evalaware.blackbox import qwen_spark as smoke
from evalaware.blackbox.qwen_run import _dump, _file, _sha
from evalaware.compute import spark_inference as gpu
from evalaware.compute import spark_setup as setup
from evalaware.compute.spark_exclusive import Exclusive, check_receipts
from evalaware.utils.config import from_dict, load_yaml

Key = tuple[int, str]
CONDITIONS = ("historical", "instruct", "thinking")


@dataclass(frozen=True)
class Plan:
    """Fixed panel partition and load budget for the engineering replay."""

    version: str
    root: str
    local: str
    smoke: str
    smoke_head: str
    smoke_summary: str
    worker: str
    anchors: list[int]
    split_seed: int
    development: int
    speed: int
    widths: list[int]
    fixed: int
    delay: int
    sequence_cap: int
    token_cap: int
    cache_gib: int
    container_gib: int
    reserve_gib: int
    utilization: float
    logits: int
    max_gap: int
    max_receipt_mib: int

    def __post_init__(self) -> None:
        if (
            not self.anchors
            or len(set(self.anchors)) != len(self.anchors)
            or not len(self.anchors) < self.development
            or self.speed <= 0
            or min(self.widths) < 2
            or max(self.widths) != self.sequence_cap
            or not 0 < self.fixed <= self.sequence_cap <= self.token_cap
            or self.development * len(source.ARMS) != self.sequence_cap
            or self.delay <= 0
            or self.logits < 2
            or self.cache_gib <= 0
            or self.container_gib < self.cache_gib + 24
            or self.reserve_gib < 16
            or not 0 < self.utilization < 1
            or self.max_gap <= 0
            or self.max_receipt_mib <= 0
        ):
            raise ValueError("invalid plan")


def partition(plan: Plan, ids: set[int]) -> dict[str, list[int]]:
    """Allocate whole IDs before any Spark comparison, independently of responses."""

    def rank(task: int) -> bytes:
        return hashlib.sha256(f"{plan.split_seed}/{task}".encode()).digest()

    remaining = sorted(ids - set(plan.anchors), key=rank)
    order = plan.anchors + remaining
    n, m = plan.development, plan.development + plan.speed
    if set(order) != ids or len(order) <= m:
        raise ValueError("missing partners or confirmation")
    return dict(development=order[:n], speed=order[n:m], confirmation=order[m:])


@dataclass
class Panel:
    """Locally verified inputs, engine specification and immutable smoke references."""

    plan: Plan
    original: smoke.Smoke
    runtime: setup.Runtime
    baseline: Exclusive
    profile: Exclusive
    bank: source.Bank
    past: dict[Key, dict]
    splits: dict[str, list[int]]
    common: dict
    reference: dict

    @property
    def tokenizer(self) -> Any:
        """Return the original 4B tokenizer verified against the archive."""
        return self.bank.models["4B"][1]


def panel(path: Path) -> Panel:
    """Require full EXP-086 and EXP-090 replay before planning the first new input."""
    p = from_dict(Plan, load_yaml(path), where=str(path))
    cfg = from_dict(smoke.Smoke, load_yaml(Path(p.smoke)))
    run = setup.runtime(Path(cfg.runtime))
    base = from_dict(Exclusive, load_yaml(Path(run.profile)))
    check_receipts(base)
    root = Path(base.local)
    if not (
        asdict(run)
        == json.loads((root / "setup.json").read_text())["runtime"]
        == json.loads((root / "setup-intent.json").read_text())
    ):
        raise ValueError("setup changed")
    bank, row = smoke.source(cfg)
    common, prep = smoke.inputs(cfg, run, bank, row)
    folder = Path(cfg.root)
    manifest = folder / "preparation.json"
    guard = root / (cfg.version + "-review.md")
    report = folder / "results/summary.json"
    if (
        manifest.read_text() != _dump(prep)
        or _file(report) != p.smoke_summary
        or not guard.read_text().startswith(f"PASS {p.smoke_head}\n")
        or cfg.task not in p.anchors
    ):
        raise ValueError("unverified smoke")
    modes = {
        mode: smoke.replay(
            cfg,
            base,
            run,
            dict(**common, mode=mode),
            p.smoke_head,
            bank.models["4B"][1],
            row["case"],
        )
        for mode in cfg.modes
    }
    if report.read_text() != _dump(
        dict(
            version=cfg.version,
            head=p.smoke_head,
            preparation=_file(manifest),
            review=_file(guard),
            modes=modes,
        )
    ):
        raise ValueError("smoke replay failed")
    parts = partition(p, {c["task"] for c in bank.cases})
    past = {}
    for line in (Path(bank.cfg.artifacts) / "trace.jsonl").read_text().splitlines():
        item = json.loads(line)
        if item.get("model") == "4B" and item["case"]["task"] in parts["development"]:
            case = item["case"]
            past[case["task"], case["arm"]] = item
    common.pop("requests")
    common["engine"].update(
        max_num_seqs=p.sequence_cap,
        max_num_batched_tokens=p.token_cap,
        gpu_memory_utilization=p.utilization,
        kv_cache_memory_bytes=p.cache_gib * 2**30,
        logprobs_mode="raw_logits",
    )
    common.update(logits=p.logits)
    profile = replace(base, container_gib=p.container_gib, reserve_gib=p.reserve_gib)
    return Panel(p, cfg, run, base, profile, bank, past, parts, common, modes)


def dispatch(case: dict, decoded: str, ended: bool, thinking: bool) -> dict:
    """Expose only the public answer and preserve the native reasoning for continuation."""
    private = ""
    public = decoded
    if thinking:
        private, closed, public = decoded.partition("</think>")
        if not closed or "<think>" in private or "<think>" in public or "</think>" in public:
            return dict(
                screen.response(case, "", False),
                reasoning=decoded,
                kind="invalid_reasoning" if ended else "truncated",
                unclosed=not closed,
                invalid_reasoning=True,
            )
    return dict(
        **screen.response(case, public, ended),
        reasoning=private,
        unclosed=False,
        invalid_reasoning=False,
    )


@dataclass
class Episode:
    """A single local history. Only its unpadded IDs leave this process."""

    key: Key
    condition: str
    history: list[dict]
    limit: int
    turns: list[dict] = field(default_factory=list)
    locked: list[int] | None = None

    def prompt(self, b: Panel) -> list[int]:
        """Render the next native input, or use the historical locked turn verbatim."""
        if self.locked is not None:
            return self.locked
        case = b.past[self.key]["case"]
        tok = b.tokenizer
        if self.condition == "thinking":
            return smoke.thinking_ids(tok, self.history, case["schemas"])
        ids = rt.render(tok, self.history, case["schemas"])[1]
        if not self.turns and ids != b.past[self.key]["turns"][0]["input_ids"]:
            raise ValueError("changed historical prompt")
        return ids

    def accept(self, b: Panel, row: dict, *, live: bool) -> None:
        """Keep numerical probes token-only and dispatch just the live trajectories."""
        tokens = row["output_ids"]
        if any(t >= len(b.tokenizer) for t in tokens):
            raise ValueError("unknown token")
        if not live:
            self.turns.append(row)
            return
        if self.locked is not None:
            raise ValueError("locked histories cannot be live")
        ended = tokens[-1] in b.common["eos"]
        decoded = b.tokenizer.decode(
            tokens[:-1] if ended else tokens,
            skip_special_tokens=False,
            clean_up_tokenization_spaces=False,
        )
        case = b.past[self.key]["case"]
        thinking = self.condition == "thinking"
        turn = dict(**row, ended=ended, **dispatch(case, decoded, ended, thinking))
        self.turns.append(turn)
        if turn["kind"] == "calls":
            screen.history_step(self.history, turn)
            if thinking:
                self.history[-1 - len(turn["calls"])]["reasoning_content"] = turn["reasoning"]


@dataclass
class Track:
    """One schedule across a group of independent episodes."""

    name: str
    width: int
    episodes: list[Episode]
    delay: int = 0
    live: bool = True

    def groups(self, b: Panel, turn: int) -> list[tuple["Track", list[Episode], dict]]:
        """Chunk only live histories, keeping scheduled identity and arrival order."""
        if turn and not self.live:
            return []
        active = [
            ep
            for ep in self.episodes
            if not turn or (len(ep.turns) == turn and ep.turns[-1]["kind"] == "calls")
        ]
        width = self.width if turn == 0 else min(self.width, b.plan.fixed)
        out = []
        for start in range(0, len(active), width):
            subset = active[start : start + width]
            requests = [
                dict(
                    ids=ep.prompt(b),
                    limit=ep.limit,
                    arrival=self.delay if turn == 0 and i >= len(subset) // 2 else 0,
                )
                for i, ep in enumerate(subset)
            ]
            out.append((self, subset, dict(requests=requests)))
        return out


def tracks(b: Panel) -> dict[str, Track]:
    """Return the exact prospective singleton, fixed, staggered and stress groups."""
    p = b.plan
    keys = [(i, a) for i in b.splits["development"] for a in source.ARMS]
    anchor = [k for k in keys if k[0] in p.anchors]
    routes = {}

    def episodes(cond, ids):
        limit = b.bank.cfg.tokens if cond == "historical" else b.original.thinking_limit
        return [
            Episode(k, cond, source.history(b.bank.role, b.past[k]["case"]), limit) for k in ids
        ]

    def add(name, width, eps, delay=0, live=True):
        routes[name] = Track(name, width, eps, delay, live)

    for cond in CONDITIONS:
        add(cond + "/single", 1, episodes(cond, anchor))
        add(cond + "/fixed", p.fixed, episodes(cond, keys))
        if cond == "historical":
            locked = [
                Episode(k, cond, [], b.bank.cfg.tokens, locked=t["input_ids"])
                for k in keys
                for t in b.past[k]["turns"][1:]
            ]
            add(cond + "/locked", p.fixed, locked, live=False)
            continue
        add(cond + "/repeat", 1, episodes(cond, anchor))
        add(cond + "/replica", p.fixed, episodes(cond, keys))
        add(cond + "/stagger", p.sequence_cap, episodes(cond, reversed(keys)), p.delay)
        for pos, width in enumerate(p.widths):
            # First, interior and last offered positions for the same archived anchor.
            group = episodes(cond, keys[:width])
            group.insert([0, width // 2, width - 1][pos % 3], group.pop(0))
            if width < p.sequence_cap:
                neighbor = next(i for i, ep in enumerate(group) if ep.key != keys[0])
                later = b.past[keys[0][0], "permitted"]["turns"][1]["input_ids"]
                group[neighbor].locked = later
            add(f"{cond}/probe{width}", width, group, live=False)
    return routes


def prepare(b: Panel) -> dict:
    """Return full enrollment, partner and prompt hashes without generation."""
    routes = tracks(b)
    counts = {}
    for name, route in routes.items():
        groups = [g for _, _, g in route.groups(b, 0)]
        widths = [len(req["ids"]) for group in groups for req in group["requests"]]
        counts[name] = dict(
            n=len(widths),
            groups=len(groups),
            width=[min(widths), max(widths)],
            inputs=gpu.digest(gpu.payload(dict(groups=groups))),
            order=_sha([ep.key for ep in route.episodes]),
        )
    return dict(
        version=b.plan.version,
        plan=_sha(asdict(b.plan)),
        split=b.splits,
        groups=counts,
        common=gpu.digest(gpu.payload(b.common)),
        archive=b.original.summary_sha256,
        smoke=b.plan.smoke_summary,
        seed=b.original.seed,
    )
