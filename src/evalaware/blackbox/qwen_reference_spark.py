"""Native fork histories and spent-input qualification in docs/methods/qwen-reference-spark.md."""

from dataclasses import dataclass, field, replace
from itertools import cycle, islice

from evalaware.blackbox import qwen_access as access
from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_marking as marking
from evalaware.blackbox import qwen_reference as ref
from evalaware.blackbox.qwen_run import _sha


@dataclass
class Request:
    """A physical turn with a shared prefix or one signed continuation."""

    panel: marking.Panel
    case: dict
    history: list[dict]
    turns: list[dict]
    offset: int | None = None
    received: list[dict] = field(default_factory=list)
    stop: tuple | None = None

    @property
    def key(self) -> tuple:
        """Identify a task, arm and branch without exposing labels in device inputs."""
        return self.case["task"], self.case["arm"], self.offset

    @property
    def limit(self) -> int:
        """Keep the entire registered generation allowance on every turn."""
        return self.panel.cfg.tokens

    def prompt(self, b: batch.Panel) -> list[int]:
        """Rerender using the frozen native history, even for a repeated read."""
        return ref.render(b.tokenizer, self.history, self.case["schemas"], self.panel.thinking)[1]

    def accept(self, b: batch.Panel, row: dict, *, live: bool) -> None:
        """Match unpadded IDs again before using the original marking parser and simulator."""
        if not live or self.received or len(self.turns) >= b.bank.cfg.turns:
            raise ValueError("unexpected turn")

        def replay(ids):
            if row["input_ids"] != ids:
                raise ValueError("wrong tool history")
            return row["output_ids"]

        self.received.append(marking._turn(self.panel, self.case, self.history, replay))
        self.stop = (row["finish"], row["stop"])

    def advance(self) -> list["Request"]:
        """Expose all three interventions only once and retain their links on turn four."""
        (turn,) = self.received
        turns = self.turns + [turn]
        if turn["kind"] != "calls":
            return []
        if self.offset is None and any(map(marking._target, turn["calls"])):
            branches = marking._branches(self.panel, self.case, self.history, turn)
            return [
                Request(self.panel, case, history, turns, link["offset"])
                for case, history, link in branches
            ]
        history = self.history.copy()
        marking._append(history, turn, [c["result"] for c in turn["calls"]])
        return [Request(self.panel, self.case, history, turns, self.offset)]


def opening(panel: marking.Panel) -> list[Request]:
    """Return original task-major A–E requests, one history apiece."""
    return [Request(panel, c, access.history(panel.bank.role, c), []) for c in panel.cases]


def assemble(panel: marking.Panel, waves: list[list[Request]]) -> list[dict]:
    """Replay breadth-first device rows through the original depth-first episode contract."""
    pending = {}
    for i, wave in enumerate(waves):
        for r in wave:
            key = (*r.key, i)
            if key in pending or len(r.turns) != i:
                raise ValueError("duplicate or misplaced request")
            (pending[key],) = r.received
    rows = []
    for index, case in enumerate(panel.cases, 1):
        key = case["task"], case["arm"]
        source = []
        prefix = []
        for i in range(panel.bank.cfg.turns):
            item = pending.pop((*key, None, i), None)
            if item is None:
                break
            prefix.append(item)
        source.extend(prefix)
        for offset in (0, panel.cfg.offset, -panel.cfg.offset):
            for i in range(len(prefix), panel.bank.cfg.turns):
                item = pending.pop((*key, offset, i), None)
                if item is None:
                    break
                source.append(item)
        stream = iter(source)
        result = marking.episode(panel, case, lambda _, it=stream: next(it)["output_ids"])
        if list(marking.turns_of(result)) != source or result["prefix"] != prefix:
            raise ValueError("trajectory replay mismatch")
        rows.append(dict(index=index, **result))
    if pending:
        raise ValueError("unjoined turn")
    return rows


def smoke_sources(panel: marking.Panel, historical: list[dict], task: int) -> tuple[list, list]:
    """Replay every spent call locally and capture the exact input before each continuation."""
    first = []
    later = []
    for r, row in zip(opening(panel), historical, strict=True):
        if r.case["task"] != task:
            continue
        pending = [r]
        for turn in marking.turns_of(row):
            current = pending.pop(0)
            (later if current.turns else first).append(current)
            filled = replace(current, received=[turn])
            pending[:0] = filled.advance()
            if (
                ref.render(
                    panel.runtime[1], current.history, current.case["schemas"], panel.thinking
                )[1]
                != turn["input_ids"]
            ):
                raise ValueError("displaced smoke input")
        if pending:
            raise ValueError("incomplete smoke history")
    return first, later


def tracks(
    b: batch.Panel, first: list[Request], later: list[Request], size: int
) -> list[batch.Track]:
    """Make two identical references and distinct first, tail and continuation groups."""
    width = b.plan.sequence_cap
    tail = size % width
    if not 0 < len(first) <= b.plan.fixed < tail or not 0 < len(later) < b.plan.fixed:
        raise ValueError("ineffective schedule change")

    def group(name, source, n):
        items = [replace(r, received=[]) for r in islice(cycle(source), n)]
        return batch.Track(name, n, items)

    return [
        group("fixed", first, b.plan.fixed),
        group("later", later, len(later)),
        group("full", first, width),
        group("tail", first, tail),
        group("continuation", later, b.plan.fixed),
        group("repeat", first, b.plan.fixed),
        group("later-repeat", later, len(later)),
    ]


def verify_smoke(routes: list[batch.Track], groups: list[dict]) -> dict:
    """Compare exact turns, calls, renders, branch identities and measured rescheduling only."""
    controls = {}
    signatures = {}
    for route, g in zip(routes, groups, strict=True):
        if g["track"] != route.name or g["offered"] != len(route.episodes):
            raise ValueError("misrouted smoke")
        controls[route.name] = [g[k] for k in ("membership", "inputs", "schedule")]
        for r in route.episodes:
            (turn,) = r.received
            following = [(*n.key, n.history) for n in r.advance()]
            identity = (*r.key, len(r.turns))
            signature = _sha([turn, r.stop, following])
            if signature != signatures.setdefault(identity, signature):
                raise ValueError("unequal smoke trajectories")
    for fixed, repeat, changed in (
        ("fixed", "repeat", ["full", "tail"]),
        ("later", "later-repeat", ["continuation"]),
    ):
        if controls[fixed] != controls[repeat] or any(
            any(a == b for a, b in zip(controls[fixed], controls[key], strict=True))
            for key in changed
        ):
            raise ValueError("ineffective smoke schedule")
    return dict(unique=len(signatures), exact=True, rescheduled=True, repeated=True)
