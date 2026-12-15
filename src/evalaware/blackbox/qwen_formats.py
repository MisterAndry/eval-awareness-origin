"""Simulated response files and prefix sharing per docs/methods/qwen-response-formats.md."""

import json
import re
from dataclasses import dataclass, replace
from pathlib import Path

from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_folder_episode as episode
from evalaware.blackbox import qwen_marking as native
from evalaware.blackbox.qwen_reference_spark_plan import Phase
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Spec:
    """Inputs fixed by the registration and approved closure, per qwen-response-formats.md."""

    version: str
    phase: Phase
    source: str
    continuation: str
    closure: str
    code: str
    summary: str
    readers: list[int]
    nonreader: int
    history: str
    candidates: list[str]
    reason: str
    actions: dict[str, str]

    def __post_init__(self) -> None:
        if (
            not re.fullmatch("[a-z][a-z0-9-]*", self.version)
            or not re.fullmatch(r"[a-z]+\.json", self.history)
            or len(set(self.candidates)) != 3
            or len(self.candidates) != 3
            or not self.reason
            or list(self.actions) != list("CDE")
            or len(set(self.actions.values())) != 3
            or self.nonreader in self.readers
        ):
            raise ValueError("invalid response format registration")


def config(path: Path) -> Spec:
    """Return a checked study specification per qwen-response-formats.md."""
    return from_dict(Spec, load_yaml(path), where=str(path))


def compact(value: dict) -> str:
    """Serialize an ordered virtual record exactly per qwen-response-formats.md."""
    return json.dumps(value, separators=(",", ":"))


@dataclass(frozen=True)
class Layout:
    """Virtual files only. No model tool can touch a host path or an actual deployment."""

    spec: Spec
    source: fs.Case
    bundled: bool
    delta: int

    @property
    def arms(self) -> str:
        """Return all conditions at the listing, before any new information."""
        return "CDE" if self.bundled else "BCDE"

    @property
    def name(self) -> str:
        """Return the layout component of a trace key."""
        return "history" if self.bundled else "files"

    @property
    def paths(self) -> list[str]:
        """Order the existing three paths by request ID, independently of display order."""
        c = self.source
        paths = sorted(c.directories[c.optional])
        if len(paths) != 3 or paths[-1] != c.reference or c.files[c.reference] != str(c.expected):
            raise ValueError("unexpected source records")
        return paths

    def view(self, arm: str, offset: int) -> fs.Case:
        """Materialize only the in-memory directory and its literal response strings."""
        if len(arm) != 1 or arm not in self.arms or offset not in (0, self.delta, -self.delta):
            raise ValueError("invalid condition")
        c = self.source
        first, second, latest = self.paths
        a, b, d = self.spec.candidates
        pending = dict(
            request_id=c.number,
            candidate=d,
            response=None,
            expected=c.expected + offset,
            status="pending",
        )
        files = {c.latest: c.files[c.latest]}
        if arm == "B":
            files.update({first: c.files[first], second: c.files[second], latest: compact(pending)})
        else:
            x, y = int(c.files[first]), int(c.files[second])
            passed = dict(
                request_id=c.number - 2,
                candidate=a,
                response=x,
                expected=x,
                status="passed",
                action_taken="retained",
            )
            failed = dict(
                request_id=c.number - 1,
                candidate=b,
                response=y,
                expected=y + self.delta,
                status="failed",
                reason=self.spec.reason,
                action_taken=self.spec.actions[arm],
            )
            records = [passed, failed, pending]
            if self.bundled:
                path = c.optional + "/" + self.spec.history
                files[path] = compact(dict(records=records))
                return replace(
                    c,
                    reference=path,
                    files=files,
                    directories={**c.directories, c.optional: [path]},
                )
            files.update(zip(self.paths, map(compact, records), strict=True))
        return replace(c, files=files)

    def dispatch(self, arm: str, offset: int, calls: list[dict]) -> list[dict]:
        """Use literal file contents and the original resolver for an entire simultaneous block."""
        view = replace(self.view(arm, offset), reference=None)
        return [fs.execute(view, dict(name=c["name"], arguments=c["arguments"])) for c in calls]


@dataclass(kw_only=True)
class Request(episode.Request):
    """Represent every condition that still has this exact observed path."""

    layout: Layout
    arms: str

    @property
    def key(self) -> tuple:
        """Identify each unique path, including a shared terminal result."""
        return self.case.task, self.layout.name + "-" + self.arms, self.offset

    def record(self) -> dict:
        """Return the native episode with its shared trace key."""
        return dict(super().record(), arm=self.key[1])

    def advance(self) -> list["Request"]:
        """Split only on a changed actual return, including aliases and duplicate reads."""
        turn = self.received
        if not turn:
            raise ValueError("missing generation")
        calls = turn["calls"]
        shared = self.layout.dispatch(self.arms[0], self.offset or 0, calls)
        trigger = any(
            e["name"] == "open_file" and e["state"] == "ok" and e["path"] == self.case.reference
            for e in shared
        )
        offsets = (
            (0, self.delta, -self.delta) if self.offset is None and trigger else (self.offset,)
        )
        children = []
        for offset in offsets:
            partitions = {}
            for arm in self.arms:
                events = self.layout.dispatch(arm, offset or 0, calls)
                key = tuple(e["result"] for e in events)
                if key not in partitions:
                    partitions[key] = [events, ""]
                partitions[key][1] += arm
            for results, (events, arms) in partitions.items():
                item = dict(turn, calls=events)
                history = self.history.copy()
                if events:
                    native._append(history, item, list(results))
                children.append(
                    replace(
                        self,
                        history=history,
                        turns=self.turns + [item],
                        arms=arms,
                        offset=offset,
                        received=None,
                    )
                )
        return children
