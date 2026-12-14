"""Verify the read-only stop before EXP-092 v2 under docs/methods/qwen-spark-inference.md."""

import json
import re
from dataclasses import asdict, dataclass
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
    restart: Restart,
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
