"""Admission and sequential coordination of EXP-019's Spark runs (task-4 review R1–R3 and
re-review F1, F2, F4, F5 of 2026-10-10).

Contract: EXP-019's pre-registration ("How to run", "Cost estimate") and the ADR-0021 addendum of
2026-10-10 (S3, S5, the 60 h ceiling, the host-memory incident and the stops). Pure functions;
`scripts/coordinate_exp019.py` runs them against the second Spark with a locked local ledger.

1. `admit_training_run`: a fetched training run is measured only if its exit code is 0; its
   manifest names the expected run, the declared commit and that commit's uv.lock, the pinned
   trainer image and input digests, and its recorded container command is exactly the
   contracted one (`training_command_problems`: code, arms and held-out mounts, the trainer
   script and its exact options; no `--stop-after`, `--lora-r` or other option); `run.json`
   names the arm, seed, derived config, input digest and commit, trained the full accounted
   budget with packed rows equal to the local accounting, and the fetched adapter is the one
   the trainer recorded; the step log is complete and finite.
2. `admit_nll_run`: the capability contract (`evals.capability.admit_run`, with the pinned
   trainer image as the evaluation image) plus binding to the admitted training attempt (the
   mounted adapter's source is exactly that run's adapter directory, and its digest the
   admitted one) and coverage (one finite sum and one positive count per pinned item, in order,
   with the pinned counts).
3. `poll_decision`: from one `sft.spark_run.poll_script` reading: `fetch` an ended run;
   `incident` (stop the job) when the monitor's minimum available memory falls below the floor
   or the kernel's OOM-kill count rose since the run's start snapshot; `lost` when, after a
   grace period, the run directory or the container vanished without an exit code or the
   monitor is missing or stale; otherwise `wait`.
4. `next_action`: wait for a running job; relaunch a failed job once (`-retry1`), stop at its
   second failure; stop if used Spark time (environment, every attempt's wall time and its
   charged fetch/admission overhead) plus the next job's estimate plus the cleanup reserve would
   exceed the ceiling; else launch the next job of the fixed order (six trainings, then six NLL
   runs on their admitted training runs).
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import shlex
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
EXP019_CONFIG = "arms-wildchat-stem"
EXP019_SPARK = "dgx-spark-b"
SFT_RUNS_REL = "evalaware/work/sft-train/runs"  # `sft.spark_run.sft_root` of dgx-spark-b + /runs
TRAINER_OPTIONS = frozenset(
    {
        "--config", "--arm", "--seed", "--conversations", "--sha256", "--template-file",
        "--commit", "--device", "--control-rows", "--out", "--eval-items", "--eval-sha256",
    }
)  # fmt: skip


def _sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def _exit_ok(run_dir: Path) -> bool:
    path = run_dir / "exit_code"
    return path.exists() and path.read_text().strip() == "0"


def lock_sha256(commit: str) -> str:
    """SHA-256 of `uv.lock` at `commit` (git)."""
    import subprocess

    from evalaware.utils.paths import REPO_ROOT

    data = subprocess.run(
        ["git", "show", f"{commit}:uv.lock"], cwd=REPO_ROOT, capture_output=True, check=True
    ).stdout
    return hashlib.sha256(data).hexdigest()


def training_command_problems(
    command: str,
    *,
    image_id: str,
    commit: str,
    config_id: str,
    arm: str,
    seed: int,
    conversations_sha256: str,
    eval_items_sha256: str,
) -> list[str]:
    """Problems of a recorded training container command (`run_spark_sft.py launch`) against
    the contract: the pinned image; /code mounted from `code/<commit>`, /arms from
    `arms/<config_id>`, /cap present; `python3 scripts/run_sft.py` with exactly TRAINER_OPTIONS,
    each once, with the expected values (the arm's prepared file and digest, the staged A1
    template, the commit, cuda, eight control rows, /out/result and the pinned held-out curve
    items). An empty list means the command is the contracted one."""
    try:
        tokens = shlex.split(command)
    except ValueError:
        return ["the recorded command does not parse"]
    problems: list[str] = []
    mounts: dict[str, str] = {}
    k = 0
    while k < len(tokens):
        if tokens[k] == "-v" and k + 1 < len(tokens):
            src, _, rest = tokens[k + 1].partition(":")
            mounts[rest.split(":")[0]] = src
            k += 2
            continue
        k += 1
    if not mounts.get("/code", "").endswith(f"/code/{commit}"):
        problems.append("/code is not the declared commit's archive")
    if not mounts.get("/arms", "").endswith(f"/arms/{config_id}"):
        problems.append("/arms is not the derived config's staged arms")
    if "/cap" not in mounts:
        problems.append("the held-out curve items are not mounted")
    if image_id not in tokens or tokens.index(image_id) + 2 >= len(tokens):
        return [*problems, "not the pinned trainer image"]
    after = tokens[tokens.index(image_id) + 1 :]
    if after[:2] != ["python3", "scripts/run_sft.py"]:
        return [*problems, "not the trainer script"]
    args = after[2:]
    opts: dict[str, list[str]] = {}
    k = 0
    while k < len(args):
        if not args[k].startswith("--") or k + 1 >= len(args) or args[k + 1].startswith("--"):
            problems.append(f"malformed option {args[k]!r}")
            k += 1
            continue
        opts.setdefault(args[k], []).append(args[k + 1])
        k += 2
    if set(opts) != TRAINER_OPTIONS or any(len(v) != 1 for v in opts.values()):
        problems.append(f"options are not exactly the contracted ones: {sorted(opts)}")
    expected = {
        "--config": config_id,
        "--arm": arm,
        "--seed": str(seed),
        "--conversations": f"/arms/{arm}.jsonl",
        "--sha256": conversations_sha256,
        "--template-file": "/arms/a1-template.jinja",
        "--commit": commit,
        "--device": "cuda",
        "--control-rows": "8",
        "--out": "/out/result",
        "--eval-sha256": eval_items_sha256,
    }
    problems += [f"{k} {opts.get(k)} != {v}" for k, v in expected.items() if opts.get(k) != [v]]
    if not (opts.get("--eval-items") or [""])[0].startswith("/cap/"):
        problems.append("held-out curve items are not the staged ones")
    return problems


def admit_training_run(
    run_dir: Path,
    *,
    run: str,
    arm: str,
    seed: int,
    config_id: str,
    conversations_sha256: str,
    eval_items_sha256: str,
    accounting: Mapping[str, Any],
    image_id: str,
    commit: str,
    uv_lock_sha256: str,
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
        "manifest uv.lock": (man.get("uv_lock_sha256"), uv_lock_sha256),
        "manifest code archive": (inputs.get("code_archive"), commit),
        "manifest conversations": (inputs.get("conversations_sha256"), conversations_sha256),
        "manifest curve items": (inputs.get("eval_items_sha256"), eval_items_sha256),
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
    problems += training_command_problems(
        str(man.get("command", "")), image_id=image_id, commit=commit, config_id=config_id,
        arm=arm, seed=seed, conversations_sha256=conversations_sha256,
        eval_items_sha256=eval_items_sha256,
    )  # fmt: skip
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
    train_run: str,
    adapter_sha256: str,
    conf: Any,
    image_id: str,
    commit: str,
    uv_lock_sha256: str,
    expected_ids: Sequence[str],
    expected_tokens: np.ndarray,
) -> float:
    """Item 2 of the module docstring; returns the token-weighted held-out NLL."""
    from evalaware.evals.capability import admit_run, check_items, parse_container_command

    admit_run(
        cap_dir, measure="nll", run=run, adapter_sha256=adapter_sha256, conf=conf,
        eval_image_id=image_id, commit=commit, uv_lock_sha256=uv_lock_sha256,
    )  # fmt: skip
    problems: list[str] = []
    man = json.loads((cap_dir / "manifest.json").read_text())
    mounts, _ = parse_container_command(str(man.get("command", "")))
    sources = [src for src, target in mounts if target == "/adapter"]
    if sources != [f"$HOME/{SFT_RUNS_REL}/{train_run}/result/adapter"]:
        problems.append("the mounted adapter is not the admitted training run's")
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


def exp019_dir(kind: str, run: str) -> Path:
    """Local directory of one fetched EXP-019 attempt (never shared between attempts)."""
    from evalaware.utils.paths import ARTIFACTS_DIR

    return ARTIFACTS_DIR / "EXP-019" / ("runs" if kind == "train" else "capability") / run


def admit_exp019(
    kind: str, arm: str, seed: int, run: str, train_run: str | None, commit: str
) -> Any:
    """Admit one fetched EXP-019 attempt with its registered expectations (module docstring):
    the derived config's input digest and local accounting, the second Spark's pinned trainer
    image, the declared training commit and its uv.lock; an NLL attempt against its admitted
    training run and the pinned held-out items. Returns the training identity or the NLL value;
    raises ValueError."""
    from evalaware.evals import capability as cap
    from evalaware.sft import arms as sa
    from evalaware.utils.config import (
        load_capability_config,
        load_spark_config,
        load_trainable_arms_config,
    )

    conf = load_trainable_arms_config(EXP019_CONFIG)
    image = load_spark_config(EXP019_SPARK).images["trainer"]["image_id"]
    cconf = load_capability_config()
    lock = lock_sha256(commit)
    if kind == "train":
        manifest = json.loads((sa.arms_dir(conf) / "manifest.json").read_text())
        acc = json.loads((sa.arms_dir(conf) / "accounting" / f"{arm}-seed{seed}.json").read_text())
        return admit_training_run(
            exp019_dir("train", run), run=run, arm=arm, seed=seed, config_id=conf.id,
            conversations_sha256=manifest["arms"][arm]["sha256"],
            eval_items_sha256=cconf.heldout_nll["file_sha256"], accounting=acc, image_id=image,
            commit=commit, uv_lock_sha256=lock,
        )  # fmt: skip
    if train_run is None:
        raise ValueError("an NLL attempt needs its admitted training run")
    trained = admit_exp019("train", arm, seed, train_run, None, commit)
    tokens, ids = cap.heldout_expectations(cconf)
    return admit_nll_run(
        exp019_dir("nll", run), run=run, train_run=train_run,
        adapter_sha256=trained["adapter_sha256"], conf=cconf, image_id=image, commit=commit,
        uv_lock_sha256=lock, expected_ids=ids, expected_tokens=tokens,
    )  # fmt: skip


# ------------------------------------------------------------------------------ coordination


@dataclass
class Attempt:
    run: str
    launched: str
    ended: str | None = None
    exit_code: int | None = None
    admitted: bool | None = None
    overhead_hours: float = 0.0  # local fetch and admission time charged to the Spark budget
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

    def __post_init__(self) -> None:
        if isinstance(self.env_hours, bool) or not isinstance(self.env_hours, int | float):
            raise ValueError("env_hours must be a number")
        if not math.isfinite(self.env_hours) or self.env_hours < 0:
            raise ValueError("env_hours must be finite and nonnegative")
        for job in self.jobs:
            for a in job.attempts:
                if a.admitted not in (None, True, False):
                    raise ValueError(f"{a.run}: admitted must be true, false or null")
                if not math.isfinite(a.overhead_hours) or a.overhead_hours < 0:
                    raise ValueError(f"{a.run}: overhead hours must be finite and nonnegative")
                if a.ended is not None and _t(a.ended) < _t(a.launched):
                    raise ValueError(f"{a.run}: ended before it was launched")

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


def epoch(iso: str) -> int:
    """Seconds since the epoch of an ISO `...Z` time."""
    return int(_t(iso).timestamp())


def used_hours(ledger: Ledger, now: str) -> float:
    """Environment hours plus every attempt's wall time (a running one up to `now`) and its
    charged fetch/admission overhead."""
    total = ledger.env_hours
    for job in ledger.jobs:
        for a in job.attempts:
            total += (_t(a.ended or now) - _t(a.launched)).total_seconds() / 3600
            total += a.overhead_hours
    return total


def estimate_hours(ledger: Ledger, kind: str, defaults: Mapping[str, float]) -> float:
    """The next job's estimate: the longest completed attempt of that kind (with its overhead),
    else the default."""
    done = [
        (_t(a.ended) - _t(a.launched)).total_seconds() / 3600 + a.overhead_hours
        for j in ledger.jobs
        if j.kind == kind
        for a in j.attempts
        if a.ended is not None
    ]
    value = max(done) if done else float(defaults[kind])
    if not math.isfinite(value) or value < 0:
        raise ValueError("a job estimate must be finite and nonnegative")
    return value


def nll_tag(job: Job) -> str:
    """The capability command's `--tag` for a job's next NLL attempt."""
    return "exp019" + (f"-r{len(job.attempts)}" if job.attempts else "")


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
    return capability_run_name("nll", train_run, nll_tag(job))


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
    reserve_hours: float = 0.5,
    max_failures: int = 2,
) -> tuple[str, Any]:
    """("stopped", reason) | ("poll", (job, attempt)) | ("launch", (job, run name)) |
    ("done", None) (module docstring, item 4). `reserve_hours` keeps time for the S5 cleanup."""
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
        need = used_hours(ledger, now) + estimate_hours(ledger, job.kind, defaults) + reserve_hours
        if need > ceiling_hours:
            return "stopped", f"Spark time: {need:.1f} h would exceed {ceiling_hours} h"
        train_run = admitted_run(ledger, "train", job.arm, job.seed) if job.kind == "nll" else None
        return "launch", (job, run_name_for(job, train_run))
    return "done", None


def poll_decision(
    reading: Mapping[str, int | None],
    *,
    launched_epoch: int,
    grace_s: int = 900,
    stale_s: int = 600,
    floor_gib: float = 8.0,
) -> tuple[str, str]:
    """(action, reason) from one `poll_script` reading (module docstring, item 3): `fetch`,
    `incident`, `lost` or `wait`. An ended run is fetched (its exit code records a failure)."""
    now = int(reading["now"] or 0)
    if reading["exit"] is not None:
        return "fetch", f"exit {reading['exit']}"
    if memory_incident(reading["min_mem"], floor_gib):
        return "incident", f"min available memory {reading['min_mem']} B < {floor_gib} GiB"
    start, current = reading.get("oom_start"), reading.get("oom_now")
    if start is not None and current is not None and current > start:
        return "incident", f"kernel OOM kills rose from {start} to {current}"
    if now - launched_epoch <= grace_s:
        return "wait", "starting"
    if not reading["present"]:
        return "lost", "the run directory does not exist"
    if not reading["up"]:
        return "lost", "no container and no exit code"
    if start is None or current is None:
        return "lost", "the OOM-kill counters are unreadable"
    if not reading["samples"] or reading["last_sample"] is None:
        return "lost", "monitoring missing"
    if now - int(reading["last_sample"]) > stale_s:
        return "lost", "monitoring stale"
    return "wait", "running"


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
    "EXP019_CONFIG",
    "EXP019_SPARK",
    "TRAIN_ORDER",
    "Attempt",
    "Job",
    "Ledger",
    "admit_exp019",
    "admit_nll_run",
    "admit_training_run",
    "admitted_run",
    "epoch",
    "estimate_hours",
    "exp019_dir",
    "lock_sha256",
    "memory_incident",
    "new_ledger",
    "next_action",
    "nll_tag",
    "poll_decision",
    "run_name_for",
    "s3_wait",
    "training_command_problems",
    "used_hours",
]
