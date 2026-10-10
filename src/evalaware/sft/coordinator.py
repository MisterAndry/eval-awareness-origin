"""Admission and sequential coordination of EXP-019's Spark runs (task-4 review R1–R3, 2026-10-10).

Contract: EXP-019's pre-registration ("How to run", "Cost estimate") and the ADR-0021 addendum of
2026-10-10 (S3, S5, the 60 h ceiling and the stops). Pure functions; `scripts/coordinate_exp019.py`
runs them against the second Spark and keeps a local ledger.

1. `admit_training_run`: a fetched training run is measured only if its exit code is 0, its
   manifest and `run.json` name the expected run, arm, seed, derived config, input digest,
   declared training commit and pinned trainer image, it trained its full accounted budget
   (`optimizer_steps_run` equals the plan and the local accounting; no `stop_after`; packed rows
   equal the local accounting's digest; `steps.jsonl` complete and finite) and the fetched
   adapter's SHA-256 equals the one the trainer recorded.
2. `admit_nll_run`: a fetched held-out NLL run is used only if its exit code is 0 and its manifest
   names the expected run, image, declared commit, pinned held-out file and exactly the admitted
   adapter's digest, and `nll.json` holds one finite sum and one positive count per pinned item,
   in order, with the pinned counts (`evals.capability.check_items`).
3. `next_action`: the coordinator's decision from the ledger: wait for a running job; otherwise
   relaunch a failed job once (`-retry1`), stop after a second failure of one job, stop if the
   used Spark time plus the next job's estimate would exceed the ceiling, else launch the next
   job of the fixed order. `used_hours` sums the environment build and every attempt's wall time.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

TRAIN_ORDER = (
    ("wild_free", 0),
    ("wild_stem", 0),
    ("wild_free", 1),
    ("wild_stem", 1),
    ("wild_free", 2),
    ("wild_stem", 2),
)


def _sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def _exit_ok(run_dir: Path) -> bool:
    path = run_dir / "exit_code"
    return path.exists() and path.read_text().strip() == "0"


def admit_training_run(
    run_dir: Path,
    *,
    run: str,
    arm: str,
    seed: int,
    config_id: str,
    conversations_sha256: str,
    accounting: Mapping[str, Any],
    image_id: str,
    commit: str,
) -> dict[str, Any]:
    """Item 1 of the module docstring. `accounting` is the local per-seed accounting summary
    (`prepare_sft_arms.py`: optimizer_steps, packed_sha256). Returns the admitted identity;
    raises ValueError listing every failed condition."""
    problems: list[str] = []
    if not _exit_ok(run_dir):
        problems.append("exit code is not 0")
    try:
        man = json.loads((run_dir / "manifest.json").read_text())
        rec = json.loads((run_dir / "result" / "run.json").read_text())
    except (OSError, ValueError) as exc:
        raise ValueError(f"{run}: run records missing or unreadable ({exc})") from exc
    inputs = man.get("inputs", {})
    prov = rec.get("provenance", {})
    meas = rec.get("measurements", {})
    choices = rec.get("choices", {})
    checks = {
        "manifest run": (man.get("run"), run),
        "manifest image": (man.get("image_id"), image_id),
        "manifest commit": (man.get("git_commit"), commit),
        "manifest code archive": (inputs.get("code_archive"), commit),
        "manifest conversations": (inputs.get("conversations_sha256"), conversations_sha256),
        "run seed": (rec.get("seed"), seed),
        "run arm": (prov.get("arm"), arm),
        "run config": (prov.get("config"), config_id),
        "run conversations": (prov.get("conversations_sha256"), conversations_sha256),
        "run commit": (prov.get("git_commit"), commit),
        "stop_after": (choices.get("stop_after"), None),
        "planned steps": (choices.get("optimizer_steps"), int(accounting["optimizer_steps"])),
        "steps run": (meas.get("optimizer_steps_run"), int(accounting["optimizer_steps"])),
        "packed rows": (rec.get("packed_sha256"), accounting["packed_sha256"]),
    }
    problems += [f"{k}: {got!r} != {want!r}" for k, (got, want) in checks.items() if got != want]
    weights = run_dir / "result" / "adapter" / "adapter_model.safetensors"
    digest = _sha256(weights) if weights.exists() else None
    if digest is None or digest != meas.get("adapter_sha256"):
        problems.append("fetched adapter differs from the trained one")
    steps_file = run_dir / "result" / "steps.jsonl"
    try:
        rows = [json.loads(x) for x in steps_file.read_text().splitlines() if x.strip()]
        if [r["step"] for r in rows] != list(range(1, int(accounting["optimizer_steps"]) + 1)):
            problems.append("steps.jsonl is not the complete run")
        if not all(np.isfinite(r["loss"]) and np.isfinite(r["grad_norm"]) for r in rows):
            problems.append("a non-finite step loss or gradient norm")
    except (OSError, ValueError, KeyError):
        problems.append("steps.jsonl missing or malformed")
    if problems:
        raise ValueError(f"{run}: training run not admitted: " + "; ".join(problems))
    return {
        "run": run,
        "arm": arm,
        "seed": seed,
        "adapter_sha256": digest,
        "optimizer_steps": int(meas["optimizer_steps_run"]),
        "packed_sha256": rec["packed_sha256"],
        "train_seconds": float(meas.get("train_seconds", float("nan"))),
    }


def admit_nll_run(
    cap_dir: Path,
    *,
    run: str,
    adapter_sha256: str,
    image_id: str,
    commit: str,
    heldout_sha256: str,
    expected_ids: Sequence[str],
    expected_tokens: np.ndarray,
) -> float:
    """Item 2 of the module docstring; returns the token-weighted held-out NLL."""
    from evalaware.evals.capability import check_items

    problems: list[str] = []
    if not _exit_ok(cap_dir):
        problems.append("exit code is not 0")
    man = json.loads((cap_dir / "manifest.json").read_text())
    inputs = man.get("inputs", {})
    checks = {
        "run": (man.get("run"), run),
        "image": (man.get("image_id"), image_id),
        "commit": (man.get("git_commit"), commit),
        "held-out file": (inputs.get("heldout_nll_sha256"), heldout_sha256),
        "adapter": (inputs.get("adapter_sha256"), adapter_sha256),
    }
    problems += [f"{k}: {got!r} != {want!r}" for k, (got, want) in checks.items() if got != want]
    d = json.loads((cap_dir / "result" / "nll.json").read_text())
    s = np.asarray(d.get("sum", []), dtype=np.float64)
    t = np.asarray(d.get("tokens", []), dtype=np.float64)
    try:
        check_items(s, t)
    except ValueError as exc:
        problems.append(str(exc))
    if d.get("items") != list(expected_ids):
        problems.append("rows are not the pinned items in order")
    if t.shape != np.asarray(expected_tokens).shape or not np.array_equal(t, expected_tokens):
        problems.append("token counts differ from the pinned items'")
    if s.shape != t.shape or len(s) != len(expected_ids):
        problems.append("one summed NLL per pinned item is required")
    if problems:
        raise ValueError(f"{run}: NLL run not admitted: " + "; ".join(problems))
    return float(s.sum() / t.sum())


EXP019_CONFIG = "arms-wildchat-stem"
EXP019_SPARK = "dgx-spark-b"


def exp019_dir(kind: str, run: str) -> Path:
    """Local directory of one fetched EXP-019 attempt (never shared between attempts)."""
    from evalaware.utils.paths import ARTIFACTS_DIR

    return ARTIFACTS_DIR / "EXP-019" / ("runs" if kind == "train" else "capability") / run


def admit_exp019(
    kind: str, arm: str, seed: int, run: str, train_run: str | None, commit: str
) -> Any:
    """Admit one fetched EXP-019 attempt with its registered expectations: the derived config's
    input digest and local accounting, the second Spark's pinned trainer image, the declared
    training commit; an NLL attempt against its admitted training run's adapter and the pinned
    held-out items. Returns the training identity or the NLL value; raises ValueError."""
    from evalaware.evals import capability as cap
    from evalaware.sft import arms as sa
    from evalaware.utils.config import (
        load_capability_config,
        load_spark_config,
        load_trainable_arms_config,
    )
    from evalaware.utils.paths import DATA_DIR

    conf = load_trainable_arms_config(EXP019_CONFIG)
    image = load_spark_config(EXP019_SPARK).images["trainer"]["image_id"]
    if kind == "train":
        manifest = json.loads((sa.arms_dir(conf) / "manifest.json").read_text())
        acc = json.loads((sa.arms_dir(conf) / "accounting" / f"{arm}-seed{seed}.json").read_text())
        return admit_training_run(
            exp019_dir("train", run), run=run, arm=arm, seed=seed, config_id=conf.id,
            conversations_sha256=manifest["arms"][arm]["sha256"], accounting=acc,
            image_id=image, commit=commit,
        )  # fmt: skip
    if train_run is None:
        raise ValueError("an NLL attempt needs its admitted training run")
    trained = admit_exp019("train", arm, seed, train_run, None, commit)
    cconf = load_capability_config()
    m = json.loads((DATA_DIR / "processed" / "capability" / cconf.id / "manifest.json").read_text())
    tokens, ids = cap.heldout_expectations(cconf)
    return admit_nll_run(
        exp019_dir("nll", run), run=run, adapter_sha256=trained["adapter_sha256"], image_id=image,
        commit=commit, heldout_sha256=m["sha256"], expected_ids=ids, expected_tokens=tokens,
    )  # fmt: skip


# ------------------------------------------------------------------------------ coordination


@dataclass
class Attempt:
    run: str
    launched: str
    ended: str | None = None
    exit_code: int | None = None
    admitted: bool | None = None
    note: str = ""


@dataclass
class Job:
    key: str  # train:<arm>:<seed> or nll:<arm>:<seed>
    kind: str
    arm: str
    seed: int
    attempts: list[Attempt] = field(default_factory=list)

    @property
    def done(self) -> bool:
        return bool(self.attempts) and self.attempts[-1].admitted is True

    @property
    def failures(self) -> int:
        return sum(1 for a in self.attempts if a.ended is not None and a.admitted is not True)


@dataclass
class Ledger:
    env_hours: float
    jobs: list[Job]
    s3_wait_since: str | None = None
    stopped: str | None = None

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=1) + "\n"

    @classmethod
    def from_json(cls, text: str) -> Ledger:
        raw = json.loads(text)
        jobs = [
            Job(**{**j, "attempts": [Attempt(**a) for a in j["attempts"]]}) for j in raw["jobs"]
        ]
        return cls(raw["env_hours"], jobs, raw.get("s3_wait_since"), raw.get("stopped"))


def new_ledger(env_hours: float) -> Ledger:
    """The fixed job order: the six trainings, then the six NLL runs in the same order."""
    jobs = [Job(f"train:{a}:{s}", "train", a, s) for a, s in TRAIN_ORDER]
    jobs += [Job(f"nll:{a}:{s}", "nll", a, s) for a, s in TRAIN_ORDER]
    return Ledger(env_hours, jobs)


def _t(iso: str) -> dt.datetime:
    return dt.datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.UTC)


def used_hours(ledger: Ledger, now: str) -> float:
    """Environment-build hours plus every attempt's wall time (a running one up to `now`)."""
    total = ledger.env_hours
    for job in ledger.jobs:
        for a in job.attempts:
            total += ((_t(a.ended or now) - _t(a.launched)).total_seconds()) / 3600
    return total


