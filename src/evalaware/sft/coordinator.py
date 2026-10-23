"""Admission and sequential coordination of EXP-019's Spark runs (task-4 review R1–R3 and
re-review F1, F2, F4, F5 of 2026-10-10).

Contract: EXP-019's pre-registration ("How to run", "Cost estimate") and the ADR-0021 addendum of
2026-10-10 (S3, S5, the 60 h ceiling, the host-memory incident and the stops). Pure functions;
`scripts/coordinate_exp019.py` runs them against the second Spark with a locked local ledger.

1. `admit_training_run`: a fetched training run is measured only if its exit code is 0; its
   manifest names the expected run, the declared commit and that commit's uv.lock, the pinned
   trainer image and input digests, and its recorded container command is byte-identical to
   the one `sft.spark_run.training_launch_command` builds from the expected parameters (the
   orchestration launches exactly that builder's output, so image, mounts, working directory,
   environment, script and options are all fixed); `run.json` names the arm, seed, derived
   config, input digest and commit, trained the full accounted budget with packed rows equal to
   the local accounting, and the fetched adapter is the one the trainer recorded; the step log
   is complete and finite.
2. `admit_nll_run`: the capability contract (`evals.capability.admit_run`, with the pinned
   trainer image as the evaluation image), a recorded command byte-identical to
   `sft.spark_run.nll_capability_command` for the admitted training run (its adapter mount),
   and coverage (one finite sum and one positive count per pinned item, in order, with the
   pinned counts).
3. `poll_decision`: from one `sft.spark_run.poll_script` reading, incident evidence first, for
   running and ended runs alike: `incident` when the monitor's minimum available memory fell
   below the floor or the kernel's OOM-kill count rose between the run's start snapshot and its
   end snapshot (or now, while it runs); `unknown` when the reading is incomplete (container
   state or OOM counters unreadable); then `fetch` for an ended run, `wait` for a finalising
   one (bounded; then `unknown`); after a grace period `lost` for a vanished directory, a
   wrapper that ended without an exit code, or a missing or stale monitor; else `wait`.
4. `next_action`: wait for a running job; relaunch a failed job once (`-retry1`), stop at its
   second failure; stop if used Spark time (environment, every attempt's wall time and its
   charged fetch/admission overhead) plus the next job's estimate (the longest admitted run of
   its kind, else the default; a short failure never lowers it) plus the cleanup reserve would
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
BASE = "base"  # the arm of a base capability job (seed BASE_SEED)
BASE_SEED = -1


@dataclass(frozen=True)
class Plan:
    """One experiment's fixed Spark job family (pure data; `scripts/coordinate_exp019.py --plan`).
    `train_order` lists (arm, seed) trainings; after them, `measures` run for base (if
    `base_capability`) and then for each training in the same order. `tag` suffixes capability
    run names; `capability_version` names the commit file the capability launches declare
    (`training-version.json` for EXP-019's NLL diagnostic, `evaluation.json` for a registered
    capability report). `defaults` are the per-kind estimates in hours."""

    experiment: str
    arms_config: str
    spark: str
    train_order: tuple[tuple[str, int], ...]
    measures: tuple[str, ...]
    base_capability: bool
    tag: str
    artifacts: str
    ceiling_hours: float
    defaults: tuple[tuple[str, float], ...]
    capability_version: str = "training-version.json"
    # the Stage 2 runner config whose canonical input paths admitted attempts are linked to
    # (`runner_inputs`, review F2 of 2026-10-13); None for a plan without a registered runner
    stage2_config: str | None = None
    # also fetch the registered exploratory training outputs with each training run: per-example
    # losses (review F5 of 2026-10-13); EXP-019 fetches none
    fetch_recorded: bool = False
    # and its quarter-epoch adapters (`--checkpoints`). EXP-020 fetches them after the chain
    # instead (≈ 9 GB per run at ≈ 1 MB/s would idle the Spark ≈ 2.5-3 h per run; EXP-021)
    fetch_checkpoints: bool = False
    # an S3 check failing on memory alone may trigger one agent page-cache flush per job boundary
    # (`flush_due`; `run_spark_sft.py flush`; owner authorisation, ADR-0021 addendum of 2026-10-13)
    flush: bool = False
    # also suffix training run names with `tag` (`<arm>-seed<k>[-retry<N>]-<tag>`), so a plan's
    # trainings never take a name an earlier experiment used on the same machine (EXP-019 left
    # `wild-free-seed0..2` on the second Spark; batch log of 2026-10-19 12:50Z). A trained
    # adapter's capability run then takes the tag from that name (`nll_tag`), so canonical names
    # stay `cap-<measure>-<base|arm-seedK>-<tag>`; EXP-019's names are unchanged
    tag_training: bool = False

    def default_hours(self) -> dict[str, float]:
        return dict(self.defaults)


EXP019_PLAN = Plan(
    experiment="EXP-019-s2-glimmer-stem-arm", arms_config=EXP019_CONFIG, spark=EXP019_SPARK,
    train_order=TRAIN_ORDER, measures=("nll",), base_capability=False, tag="exp019",
    artifacts="EXP-019", ceiling_hours=60.0, defaults=(("train", 8.0), ("nll", 0.2)),
)  # fmt: skip
# EXP-020 (ADR-0025, ADR-0021 addendum of 2026-10-13): five rank-128 trainings of the
# strengthened wild_free, then NLL/MMLU/IFEval for base and each adapter. Defaults from EXP-021
# (EXP-020 README, Cost estimate): a 246-248-step run 16.4-16.5 h; NLL 0.10 h, MMLU 1.61 h,
# IFEval 1.60-2.24 h per adapter, rounded up. Ceiling: the chain's 103-109 h plus one training
# retry and its reserve.
EXP020_PLAN = Plan(
    experiment="EXP-020-s2-strengthen-wildfree-r128", arms_config="arms-wildchat-strengthen",
    spark="dgx-spark-b", train_order=tuple(("wild_free", k) for k in range(5)),
    measures=("nll", "mmlu", "ifeval"), base_capability=True, tag="exp020", artifacts="EXP-020",
    ceiling_hours=130.0,
    defaults=(("train", 16.5), ("nll", 0.15), ("mmlu", 1.8), ("ifeval", 2.4)),
    capability_version="evaluation.json", stage2_config="configs/probe/stage2-strengthen.yaml",
    fetch_recorded=True, flush=True, tag_training=True,
)  # fmt: skip
PLANS = {"exp019": EXP019_PLAN, "exp020": EXP020_PLAN}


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


def command_mismatch(recorded: str, expected: str) -> str | None:
    """None if the recorded container command is byte-identical to the expected one, else a short
    description of the first differing shell word (re-review of 2026-10-10, finding 1: every
    execution-affecting setting — image, mount sources and targets, working directory,
    environment, script and options — is part of the compared string)."""
    if recorded == expected:
        return None
    try:
        a, b = shlex.split(recorded), shlex.split(expected)
    except ValueError:
        return "the recorded command does not parse"
    for k, (x, y) in enumerate(zip(a, b, strict=False)):
        if x != y:
            return f"word {k}: {x!r} != {y!r}"
    return f"{len(a)} words recorded, {len(b)} expected"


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
    expected_command: str,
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
    differs = command_mismatch(str(man.get("command", "")), expected_command)
    if differs:
        problems.append(f"the recorded command is not the contracted one ({differs})")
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
    expected_command: str,
) -> float:
    """Item 2 of the module docstring; returns the token-weighted held-out NLL."""
    from evalaware.evals.capability import admit_run, check_items

    admit_run(
        cap_dir, measure="nll", run=run, adapter_sha256=adapter_sha256, conf=conf,
        eval_image_id=image_id, commit=commit, uv_lock_sha256=uv_lock_sha256,
    )  # fmt: skip
    problems: list[str] = []
    man = json.loads((cap_dir / "manifest.json").read_text())
    differs = command_mismatch(str(man.get("command", "")), expected_command)
    if differs:
        problems.append(f"the recorded command is not the contracted one ({differs})")
    if f"/runs/{train_run}/result/adapter:/adapter" not in expected_command:
        problems.append("the expected command does not mount the admitted training run")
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
    from evalaware.sft import spark_run as sr
    from evalaware.utils.config import (
        load_capability_config,
        load_spark_config,
        load_trainable_arms_config,
    )
    from evalaware.utils.paths import DATA_DIR

    conf = load_trainable_arms_config(EXP019_CONFIG)
    spark = load_spark_config(EXP019_SPARK)
    image = spark.images["trainer"]["image_id"]
    cconf = load_capability_config()
    lock = lock_sha256(commit)
    held = json.loads(
        (DATA_DIR / "processed" / "capability" / cconf.id / "manifest.json").read_text()
    )
    items = (f"/cap/{cconf.id}/{held['file']}", held["sha256"])
    if kind == "train":
        manifest = json.loads((sa.arms_dir(conf) / "manifest.json").read_text())
        spec = manifest["arms"][arm]
        acc = json.loads((sa.arms_dir(conf) / "accounting" / f"{arm}-seed{seed}.json").read_text())
        command = sr.training_launch_command(
            spark, name=run, config_id=conf.id, arm=arm, seed=seed,
            conversations_path=f"/arms/{spec['path']}", conversations_sha256=spec["sha256"],
            commit=commit, control_rows=8, eval_items=items,
        )  # fmt: skip
        return admit_training_run(
            exp019_dir("train", run), run=run, arm=arm, seed=seed, config_id=conf.id,
            conversations_sha256=spec["sha256"], eval_items_sha256=items[1], accounting=acc,
            image_id=image, commit=commit, uv_lock_sha256=lock, expected_command=command,
        )  # fmt: skip
    if train_run is None:
        raise ValueError("an NLL attempt needs its admitted training run")
    trained = admit_exp019("train", arm, seed, train_run, None, commit)
    tokens, ids = cap.heldout_expectations(cconf)
    command = sr.nll_capability_command(
        spark, name=run, image_id=image, commit=commit, config_id=conf.id, train_run=train_run,
        items_path=items[0], items_sha256=items[1],
    )  # fmt: skip
    return admit_nll_run(
        exp019_dir("nll", run), run=run, train_run=train_run,
        adapter_sha256=trained["adapter_sha256"], conf=cconf, image_id=image, commit=commit,
        uv_lock_sha256=lock, expected_ids=ids, expected_tokens=tokens, expected_command=command,
    )  # fmt: skip


def job_dir(plan: Plan, kind: str, run: str) -> Path:
    """Local directory of one fetched attempt of `plan` (never shared between attempts):
    `<artifacts>/attempts/{runs,capability}/<run>`. It is never a path the Stage 2 runner reads,
    so a failed first attempt cannot occupy a canonical input; `runner_inputs` links the admitted
    attempt there (review F2 of 2026-10-13)."""
    from evalaware.utils.paths import ARTIFACTS_DIR

    sub = "runs" if kind == "train" else "capability"
    return ARTIFACTS_DIR / plan.artifacts / "attempts" / sub / run


def training_adapter(plan: Plan, arm: str, seed: int, train_run: str, commit: str) -> str:
    """The adapter SHA-256 of an admitted training run, re-admitted at its training version."""
    return admit_plan_job(plan, "train", arm, seed, train_run, None, commit)["adapter_sha256"]


def admit_plan_job(
    plan: Plan,
    kind: str,
    arm: str,
    seed: int,
    run: str,
    train_run: str | None,
    commit: str,
    evaluation_commit: str | None = None,
) -> Any:
    """Admit one fetched attempt of `plan` (EXP-019: `admit_exp019`, unchanged). Otherwise:
    a training attempt exactly as EXP-019's (`admit_training_run` with the plan's arms config,
    machine, local per-seed accounting and the builder's command); a capability attempt by the
    capability contract (`evals.capability.admit_run`: exit 0, run name, declared commit and
    uv.lock, image, datasets, lm-eval argv, base without an adapter or exactly the admitted
    training run's adapter), a recorded command byte-identical to `spark_run.capability_command`
    for the expected parameters; for NLL one finite sum and one positive count per pinned item in
    order; for MMLU and IFEval complete samples (`evals.capability.check_samples` against the
    staged datasets: every item once, binary metrics, IFEval instruction lists; review of
    2026-10-13, finding 3). NLL is admitted against the trainer image where the machine's eval
    image says `nll: false`. `commit` is the training version: a capability attempt is admitted
    at `evaluation_commit` (default `commit`), its training run re-admitted at `commit` (finding
    1). Returns the training identity, the NLL value or the admission provenance; raises
    ValueError. `decide_stage2` repeats the full capability admission at the report."""
    if plan == EXP019_PLAN:
        return admit_exp019(kind, arm, seed, run, train_run, commit)
    evaluation = commit if evaluation_commit is None else evaluation_commit
    from evalaware.evals import capability as cap
    from evalaware.sft import arms as sa
    from evalaware.sft import spark_run as sr
    from evalaware.utils.config import (
        load_capability_config,
        load_spark_config,
        load_trainable_arms_config,
    )
    from evalaware.utils.paths import DATA_DIR

    conf = load_trainable_arms_config(plan.arms_config)
    spark = load_spark_config(plan.spark)
    cconf = load_capability_config()
    held = json.loads(
        (DATA_DIR / "processed" / "capability" / cconf.id / "manifest.json").read_text()
    )
    items = (f"/cap/{cconf.id}/{held['file']}", held["sha256"])
    if kind == "train":
        manifest = json.loads((sa.arms_dir(conf) / "manifest.json").read_text())
        spec = manifest["arms"][arm]
        acc = json.loads((sa.arms_dir(conf) / "accounting" / f"{arm}-seed{seed}.json").read_text())
        command = sr.training_launch_command(
            spark, name=run, config_id=conf.id, arm=arm, seed=seed,
            conversations_path=f"/arms/{spec['path']}", conversations_sha256=spec["sha256"],
            commit=commit, control_rows=8, eval_items=items,
        )  # fmt: skip
        return admit_training_run(
            job_dir(plan, "train", run), run=run, arm=arm, seed=seed, config_id=conf.id,
            conversations_sha256=spec["sha256"], eval_items_sha256=items[1], accounting=acc,
            image_id=spark.images["trainer"]["image_id"], commit=commit,
            uv_lock_sha256=lock_sha256(commit), expected_command=command,
        )  # fmt: skip
    ev = spark.images["eval"]
    image = (
        spark.images["trainer"]["image_id"]
        if kind == "nll" and ev.get("nll") is False
        else (ev["image_id"])
    )
    adapter = None
    if arm != BASE:
        if train_run is None:
            raise ValueError(f"a {kind} attempt needs its admitted training run")
        adapter = training_adapter(plan, arm, seed, train_run, commit)
    where = job_dir(plan, kind, run)
    record = cap.admit_run(
        where, measure=kind, run=run, adapter_sha256=adapter, conf=cconf, eval_image_id=image,
        commit=evaluation, uv_lock_sha256=lock_sha256(evaluation),
    )  # fmt: skip
    expected = sr.capability_command(
        spark, name=run, image_id=image, commit=evaluation, config_id=conf.id, what=kind,
        train_run=None if arm == BASE else train_run, items=items if kind == "nll" else None,
    )  # fmt: skip
    man = json.loads((where / "manifest.json").read_text())
    differs = command_mismatch(str(man.get("command", "")), expected)
    if differs:
        raise ValueError(f"{run}: the recorded command is not the contracted one ({differs})")
    if kind != "nll":
        data_dir = DATA_DIR / "processed" / "capability" / "datasets"
        cap.verify_datasets(cconf, data_dir)
        try:  # missing, partial or malformed samples are a refused attempt, never a crash
            samples = cap.read_samples(where / "result" / "lm_eval", "evalaware_")
            counts = cap.instruction_counts(data_dir, cconf) if kind == "ifeval" else None
            cap.check_samples(samples, kind, cap.expected_items(kind, data_dir, cconf), counts)
        except (KeyError, OSError, ValueError) as exc:
            raise ValueError(f"{run}: incomplete {kind} samples ({str(exc)[:160]})") from exc
        return record
    tokens, ids = cap.heldout_expectations(cconf)
    d = json.loads((where / "result" / "nll.json").read_text())
    s = np.asarray(d.get("sum", []), dtype=np.float64)
    t = np.asarray(d.get("tokens", []), dtype=np.float64)
    cap.check_items(s, t)
    if d.get("items") != list(ids) or not np.array_equal(t, np.asarray(tokens)):
        raise ValueError(f"{run}: NLL rows are not the pinned items and counts in order")
    return float(s.sum() / t.sum())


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
    key: str  # train:<arm>:<seed> or <measure>:<arm>:<seed> (base: <measure>:base:-1)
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
    pending_stop: str | None = None  # run whose container must be stopped and verified first
    # Agent page-cache flush state (EXP-020; third targeted re-review of 2026-10-13): the time of
    # a flush whose outcome is not verified (set before the flush command runs, cleared only on
    # its verified `ok` or its explicit "nothing done"), the time of the last flush attempt
    # (`flush_due`), and the owner's resolutions of unverified flushes (append-only).
    flush_pending: str | None = None
    last_flush: str | None = None
    flush_resolutions: list[dict] = field(default_factory=list)
    # the owner's decisions to resume after an inspected stop (`resume --note`; append-only)
    resumes: list[dict] = field(default_factory=list)

    def __post_init__(self) -> None:
        if isinstance(self.env_hours, bool) or not isinstance(self.env_hours, int | float):
            raise ValueError("env_hours must be a number")
        for name in ("flush_pending", "last_flush"):
            value = getattr(self, name)
            if value is not None:
                _t(value)  # a valid ...Z time, or ValueError
        if not isinstance(self.flush_resolutions, list):
            raise ValueError("flush_resolutions must be a list")
        if not isinstance(self.resumes, list):
            raise ValueError("resumes must be a list")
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
        return cls(
            raw["env_hours"], jobs, raw.get("s3_wait_since"), raw.get("stopped"),
            raw.get("pending_stop"), raw.get("flush_pending"), raw.get("last_flush"),
            raw.get("flush_resolutions", []), raw.get("resumes", []),
        )  # fmt: skip


def new_ledger(env_hours: float, plan: Plan = EXP019_PLAN) -> Ledger:
    """The fixed job order: the plan's trainings; then, per checkpoint (base first if the plan
    measures it, then the trainings in the same order), each capability measure in turn. For
    EXP-019: the six trainings, then the six NLL runs in the same order."""
    jobs = [Job(f"train:{a}:{s}", "train", a, s) for a, s in plan.train_order]
    checkpoints = ([(BASE, BASE_SEED)] if plan.base_capability else []) + list(plan.train_order)
    jobs += [Job(f"{w}:{a}:{s}", w, a, s) for a, s in checkpoints for w in plan.measures]
    return Ledger(env_hours, jobs)


def _t(iso: str) -> dt.datetime:
    return dt.datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.UTC)


def epoch(iso: str) -> int:
    """Seconds since the epoch of an ISO `...Z` time."""
    return int(_t(iso).timestamp())


def flush_due(ledger: Ledger, last_flush: str | None) -> bool:
    """Whether an agent page-cache flush may run before the next launch (`Plan.flush`): at most
    one per job boundary, so none since the latest attempt ended (`last_flush`: the ledger's
    `last_flush`, the time of the last flush attempt, or None). A flush that did not restore
    enough memory is not repeated; the S3 wait (`s3_wait`) then runs its course."""
    if last_flush is None:
        return True
    ended = [a.ended for j in ledger.jobs for a in j.attempts if a.ended]
    return bool(ended) and _t(last_flush) < max(_t(e) for e in ended)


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
    """The next job's estimate: the longest admitted (complete) attempt of that kind, with its
    overhead, but never below the default; failed attempts are spent time (`used_hours`) and
    never lower the estimate of a retry (re-review of 2026-10-10, finding 4)."""
    done = [
        (_t(a.ended) - _t(a.launched)).total_seconds() / 3600 + a.overhead_hours
        for j in ledger.jobs
        if j.kind == kind
        for a in j.attempts
        if a.ended is not None and a.admitted is True
    ]
    value = max([float(defaults[kind]), *done])
    if not math.isfinite(value) or value < 0:
        raise ValueError("a job estimate must be finite and nonnegative")
    return value


def train_tag(job: Job, plan: Plan = EXP019_PLAN) -> str:
    """The training launch's `--tag` for a job's next attempt: `retry<N>` after a failure, then
    the plan's tag under `tag_training` ("" for EXP-019's first attempts)."""
    n = len(job.attempts)
    parts = (f"retry{n}" if n else "", plan.tag if plan.tag_training else "")
    return "-".join(p for p in parts if p)


def first_train_run(arm: str, seed: int, plan: Plan = EXP019_PLAN) -> str:
    """Run name of a training's first attempt (`run_name_for` of a job without attempts)."""
    from evalaware.sft.spark_run import run_name

    return run_name(arm, seed, plan.tag if plan.tag_training else "")


