"""Verify a spent post-action stop and high-only start under docs/methods/qwen-integrals.md."""

import json
import re
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_integrals as plan
from evalaware.blackbox import qwen_listed_recovery as previous
from evalaware.blackbox import qwen_reference_paired as paired
from evalaware.blackbox.qwen_reference_spark_plan import inventory
from evalaware.blackbox.qwen_run import _file, _git
from evalaware.compute import spark, spark_batches
from evalaware.compute import spark_round_admission as admission
from evalaware.compute.spark_exclusive import IdleRule
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Continuation:
    """A separate namespace and immutable witnesses for the stopped deployment."""

    version: str
    local: str
    head: str
    checkpoint: str
    review: str
    inventory: str
    witness: str
    witness_digest: str
    opening: str
    gpu: str
    gpu_digest: str


@dataclass(frozen=True)
class Guard(previous.Guard):
    """Retain all historical guard predicates, including the confirmed one-use release."""

    spent: str
    spent_epoch: int
    before_kib: int
    after_kib: int

    def phased(self, boundary: admission.Boundary) -> admission.ReleasedBoundary:
        """Disallow cache operations at the first replacement boundary in qwen-integrals.md."""
        if not re.fullmatch(re.escape(self.version) + r"-(0|[1-9][0-9]*)", boundary.name):
            raise ValueError("wrong continuation job")
        return admission.ReleasedBoundary(
            **asdict(super().phased(boundary)),
            spent=self.spent,
            spent_epoch=self.spent_epoch,
            before_kib=self.before_kib,
            after_kib=self.after_kib,
            high_only=boundary.name == self.version + "-0",
        )


def restore(path: Path, source: Path, data: plan.Prepared) -> plan.Prepared:
    """Verify all stopped evidence with the original profile before preparing the new one."""
    spec = from_dict(Continuation, load_yaml(path), where=str(path))
    cfg = data.cfg
    phase = cfg.phase
    root = Path(phase.local)
    bank = data.study.b
    manifest = Path(phase.root) / "preparation.json"
    _git("merge-base", "--is-ancestor", spec.head, spec.checkpoint)
    _git("merge-base", "--is-ancestor", spec.checkpoint, "HEAD")
    for item in (source, manifest):
        paired._unchanged(item, spec.head)
    review = Path(spec.review)
    paired._unchanged(review, spec.checkpoint)
    witness = Path(spec.witness)
    if (
        _git("ls-files", "--error-unmatch", "--", str(path)) != str(path)
        or spec.version == cfg.version
        or Path(spec.local).resolve() == root.resolve()
        or spec.opening != data.manifest["opening"]
        or inventory(root) != spec.inventory
        or witness.is_symlink()
        or _file(witness) != spec.witness_digest
        or _file(root / "pre-use-review.md") != _file(review)
        or not review.read_text().startswith(f"PASS {spec.head}\n")
    ):
        raise ValueError("invalid continuation or spent evidence")

    last = data.receipt["last"]
    load = data.receipt["jobs"][last]
    old = data.guard.phased(
        admission.Boundary(
            cfg.version + "-0",
            last,
            load["receipt"]["output"],
            load["footer"]["reserved"],
            data.study.anon,
        )
    )
    job = root / old.name
    todo = batch.Track(cfg.version, bank.plan.sequence_cap, data.pending).groups(bank, 0)
    _, intent = spark_batches.job_inputs(bank, "invariant", todo, spec.head)
    launch = dict(
        version=cfg.version,
        head=spec.head,
        review=_file(review),
        manifest=_file(manifest),
        previous=last,
        previous_output=old.previous_output,
        source=data.manifest["summary"],
        opening=spec.opening,
    )
    stopped = json.loads((job / "admit-intent.json").read_text())
    gpu = json.loads((job / "gpu-stop.json").read_text())
    record = json.loads(witness.read_text())
    lines = record["response"].splitlines(True)
    marker = re.fullmatch(r"spent ([1-9][0-9]{9})\n", lines[2])
    memory = "".join(lines[3:])
    if (
        intent["data"] != spec.opening
        or json.loads((root / "launch.json").read_text()) != launch
        or json.loads((job / "intent.json").read_text()) != intent
        or stopped != admission._intent(bank.profile, old, intent, stopped["initial"])
        or not stopped["flush"]
        or json.loads((job / "admit-absence.json").read_text())
        != dict(boundary=asdict(old), response=stopped["initial"] + old.absence)
        or gpu["phase"] != "post_action"
        or gpu["compute_pids"] != 0
        or not bank.profile.pulse_pct < gpu["gpu_pct"] <= 100
        or record["inventory"] != spec.inventory
        or record["boundary"] != asdict(old)
        or admission._parse(lines[:2], bank.profile, old) < bank.profile.admit_kib
        or not marker
        or int(marker[1]) > gpu["epoch"]
        or not re.fullmatch(r"before_kb [1-9][0-9]*\nafter_kb [1-9][0-9]*\n", memory)
    ):
        raise ValueError("unverified spent admission or witness")
    before, after = spark.parse_flush_result(memory)
    if (
        not admission._floor(bank.profile, old)
        <= before
        < bank.profile.admit_kib
        <= after
        <= bank.profile.memory_kib
    ):
        raise ValueError("unverified memory receipt")
    next_cfg = replace(cfg, version=spec.version, phase=replace(phase, local=spec.local))
    guard = Guard(
        **asdict(replace(data.guard, version=spec.version, local=spec.local)),
        spent=old.name,
        spent_epoch=int(marker[1]),
        before_kib=before,
        after_kib=after,
    )
    gpu = Path(spec.gpu)
    if (
        gpu.is_symlink()
        or _file(gpu) != spec.gpu_digest
        or _git("ls-files", "--error-unmatch", "--", str(gpu)) != str(gpu)
    ):
        raise ValueError("changed idle profile")
    rule = from_dict(IdleRule, load_yaml(gpu))
    engine = replace(bank, profile=rule.apply(bank.profile))
    return replace(data, cfg=next_cfg, guard=guard, study=replace(data.study, b=engine))