def estimate_hours(ledger: Ledger, kind: str, defaults: Mapping[str, float]) -> float:
    """The next job's estimate: the longest completed attempt of that kind, else the default."""
    done = [
        (_t(a.ended) - _t(a.launched)).total_seconds() / 3600
        for j in ledger.jobs
        if j.kind == kind
        for a in j.attempts
        if a.ended is not None
    ]
    return max(done) if done else float(defaults[kind])


def run_name_for(job: Job, train_run: str | None = None) -> str:
    """Run name of a job's next attempt. Training: `<arm>-seed<k>`, `-retry<N>` after a failure.
    NLL: `cap-nll-<admitted training run>-exp019`, `-r<N>` after a failure (the capability
    command's tag); `train_run` is the admitted training attempt's run name."""
    from evalaware.sft.spark_run import capability_run_name, run_name

    n = len(job.attempts)
    if job.kind == "train":
        return run_name(job.arm, job.seed, f"retry{n}" if n else "")
    if train_run is None:
        raise ValueError("an NLL job needs its admitted training run")
    return capability_run_name("nll", train_run, "exp019" + (f"-r{n}" if n else ""))


def nll_tag(job: Job) -> str:
    """The capability command's `--tag` for a job's next NLL attempt."""
    return "exp019" + (f"-r{len(job.attempts)}" if job.attempts else "")