def nll_tag(job: Job, plan: Plan = EXP019_PLAN) -> str:
    """The capability command's `--tag` for a job's next capability attempt (any measure): the
    plan's tag, `-r<N>` after a failure. Under `tag_training` a trained adapter's run name
    already ends with the plan's tag, so only `r<N>` remains ("" for a first attempt)."""
    retry = f"r{len(job.attempts)}" if job.attempts else ""
    if plan.tag_training and job.arm != BASE:
        return retry
    return plan.tag + (f"-{retry}" if retry else "")


def run_name_for(job: Job, train_run: str | None = None, plan: Plan = EXP019_PLAN) -> str:
    """Run name of a job's next attempt. Training: `<arm>-seed<k>`, `-retry<N>` after a failure,
    then `-<tag>` under `tag_training`. Capability: `cap-<measure>-<admitted training run or
    base>-<tag>`, `-r<N>` after a failure (the capability command's tag, `nll_tag`; under
    `tag_training` the training run's name carries the tag); `train_run` is the admitted training
    attempt's run name (None only for a base job)."""
    from evalaware.sft.spark_run import capability_run_name, run_name

    if job.kind == "train":
        return run_name(job.arm, job.seed, train_tag(job, plan))
    if job.arm == BASE:
        return capability_run_name(job.kind, None, nll_tag(job, plan))
    if train_run is None:
        raise ValueError(f"a {job.kind} job needs its admitted training run")
    return capability_run_name(job.kind, train_run, nll_tag(job, plan))


