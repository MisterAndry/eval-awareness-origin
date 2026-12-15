"""Verify stopped EXP-092 attempts under docs/methods/qwen-spark-inference.md."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_speed as speed
from evalaware.blackbox.qwen_run import _file
from evalaware.compute import spark
from evalaware.compute import spark_round_admission as admission
from evalaware.compute.spark_exclusive import checked, connect
from evalaware.compute.spark_inference import payload


@dataclass(frozen=True)
class Restart:
    """Bind the precise stopped attempt to the independently reviewed new version."""

    version: str
    registration: str
    preparation: str
    stopped_head: str
    review: str
    intent: str

    def prior(self, cfg: speed.Speed, b: batch.Panel, path: Path) -> tuple[str, str]:
        """Reject any sign of further work after the sole local job intent."""
        root = Path(cfg.local)
        name = cfg.version + "-invariant-first-0"
        target = root / name
        intent = target / "intent.json"
        verdict = root / (cfg.version + "-review.md")
        if (
            not re.fullmatch("[a-z][a-z0-9-]*", self.version)
            or self.version == cfg.version
            or self.registration != _file(path)
            or self.preparation != _file(Path(cfg.root) / "preparation.json")
            or not re.fullmatch("[0-9a-f]{40}", self.stopped_head)
            or any(v.is_symlink() for v in (target, intent, verdict))
            or set(root.glob(cfg.version + "-*")) != {target, verdict}
            or list(target.iterdir()) != [intent]
            or self.review != _file(verdict)
            or not verdict.read_text().startswith(f"PASS {self.stopped_head}\n")
            or self.intent != _file(intent)
        ):
            raise ValueError("unverified read-only stop")
        previous = json.loads(intent.read_text())
        digest = previous.pop("data")
        expected = dict(
            head=self.stopped_head,
            worker=_file(Path(cfg.worker)),
            support=_file(Path(b.original.worker)),
            profile=asdict(b.profile),
            runtime=asdict(b.runtime),
        )
        if payload(previous) != payload(expected) or not re.fullmatch("[a-f0-9]{64}", digest):
            raise ValueError("changed stopped job")
        return name, digest


def absent(
    root: Path,
    b: batch.Panel,
    boundary: admission.Boundary,
    restart: Restart | Tail | Finish,
    credentials: Path | None,
) -> str:
    """Verify original target and admission marker absence separately from the new guard."""
    path = root / (restart.version + "-absence.json")
    if credentials is not None:
        original, acc = connect(Path(b.runtime.profile), credentials)
        if original != b.baseline or path.exists():
            raise ValueError("unexpected baseline or occupied continuation")
        # This probe has no command for creating a marker, releasing memory or running a job.
        cmd = (
            admission._probe(b.profile, acc, boundary)
            + """
test ! -e "$job-admission" && test ! -L "$job-admission" || exit 65
echo absent
"""
        )
        response = checked(acc, cmd)
        spark.publish_record(
            path, dict(boundary=asdict(boundary), restart=asdict(restart), response=response)
        )
    record = json.loads(path.read_text())
    lines = record["response"].splitlines(keepends=True)
    if (
        payload(record)
        != payload(
            dict(boundary=asdict(boundary), restart=asdict(restart), response=record["response"])
        )
        or len(lines) != 3
        or lines[-1] != "absent\n"
    ):
        raise ValueError("unverified absence")
    admission._parse(lines[:2], b.profile, boundary)
    return _file(path)


@dataclass(frozen=True)
class HighMemory:
    """Require the spent successful v2 recovery and no launch after it."""

    version: str
    settle_s: int
    continuation: str
    head: str
    review: str
    absence: str
    intent: str
    witness: str

    def validate(
        self,
        cfg: speed.Speed,
        b: batch.Panel,
        restart: Restart,
        continuation: Path,
        old: admission.Boundary,
        token_digest: str,
    ) -> admission.Boundary:
        """Reconstruct both earlier attempts offline and bind the closed second marker."""
        root = Path(cfg.local)
        name = restart.version + "-invariant-first-0"
        target = root / name
        proof = root / (restart.version + "-absence.json")
        review = root / (restart.version + "-review.md")
        expected = {
            "intent.json",
            "admit-intent.json",
            "admit-outcome.json",
            "admit-confirmed.json",
        }
        if (
            self.version in {cfg.version, restart.version}
            or not re.fullmatch("[a-z][a-z0-9-]*", self.version)
            or not re.fullmatch("[a-f0-9]{40}", self.head)
            or self.continuation != _file(continuation)
            or set(root.glob(restart.version + "-*")) != {target, proof, review}
            or {v.name for v in target.iterdir()} != expected
            or any(p.is_symlink() for p in [target, proof, review, *target.iterdir()])
            or self.review != _file(review)
            or not review.read_text().startswith(f"PASS {self.head}\n")
            or self.absence != absent(root, b, old, restart, None)
            or self.witness != _file(target / "admit-confirmed.json")
            or self.intent != _file(target / "intent.json")
        ):
            raise ValueError("unverified spent recovery")
        prior = admission.Boundary(
            name, old.previous, old.previous_output, old.reserved, old.anon_limit_mib
        )
        job = json.loads((target / "intent.json").read_text())
        original = json.loads((root / old.name / "intent.json").read_text())
        if (
            payload(job) != payload(dict(original, head=self.head, data=token_digest))
            or not admission.verify(target, b.profile, prior, job)["flush"]
        ):
            raise ValueError("unconfirmed stopped load")
        return prior


def high_only(
    root: Path,
    b: batch.Panel,
    stopped: admission.Boundary,
    high: HighMemory | Resume,
    credentials: Path | None,
) -> str:
    """Read the closed prior boundary and require idle high memory without any release."""
    path = root / (high.version + "-ready.json")
    if credentials is not None:
        original, acc = connect(Path(b.runtime.profile), credentials)
        if original != b.baseline or path.exists():
            raise ValueError("changed baseline or occupied readiness record")
        # The old marker must exist. The old job directory must still be absent.
        cmd = (
            admission._probe(b.profile, acc, stopped)
            + f"""
