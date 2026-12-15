"""Reconstruct local wave receipts under docs/methods/qwen-listed-response.md."""

import json
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_folder_episode as pilot
from evalaware.blackbox import qwen_folder_recovery as recovery
from evalaware.blackbox import qwen_folder_run as driver
from evalaware.blackbox import qwen_listed as listed
from evalaware.blackbox import qwen_reference_paired as paired
from evalaware.blackbox import qwen_reference_spark_plan as plan
from evalaware.blackbox import qwen_speed_analysis as audit
from evalaware.blackbox.qwen_run import _file, _git
from evalaware.blackbox.qwen_speed_run import clock
from evalaware.compute import spark_batches
from evalaware.compute import spark_round_admission as admission
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Spec:
    """Authenticated v1 receipts and a distinct continuation namespace."""

    version: str
    local: str
    head: str
    inventory: str
    witness: str
    witness_digest: str
    completed: list[str]
    pending: str


@dataclass(frozen=True)
class Guard(recovery.Continuation):
    """Retain v3 checks and require a second absent marker per qwen-listed-response.md."""

    interrupted: str

    def phased(self, boundary: admission.Boundary) -> admission.ListedBoundary:
        """Return the new boundary preserving both original closed pilot attempts."""
        return admission.ListedBoundary(
            **asdict(super().phased(boundary)), interrupted=self.interrupted
        )


@dataclass
class State:
    """Completed records and the exact unexecuted histories for v2."""

    spec: Spec
    guard: Guard
    receipt: dict
    finished: dict
    pending: list[pilot.Request]


def _check_interruption(
    spec: Spec, root: Path, b: batch.Panel, todo: list, boundary: admission.Unreserved
) -> None:
    """Reproduce the failed intent from its predecessor, schedule and passive witness."""
    directory = root / boundary.name
    if {f.name for f in directory.iterdir()} != {
        "intent.json",
        "admit-intent.json",
        "admit-absence.json",
    }:
        raise ValueError("unexpected stopped evidence")
    _, intent = spark_batches.job_inputs(b, "invariant", todo, spec.head)
    stopped = json.loads((directory / "admit-intent.json").read_text())
    absence = json.loads((directory / "admit-absence.json").read_text())
    witness = Path(spec.witness)
    if witness.is_symlink() or _file(witness) != spec.witness_digest:
        raise ValueError("unverified witness")
    observed = json.loads(witness.read_text())
    lines = observed["response"].splitlines(True)
    admission._parse(lines[:2], b.profile, boundary)
    if (
        intent["data"] != spec.pending
        or json.loads((directory / "intent.json").read_text()) != intent
        or stopped != admission._intent(b.profile, boundary, intent, stopped["initial"])
        or not stopped["flush"]
        or absence
        != dict(boundary=asdict(boundary), response=stopped["initial"] + boundary.absence)
        or observed["inventory"] != spec.inventory
        or observed["boundary"] != asdict(boundary)
        or lines[2:] != ["marker-absent\n"]
    ):
        raise ValueError("unverified pending payload or remote absence")


def restore(path: Path, config: Path, data: listed.Prepared) -> State:
    """Replay only previous local files. Return remaining requests without a launch facility."""
    spec = from_dict(Spec, load_yaml(path), where=str(path))
    cfg = data.cfg
    root = Path(cfg.phase.local)
    phase = cfg.phase
    manifest = Path(phase.root) / "preparation.json"
    _git("merge-base", "--is-ancestor", spec.head, "HEAD")
    for item in (config, manifest):
        paired._unchanged(item, spec.head)
    review = root / "pre-use-review.md"
    new = Path(spec.local)
    if (
        _git("ls-files", "--error-unmatch", "--", str(path)) != str(path)
        or spec.version == cfg.version
        or new.is_symlink()
        or new.resolve() == root.resolve()
        or not spec.completed
        or plan.inventory(root) != spec.inventory
        or not review.read_text().startswith(f"PASS {spec.head}\n")
    ):
        raise ValueError("wrong interrupted run")
    prep = data.manifest
    old_launch = dict(
        version=cfg.version,
        head=spec.head,
        review=_file(review),
        manifest=_file(manifest),
        previous=prep["previous"],
        previous_output=prep["previous_output"],
        source=prep["summary"],
        opening=prep["opening"],
    )
    if (root / "launch.json").read_text() != json.dumps(old_launch, indent=1) + "\n":
        raise ValueError("changed original launch")
    b = data.study.b
    b = replace(b, plan=replace(b.plan, local=phase.local, root=phase.root, version=cfg.version))
    previous = data.receipt["last"]
    last = data.receipt["jobs"][previous]
    finished = {}
    pending = data.histories
    prefix = len(pending[0].turns)
    for turn in range(len(spec.completed) + 1):
        name = f"{cfg.version}-{turn}"
        todo = batch.Track(cfg.version, b.plan.sequence_cap, pending).groups(b, prefix + turn)
        if not todo or [r.key for _, items, _ in todo for r in items] != [r.key for r in pending]:
            raise ValueError("incomplete original wave")
        if turn == 0:
            data.guard.require_opening(b, todo)
        boundary = data.guard.phased(
            admission.Boundary(
                name,
                previous,
                last["receipt"]["output"],
                last["footer"]["reserved"],
                data.study.anon,
            )
        )
        if turn == len(spec.completed):
            _check_interruption(spec, root, b, todo, boundary)
            break
        result = spark_batches.replay(b, "invariant", todo, spec.head, name, boundary)
        audit.audit(root / name, result, turn)
        clock(root / name, result, {cfg.version: 0}, 0, False)
        if result["receipt"]["output"] != spec.completed[turn]:
            raise ValueError("old output drift")
        previous, last = name, result
        pending = driver.advance(pending, b, finished)
    guard = Guard(
        **asdict(replace(data.guard, version=spec.version, local=spec.local, opening=spec.pending)),
        interrupted=name,
    )
    return State(spec, guard, dict(last=previous, jobs={previous: last}), finished, pending)