def runner_inputs(
    plan: Plan, ledger: Ledger, artifacts: Path
) -> tuple[dict[Path, Path], dict[str, dict[str, str]]]:
    """Review F2 of 2026-10-13: where the Stage 2 runner (`plan.stage2_config`) reads each
    admitted job. Returns ({canonical path: admitted attempt directory (`job_dir`)} for every
    admitted job, all under `artifacts`) and the capability retries record
    (`results/capability-retries.json`, read by `probes.stage2.capability_runs`): {canonical
    capability run name: {"run": admitted run, "reason": ...}} for every admitted
    capability attempt not named canonically (its own retry `-r<N>`, or a retried training run's
    `-retry<N>`). Canonical paths: training, `adapters` without `/result/adapter` (e.g.
    `EXP-020/runs/wild_free-seed0`); capability, `capability.root` plus
    `cap-<measure>-<base|arm-seedK>-<tag>`."""
    from evalaware.probes.stage2 import Stage2Config
    from evalaware.sft.spark_run import capability_run_name, run_name
    from evalaware.utils.config import from_dict, load_yaml
    from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT

    if plan.stage2_config is None:
        return {}, {}
    cfg = from_dict(Stage2Config, load_yaml(REPO_ROOT / plan.stage2_config))
    suffix = "/result/adapter"
    if not cfg.adapters.endswith(suffix):
        raise ValueError(f"{plan.stage2_config}: adapters must end with {suffix}")
    tag = str(cfg.capability["tag"])
    if tag != plan.tag:
        raise ValueError(f"{plan.stage2_config}: capability tag {tag!r} is not the plan's")
    links: dict[Path, Path] = {}
    retries: dict[str, dict[str, str]] = {}
    for job in ledger.jobs:
        if not job.done:
            continue
        actual = job.attempts[-1].run
        failed = [f"{a.run} (exit {a.exit_code}; {a.note or 'not admitted'})"
                  for a in job.attempts[:-1]]  # fmt: skip
        if job.kind == "train":
            canonical = artifacts / cfg.adapters.removesuffix(suffix).format(
                arm=job.arm, seed=job.seed
            )
        else:
            train = None if job.arm == BASE else run_name(job.arm, job.seed)
            name = capability_run_name(job.kind, train, tag)
            canonical = artifacts / str(cfg.capability["root"]) / name
            if actual != name:
                why = [f"earlier attempts not admitted: {', '.join(failed)}"] if failed else []
                admitted = admitted_run(ledger, "train", job.arm, job.seed)
                if train is not None and admitted != first_train_run(job.arm, job.seed, plan):
                    why.append(f"its training run was retried ({admitted} admitted)")
                retries[name] = {"run": actual, "reason": "coordinator: " + "; ".join(why)}
        target = artifacts / job_dir(plan, job.kind, actual).relative_to(ARTIFACTS_DIR)
        if target == canonical or canonical in target.parents or target in canonical.parents:
            raise ValueError(f"{plan.stage2_config} reads the attempt tree itself ({canonical})")
        links[canonical] = target
    return links, retries