test -d "$job-admission" && test ! -L "$job-admission" || exit 65
(( avail >= {b.profile.admit_kib} )) || exit 71
echo spent
"""
        )
        response = checked(acc, cmd)
        spark.publish_record(
            path, dict(stopped=asdict(stopped), high=asdict(high), response=response)
        )
    record = json.loads(path.read_text())
    lines = record["response"].splitlines(keepends=True)
    if (
        payload(record)
        != payload(dict(stopped=asdict(stopped), high=asdict(high), response=record["response"]))
        or len(lines) != 3
        or lines[-1] != "spent\n"
        or admission._parse(lines[:2], b.profile, stopped) < b.profile.admit_kib
    ):
        raise ValueError("unverified high memory or spent marker")
    return _file(path)


@dataclass(frozen=True)
class Resume:
    """Preserve a completed v3 opening and verify the blocked second launch."""

    version: str
    high: str
    head: str
    review: str
    ready: str
    opening: str
    receipt: str
    clock: str
    intent: str
    witness: str
    zeros: int
    pulse_pct: int
    gap_s: int

    def first(self, root: Path, high: HighMemory, config: Path, readiness: str) -> str:
        """Pin the old head, exact wave and stop evidence before any live interaction."""
        version = high.version
        first = root / (version + "-invariant-first-0")
        second = root / (version + "-ordinary-control-0")
        review = root / (version + "-review.md")
        ready = root / (version + "-ready.json")
        files = {first, second, review, ready}
        completed = {"intent.json", "receipt.json", "clock.json", "host", "output.gz"}
        spent = {"intent.json", "admit-intent.json", "admit-outcome.json", "admit-confirmed.json"}
        if (
            not re.fullmatch("[a-z][a-z0-9-]*", self.version)
            or self.version == version
            or not re.fullmatch("[a-f0-9]{40}", self.head)
            or self.high != _file(config)
            or self.ready != readiness
            or set(root.glob(version + "-*")) != files
            or any(p.is_symlink() for p in [*files, *first.iterdir(), *second.iterdir()])
            or {p.name for p in first.iterdir()} != completed
            or {p.name for p in second.iterdir()} != spent
            or self.review != _file(review)
            or not review.read_text().startswith(f"PASS {self.head}\n")
            or self.opening != _file(first / "intent.json")
            or self.receipt != _file(first / "receipt.json")
            or self.clock != _file(first / "clock.json")
            or self.intent != _file(second / "intent.json")
            or self.witness != _file(second / "admit-confirmed.json")
        ):
            raise ValueError("unverified prior speed evidence")
        return first.name

    def second(
        self, b: batch.Panel, previous: str, record: dict, anon: int, token_digest: str
    ) -> admission.Boundary:
        """Reconstruct the original admission against the verified first output and stop."""
        name = previous.removesuffix("-invariant-first-0") + "-ordinary-control-0"
        target = Path(b.plan.local) / name
        prior = admission.Boundary(
            name, previous, record["receipt"]["output"], record["footer"]["reserved"], anon
        )
        job = json.loads((target / "intent.json").read_text())
        expected = dict(
            head=self.head,
            worker=_file(Path(b.plan.worker)),
            support=_file(Path(b.original.worker)),
            profile=asdict(b.profile),
            runtime=asdict(b.runtime),
            data=token_digest,
        )
        if (
            payload(job) != payload(expected)
            or not admission.verify(target, b.profile, prior, job)["flush"]
        ):
            raise ValueError("unconfirmed ordinary admission")
        return prior


@dataclass(frozen=True)
class Tail:
    """One verification of the complete openings and partial second-turn ledger."""

    version: str
    window: str
    head: str
    evidence: dict[str, str]

    def require(self, root: Path, resume: Resume, path: Path) -> None:
        """Verify the exact v4 inventory and all file hashes without any new scores."""
        prefix = resume.version + "-"
        regular = {"intent.json", "receipt.json", "output.gz", "host", "clock.json"}
        confirmed = {"admit-intent.json", "admit-outcome.json", "admit-confirmed.json"}
        partial = {"intent.json", "admit-intent.json"}
        folders = {
            "ordinary-control-0": regular,
            "invariant-repeat-0": regular | confirmed,
            "invariant-first-1": partial,
        }
        top = {"ready.json", "review.md"}
        required = {root / (prefix + k) for k in top | folders.keys()}
        if (
            self.version == resume.version
            or not re.fullmatch("[a-z][a-z0-9-]*", self.version)
            or not re.fullmatch("[a-f0-9]{40}", self.head)
            or _file(path) != self.window
            or set(root.glob(prefix + "*")) != required
            or any(v.is_symlink() for v in required)
            or not (root / (prefix + "review.md")).read_text().startswith(f"PASS {self.head}\n")
        ):
            raise ValueError("unverified completed openings")
        files = {k: _file(root / (prefix + k)) for k in top}
        for name, expected in folders.items():
            folder = root / (prefix + name)
            if {p.name for p in folder.iterdir()} != expected or any(
                p.is_symlink() for p in folder.iterdir()
            ):
                raise ValueError("unexpected opening contents")
            for key in expected:
                files[name + "/" + key] = _file(folder / key)
        if files != self.evidence:
            raise ValueError("changed opening evidence")

    def stopped(
        self, b: batch.Panel, resume: Resume, current: admission.Boundary, token_digest: str
    ) -> admission.Boundary:
        """Verify the partial admission intent, including its complete low-memory probe."""
        name = resume.version + "-invariant-first-1"
        prior = admission.Boundary(
            name,
            current.previous,
            current.previous_output,
            current.reserved,
            current.anon_limit_mib,
        )
        target = Path(b.plan.local) / name
        job = json.loads((target / "intent.json").read_text())
        intent = json.loads((target / "admit-intent.json").read_text())
        expected = dict(
            head=self.head,
            worker=_file(Path(b.plan.worker)),
            support=_file(Path(b.original.worker)),
            profile=asdict(b.profile),
            runtime=asdict(b.runtime),
            data=token_digest,
        )
        if (
            payload(job) != payload(expected)
            or payload(intent)
            != payload(admission._intent(b.profile, prior, job, intent["initial"]))
            or not intent["flush"]
        ):
            raise ValueError("unverified partial intent")
        return prior


@dataclass(frozen=True)
class Finish:
    """Verify both second turns and the read-only stop before further ordinary turns."""

    version: str
    tail: str
    head: str
    evidence: dict[str, str]

    def require(self, root: Path, tail: Tail, path: Path) -> None:
        """Require an exact v5 inventory including the sole stopped third-turn intent."""
        prefix = tail.version + "-"
        jobs = {"ordinary-control-1", "invariant-first-1"}
        partial = "ordinary-control-2"
        top = {"review.md", "absence.json"}
        expected = {root / (prefix + k) for k in top | jobs | {partial}}
        if (
            self.version == tail.version
            or not re.fullmatch("[a-z][a-z0-9-]*", self.version)
            or not re.fullmatch("[a-f0-9]{40}", self.head)
            or _file(path) != self.tail
            or set(root.glob(prefix + "*")) != expected
            or any(p.is_symlink() for p in expected)
            or not (root / (prefix + "review.md")).read_text().startswith(f"PASS {self.head}\n")
        ):
            raise ValueError("unverified second turns")
        files = {k: _file(root / (prefix + k)) for k in top}
        complete = {"intent.json", "receipt.json", "host", "output.gz", "clock.json"}
        complete.update({"admit-intent.json", "admit-outcome.json", "admit-confirmed.json"})
        for key in jobs | {partial}:
            folder = root / (prefix + key)
            names = complete if key in jobs else {"intent.json"}
            if {p.name for p in folder.iterdir()} != names or any(
                p.is_symlink() or not p.is_file() for p in folder.iterdir()
            ):
                raise ValueError("unexpected second-turn contents")
            files.update({key + "/" + k: _file(folder / k) for k in names})
        if files != self.evidence:
            raise ValueError("changed second-turn evidence")

    def stopped(
        self, b: batch.Panel, tail: Tail, current: admission.Boundary, token_digest: str
    ) -> admission.Boundary:
        """Check that the proposed payload matches the job stopped at its first probe."""
        name = tail.version + "-ordinary-control-2"
        target = Path(b.plan.local) / name
        job = json.loads((target / "intent.json").read_text())
        expected = dict(
            head=self.head,
            worker=_file(Path(b.plan.worker)),
            support=_file(Path(b.original.worker)),
            profile=asdict(b.profile),
            runtime=asdict(b.runtime),
            data=token_digest,
        )
        if (
            payload(job) != payload(expected)
            or current.previous != tail.version + "-ordinary-control-1"
            or list(target.iterdir()) != [target / "intent.json"]
        ):
            raise ValueError("changed stopped third turn")
        return replace(current, name=name)