def admitted_run(ledger: Ledger, kind: str, arm: str, seed: int) -> str | None:
    """Run name of the admitted attempt of a job, or None."""
    for job in ledger.jobs:
        if (job.kind, job.arm, job.seed) == (kind, arm, seed) and job.done:
            return job.attempts[-1].run
    return None


def next_action(
    ledger: Ledger,
    now: str,
    *,
    ceiling_hours: float,
    defaults: Mapping[str, float],
    max_failures: int = 2,
) -> tuple[str, Any]:
    """("stopped", reason) | ("poll", (job, attempt)) | ("launch", (job, run name)) |
    ("done", None) (module docstring, item 3). An NLL job needs its training job admitted."""
    if ledger.stopped:
        return "stopped", ledger.stopped
    for job in ledger.jobs:
        if job.attempts and job.attempts[-1].ended is None:
            return "poll", (job, job.attempts[-1])
    trained = {(j.arm, j.seed) for j in ledger.jobs if j.kind == "train" and j.done}
    for job in ledger.jobs:
        if job.done:
            continue
        if job.failures >= max_failures:
            return "stopped", f"{job.key} failed {job.failures} times"
        if job.kind == "nll" and (job.arm, job.seed) not in trained:
            return "stopped", f"{job.key} has no admitted training run"
        need = used_hours(ledger, now) + estimate_hours(ledger, job.kind, defaults)
        if need > ceiling_hours:
            return "stopped", f"Spark time: {need:.1f} h would exceed {ceiling_hours} h"
        train_run = admitted_run(ledger, "train", job.arm, job.seed) if job.kind == "nll" else None
        return "launch", (job, run_name_for(job, train_run))
    return "done", None


def s3_wait(ledger: Ledger, passed: bool, now: str, *, limit_hours: float = 24.0) -> str | None:
    """Update the S3 wait clock; returns a stop reason after `limit_hours` of failing checks."""
    if passed:
        ledger.s3_wait_since = None
        return None
    if ledger.s3_wait_since is None:
        ledger.s3_wait_since = now
    if (_t(now) - _t(ledger.s3_wait_since)).total_seconds() / 3600 > limit_hours:
        return f"S3 failing for more than {limit_hours:g} h"
    return None


def memory_incident(min_available_bytes: int | None, floor_gib: float = 8.0) -> bool:
    """A host-memory incident (ADR-0021 addendum): our monitor saw less than `floor_gib`."""
    return min_available_bytes is not None and min_available_bytes < floor_gib * 2**30


__all__ = [
    "TRAIN_ORDER",
    "Attempt",
    "Job",
    "Ledger",
    "admit_nll_run",
    "admit_exp019",
    "admit_training_run",
    "admitted_run",
    "estimate_hours",
    "exp019_dir",
    "memory_incident",
    "new_ledger",
    "nll_tag",
    "next_action",
    "run_name_for",
    "s3_wait",
    "used_hours",
]