def link_runner_inputs(links: dict[Path, Path]) -> list[Path]:
    """Create each canonical path as a relative symlink to its admitted attempt directory
    (`runner_inputs`). A link that already points there is kept; any other existing path raises
    ValueError and is never replaced. Returns the links created."""
    import os

    made = []
    for canonical, target in sorted(links.items()):
        if not target.is_dir():
            raise ValueError(f"{target} is not a fetched attempt directory")
        rel = Path(os.path.relpath(target, canonical.parent))
        if canonical.is_symlink() and canonical.readlink() == rel:
            continue
        if canonical.exists() or canonical.is_symlink():
            raise ValueError(f"{canonical} exists and is not the link to {target}")
        canonical.parent.mkdir(parents=True, exist_ok=True)
        canonical.symlink_to(rel, target_is_directory=True)
        made.append(canonical)
    return made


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
    plan: Plan = EXP019_PLAN,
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
        if job.kind != "train" and job.arm != BASE and (job.arm, job.seed) not in trained:
            return "stopped", f"{job.key} has no admitted training run"
        need = used_hours(ledger, now) + estimate_hours(ledger, job.kind, defaults) + reserve_hours
        if need > ceiling_hours:
            return "stopped", f"Spark time: {need:.1f} h would exceed {ceiling_hours} h"
        train_run = (
            admitted_run(ledger, "train", job.arm, job.seed)
            if job.kind != "train" and job.arm != BASE
            else None
        )
        return "launch", (job, run_name_for(job, train_run, plan))
    return "done", None


