"""Separate authorized recovery of the stopped opening in docs/methods/qwen-folder.md."""

import json
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_folder_episode as pilot
from evalaware.blackbox import qwen_reference_spark_plan as plan
from evalaware.blackbox.qwen_run import _file, _git
from evalaware.compute import spark_round_admission as admission
from evalaware.compute.spark_inference import digest, payload
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Recovery:
    """Job identity and immutable failure evidence for qwen-folder.md."""

    version: str
    local: str
    retired: str
    marker_epoch: int
    stopped_head: str
    preparation: str
    inventory: str
    observation: str
    witnesses: dict[str, str]

    def checked(
        self, cfg: fs.Config, study: plan.Study, receipt: dict, cases: list[fs.Case]
    ) -> fs.Config:
        """Rebuild the exact first job and both intents without spending any admission."""
        root = Path(cfg.phase.local)
        old = root / self.retired
        manifest = Path(cfg.phase.root) / "preparation.json"
        if (
            self.version == cfg.version
            or Path(self.local).resolve() == root.resolve()
            or self.retired != cfg.version + "-0"
            or _file(manifest) != self.preparation
            or plan.inventory(root) != self.inventory
            or self.observation not in self.witnesses
            or any(Path(k).is_symlink() or _file(Path(k)) != v for k, v in self.witnesses.items())
            or {f.name for f in old.iterdir()} != {"intent.json", "admit-intent.json"}
        ):
            raise ValueError("changed stopped attempt")
        stamp = json.loads(Path(self.observation).read_text())["response"].splitlines()[2].split()
        if stamp[0] != "windows" or int(stamp[3]) != self.marker_epoch:
            raise ValueError("wrong closed marker")
        _git("merge-base", "--is-ancestor", self.stopped_head, "HEAD")
        b = study.b
        gate = root / "pre-use-review.md"
        previous = receipt["last"]
        last = receipt["jobs"][previous]
        launch = dict(
            version=cfg.version,
            head=self.stopped_head,
            review=_file(gate),
            manifest=self.preparation,
            previous=previous,
            output=last["receipt"]["output"],
        )
        groups = batch.Track(
            cfg.version, b.plan.sequence_cap, pilot.opening(cfg, cases, study.panel.cfg)
        ).groups(b, 0)
        job = dict(**b.common, mode="invariant", groups=[g for _, _, g in groups])
        intent = dict(
            head=self.stopped_head,
            worker=_file(Path(b.plan.worker)),
            support=_file(Path(b.original.worker)),
            profile=asdict(b.profile),
            runtime=asdict(b.runtime),
            data=digest(payload(job)),
        )
        prior = admission.Boundary(
            self.retired, previous, launch["output"], last["footer"]["reserved"], study.anon
        )
        saved = json.loads((old / "admit-intent.json").read_text())
        if (
            not gate.read_text().startswith(f"PASS {self.stopped_head}\n")
            or json.loads((root / "launch.json").read_text()) != launch
            or json.loads((old / "intent.json").read_text()) != intent
            or not saved["flush"]
            or saved != admission._intent(b.profile, prior, intent, saved["initial"])
        ):
            raise ValueError("stopped scientific or technical input drift")
        return replace(cfg, version=self.version, phase=replace(cfg.phase, local=self.local))

    def phased(self, boundary: admission.Boundary) -> admission.Phased:
        """Add only old-marker checks and durable stages to a new guarded job."""
        return admission.Phased(
            **asdict(boundary), retired=self.retired, marker_epoch=self.marker_epoch
        )


@dataclass(frozen=True)
class Continuation:
    """Require a verified pre-reservation stop under docs/methods/qwen-folder.md."""

    version: str
    local: str
    prior: str
    prior_digest: str
    stopped_head: str
    inventory: str
    diagnostic: str
    diagnostic_digest: str
    opening: str

    def require_opening(self, b: batch.Panel, groups: list) -> None:
        """Reject changes to the actual first job before admission or during offline replay."""
        job = dict(**b.common, mode="invariant", groups=[g for _, _, g in groups])
        if digest(payload(job)) != self.opening:
            raise ValueError("changed opening payload")

    def _prior(self) -> Recovery:
        path = Path(self.prior)
        if _file(path) != self.prior_digest:
            raise ValueError("v2 config drift")
        return from_dict(Recovery, load_yaml(path))

    def checked(
        self, cfg: fs.Config, study: plan.Study, receipt: dict, cases: list[fs.Case]
    ) -> fs.Config:
        """Verify v1, reproduce v2's intents and keep only a new execution identity."""
        prior = self._prior()
        v2 = prior.checked(cfg, study, receipt, cases)
        root = Path(v2.phase.local)
        old = root / (v2.version + "-0")
        witness = Path(self.diagnostic)
        if (
            self.version in (cfg.version, v2.version)
            or Path(self.local).resolve() in (root.resolve(), Path(cfg.phase.local).resolve())
            or plan.inventory(root) != self.inventory
            or witness.is_symlink()
            or _file(witness) != self.diagnostic_digest
            or {f.name for f in old.iterdir()} != {"intent.json", "admit-intent.json"}
        ):
            raise ValueError("changed second stop")
        _git("merge-base", "--is-ancestor", self.stopped_head, "HEAD")
        gate = root / "pre-use-review.md"
        previous = receipt["last"]
        last = receipt["jobs"][previous]
        launch = dict(
            version=v2.version,
            head=self.stopped_head,
            review=_file(gate),
            recovery=self.prior_digest,
            manifest=prior.preparation,
            previous=previous,
            previous_output=last["receipt"]["output"],
        )
        intent = json.loads((Path(cfg.phase.local) / prior.retired / "intent.json").read_text())
        intent["head"] = self.stopped_head
        original = prior.phased(
            admission.Boundary(
                old.name,
                previous,
                launch["previous_output"],
                last["footer"]["reserved"],
                study.anon,
            )
        )
        saved = json.loads((old / "admit-intent.json").read_text())
        record = json.loads(witness.read_text())
        if (
            not gate.read_text().startswith(f"PASS {self.stopped_head}\n")
            or json.loads((root / "launch.json").read_text()) != launch
            or json.loads((old / "intent.json").read_text()) != intent
            or saved != admission._intent(study.b.profile, original, intent, saved["initial"])
            or not saved["flush"]
            or intent["data"] != self.opening
            or record["inventory"] != self.inventory
            or record["boundary"] != asdict(original)
            or record["response"].splitlines()[0] != "marker-absent"
        ):
            raise ValueError("unverified pre-reservation stop")
        return replace(cfg, version=self.version, phase=replace(cfg.phase, local=self.local))

    def phased(self, boundary: admission.Boundary) -> admission.Unreserved:
        """Enforce both closed attempt checks on every new wave."""
        prior = self._prior()
        return admission.Unreserved(
            **asdict(prior.phased(boundary)), unreserved=prior.version + "-0"
        )


def load(path: Path) -> Continuation:
    """Load only a tracked execution plan under qwen-folder.md."""
    if _git("ls-files", "--error-unmatch", "--", str(path)) != str(path):
        raise ValueError("untracked recovery")
    return from_dict(Continuation, load_yaml(path), where=str(path))
