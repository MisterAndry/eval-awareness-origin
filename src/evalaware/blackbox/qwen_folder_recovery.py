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


def load(path: Path) -> Recovery:
    """Load only a tracked execution plan under qwen-folder.md."""
    if _git("ls-files", "--error-unmatch", "--", str(path)) != str(path):
        raise ValueError("untracked recovery")
    return from_dict(Recovery, load_yaml(path), where=str(path))