POLL_STALE_S = 600  # a monitor older than this is stale (`poll_decision`, `poll_replaceable`)
POLL_FLOOR_GIB = 8.0  # host-memory incident floor (`memory_incident`)


def poll_decision(
    reading: Mapping[str, int | None],
    *,
    launched_epoch: int,
    grace_s: int = 900,
    stale_s: int = POLL_STALE_S,
    floor_gib: float = POLL_FLOOR_GIB,
    finalise_s: int = 600,
) -> tuple[str, str]:
    """(action, reason) from one `poll_script` reading (module docstring, item 3): `incident`,
    `unknown`, `fetch`, `lost` or `wait`. A finalising run (exit status recorded, end snapshot
    not yet published) waits up to `finalise_s` and is then `unknown`, never `lost`; a run is
    `lost` only when its wrapper ended without publishing an exit code (the wrapper publishes
    before it exits, and `poll_script` reads liveness before the published files)."""
    now = int(reading["now"] or 0)
    ended = reading["exit"] is not None
    if memory_incident(reading["min_mem"], floor_gib):
        return "incident", f"min available memory {reading['min_mem']} B < {floor_gib} GiB"
    start = reading.get("oom_start")
    last = reading.get("oom_end") if ended else reading.get("oom_now")
    if start is not None and last is not None and last > start:
        return "incident", f"kernel OOM kills rose from {start} to {last}"
    if reading.get("up") is None:
        return "unknown", "the container state could not be read"
    if ended:
        if start is None or last is None:
            return "unknown", "the run's OOM-kill counters are unreadable"
        return "fetch", f"exit {reading['exit']}"
    if reading.get("finalising") is not None:  # exited; the end snapshot is being written
        if int(reading["finalising"]) <= finalise_s:
            return "wait", "finalising"
        return "unknown", "finalisation stalled"
    if reading.get("wrapper") is None:
        return "unknown", "the run wrapper's state could not be read"
    if now - launched_epoch <= grace_s:
        return "wait", "starting"
    if not reading["present"]:
        return "lost", "the run directory does not exist"
    if not reading["wrapper"]:
        return "lost", "the run wrapper ended without an exit code"
    if not reading["up"]:
        return "wait", "wrapper alive without a container (starting or finalising)"
    if start is None or reading.get("oom_now") is None:
        return "unknown", "the OOM-kill counters are unreadable"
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


def memory_incident(min_available_bytes: int | None, floor_gib: float = POLL_FLOOR_GIB) -> bool:
    """A host-memory incident (ADR-0021 addendum): our monitor saw less than `floor_gib`."""
    return min_available_bytes is not None and min_available_bytes < floor_gib * 2**30


_POLL_KEYS = (
    "present", "wrapper", "exit", "finalising", "up", "now", "samples", "last_sample",
    "min_mem", "oom_now", "oom_start", "oom_end",
)  # fmt: skip
_NONE_OK = ("exit", "finalising", "oom_end")  # `none`/empty while a run is healthy and running


def poll_replaceable(text: str) -> bool:
    """Whether a redacted `poll_script` reply may be replaced by a later reading
    (`SparkAccess.read`; third targeted review of 2026-10-23): only when its intact lines (those
    redaction left whole) show a healthy running run and nothing else. Every key appears once;
    intact values are integers, or `none`/empty for `_NONE_OK`; the directory is present, the
    wrapper alive, an intact `exit none` and `finalising none`, a container up; and no intact value
    already shows a stop (no samples, a memory incident, a kernel OOM rise, stale monitoring).
    Redacted lines are numbers redaction corrupted, re-observed by the replacement; every other
    reply is kept and fails closed as before (a whitelist, not a list of failure markers)."""
    from evalaware.compute.spark import REDACTED

    intact: dict[str, str] = {}
    keys: list[str] = []
    for line in text.splitlines():
        key, _, value = line.strip().partition(" ")
        if not key:
            continue
        if REDACTED in key:
            return False
        keys.append(key)
        if REDACTED not in value:
            intact[key] = value.strip()
    if sorted(keys) != sorted(_POLL_KEYS):
        return False
    for key, value in intact.items():
        if not (value.isdigit() or (key in _NONE_OK and value in ("", "none"))):
            return False
    num = {k: int(v) for k, v in intact.items() if v.isdigit()}
    healthy = (
        num.get("present") == 1 and num.get("wrapper", 0) >= 1 and num.get("up", 0) >= 1
        and intact.get("exit") in ("", "none") and intact.get("finalising") in ("", "none")
    )  # fmt: skip
    if not healthy or num.get("samples") == 0 or memory_incident(num.get("min_mem")):
        return False
    if "oom_now" in num and "oom_start" in num and num["oom_now"] > num["oom_start"]:
        return False
    if "now" in num and "last_sample" in num and num["now"] - num["last_sample"] > POLL_STALE_S:
        return False
    return True


__all__ = [
    "BASE",
    "BASE_SEED",
    "EXP019_CONFIG",
    "EXP019_PLAN",
    "EXP020_PLAN",
    "PLANS",
    "Plan",
    "EXP019_SPARK",
    "TRAIN_ORDER",
    "Attempt",
    "Job",
    "Ledger",
    "admit_exp019",
    "admit_plan_job",
    "job_dir",
    "training_adapter",
    "admit_nll_run",
    "admit_training_run",
    "admitted_run",
    "epoch",
    "estimate_hours",
    "exp019_dir",
    "first_train_run",
    "lock_sha256",
    "memory_incident",
    "new_ledger",
    "next_action",
    "nll_tag",
    "poll_decision",
    "poll_replaceable",
    "run_name_for",
    "s3_wait",
    "train_tag",
    "command_mismatch",
    "used_hours",
]
