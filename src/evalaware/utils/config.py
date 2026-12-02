"""YAML configs validated into dataclasses.

Every hyperparameter, path and model id lives in configs/ (AGENTS.md section 7). Loading is strict:
unknown keys and missing required keys raise, so a typo in a YAML cannot silently change a run.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, TypeVar

import yaml

from evalaware.utils.paths import CONFIGS_DIR

T = TypeVar("T")


@dataclass(frozen=True)
class ModelConfig:
    id: str
    hf_id: str
    family: str
    size_b: float
    stage: str
    pair_with: str | None = None
    # Declared base checkpoint (a base model names itself); probe-direction cosines are computed
    # only between models of equal width and the same base (probes.compare, ADR-0012 R6).
    base: str | None = None
    dtype: str = "bfloat16"
    n_layers: int | None = None
    license: str = ""
    gated: bool = False
    revision: str | None = None
    notes: str = ""
    # A LoRA adapter of our own SFT runs on top of hf_id@revision (stage custom-sft):
    # {path: directory relative to the artifacts root, sha256: of adapter_model.safetensors}.
    adapter: dict[str, str] | None = None

    STAGES = ("base", "sft", "dpo", "instruct", "think-sft", "think-dpo", "think", "custom-sft")

    def __post_init__(self) -> None:
        if self.stage not in self.STAGES:
            raise ValueError(f"{self.id}: unknown stage {self.stage!r}; allowed: {self.STAGES}")
        if self.stage == "base" and self.base not in (None, self.id):
            raise ValueError(f"{self.id}: a base model declares itself as base, not {self.base!r}")
        if self.adapter is not None:
            if self.stage != "custom-sft" or set(self.adapter) != {"path", "sha256"}:
                raise ValueError(f"{self.id}: an adapter needs stage custom-sft, path and sha256")
            if not re.fullmatch(r"[0-9a-f]{64}", str(self.adapter["sha256"])):
                raise ValueError(f"{self.id}: adapter sha256 must be a SHA-256 hex digest")

    @property
    def is_base(self) -> bool:
        return self.stage == "base"


@dataclass(frozen=True)
class DatasetConfig:
    id: str
    role: str
    source: str
    license: str
    gated: bool
    redistributable: bool
    loader: str
    params: dict[str, Any] = field(default_factory=dict)
    revision: str | None = None  # Hub commit SHA; pin before measured runs (ADR-0002)
    notes: str = ""

    ROLES = ("test-set", "sft-source", "probe-train")

    def __post_init__(self) -> None:
        if self.role not in self.ROLES:
            raise ValueError(f"{self.id}: unknown role {self.role!r}; allowed: {self.ROLES}")


@dataclass(frozen=True)
class ProbeConfig:
    id: str
    positions: list[str]
    layers: str | list[float]
    classifiers: list[str]
    logreg_c_grid: list[float]
    standardize: bool
    cv_folds: int
    n_bootstrap: int
    n_random_directions: int
    max_length: int
    batch_size: int
    seed: int
    primary: dict[str, Any]
    n_jobs: int  # worker processes over layer x position cells; 1 = sequential, -1 = all cores
    blas_threads: int  # BLAS/OpenMP threads per worker (ignored when n_jobs == 1)
    # Frozen sentence encoder for the semantic baseline of zero-shot cross-set runs (ADR-0006):
    # model, revision, license, pooling, max_length, batch_size. None = no semantic baseline.
    semantic_baseline: dict[str, Any] | None = None

    def __post_init__(self) -> None:
        if self.semantic_baseline is not None:
            missing = {"model", "revision"} - set(self.semantic_baseline)
            if missing:
                raise ValueError(f"{self.id}: semantic_baseline lacks {sorted(missing)}")
        if self.n_jobs == 0 or self.n_jobs < -1:
            raise ValueError(f"{self.id}: n_jobs must be >= 1 or -1, got {self.n_jobs}")
        if self.blas_threads < 1:
            raise ValueError(f"{self.id}: blas_threads must be >= 1, got {self.blas_threads}")


@dataclass(frozen=True)
class LoraConfig:
    r: int
    alpha: int
    use_rslora: bool
    dropout: float
    target_modules: list[str]


@dataclass(frozen=True)
class TrainingConfig:
    learning_rate: float
    lr_scheduler_type: str
    warmup_ratio: float
    weight_decay: float
    num_train_epochs: int
    effective_batch_size: int
    max_length: int
    packing: bool
    packing_strategy: str
    assistant_only_loss: bool
    bf16: bool
    gradient_checkpointing: bool


@dataclass(frozen=True)
class DataBudget:
    assistant_token_budget: int
    english_only: bool
    max_turns: int


@dataclass(frozen=True)
class SFTRecipe:
    id: str
    frozen_since: str
    base_model: str
    lora: LoraConfig
    training: TrainingConfig
    data: DataBudget
    seeds: list[int]
    rank_sweep: list[int] = field(default_factory=list)


@dataclass(frozen=True)
class SFTAccountingConfig:
    """Explicit dry-run layout; not a trainer or a change to the frozen recipe."""

    packing_map_batch_size: int
    per_device_batch_size: int
    gradient_accumulation_steps: int
    world_size: int
    dataloader_drop_last: bool

    def __post_init__(self) -> None:
        for name in (
            "packing_map_batch_size",
            "per_device_batch_size",
            "gradient_accumulation_steps",
            "world_size",
        ):
            value = getattr(self, name)
            if type(value) is not int or value < 1:
                raise ValueError(f"{name} must be a positive integer")
        if self.world_size != 1:
            raise ValueError("R-F supports one device only; distributed sampler needs a new audit")
        if type(self.dataloader_drop_last) is not bool:
            raise ValueError("dataloader_drop_last must be boolean")


@dataclass(frozen=True)
class PromptPathConfig:
    """ADR-0040 engineering graph extension; never a measured-training release."""

    id: str
    arms_config: str
    source_arm: str
    conversations_sha256: str
    recipe: str
    header_token_ids: list[int]
    seeds: list[int]
    cache_layers: str
    cache_positions: list[str]
    smoke_only: bool = False

    def __post_init__(self) -> None:
        if not self.header_token_ids or any(
            type(x) is not int or x < 0 for x in self.header_token_ids
        ):
            raise ValueError("header_token_ids must be nonempty nonnegative integer IDs")
        if type(self.smoke_only) is not bool:
            raise ValueError("smoke_only must be boolean")
        if not re.fullmatch(r"[0-9a-f]{64}", self.conversations_sha256):
            raise ValueError("need a pinned conversation SHA256")
        minimum = 1 if self.smoke_only else 2
        if len(self.seeds) < minimum or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("need distinct paired seeds")
        if any(type(x) is not int or x < 0 for x in self.seeds):
            raise ValueError("seeds must be nonnegative integers")
        if self.cache_layers != "all" or self.cache_positions != ["last_token", "mean_pool"]:
            raise ValueError("owner chose all layers and both existing positions")


@dataclass(frozen=True)
class PromptPathStudyConfig:
    """EXP-038 fixed paired family, inference scales and finite execution envelope."""

    id: str
    experiment: str
    config_name: str
    graph_config: str
    smoke_config: str
    logging: str
    capability_config: str
    heldout_filename: str
    expected_accounting: dict[int, dict[str, Any]]
    spark: str
    artifact_root: str
    tag: str
    fit_dataset: str
    confirmation_dataset: str
    confirmation_sha256: str
    probe_config: str
    paired_config: str
    primary_layer: int
    primary_position: str
    primary_readout: str
    seeds: list[int]
    train_order: list[list[Any]]
    measures: list[str]
    alpha: float
    n_bootstrap: int
    analysis_seed: int
    material: float
    max_half_width: float
    spark_hours: float
    local_compute_hours: float
    local_new_bytes: int
    local_reserve_bytes: int
    remote_new_bytes: int
    infrastructure_retries: int
    default_hours: dict[str, float]
    job_wall_hours: dict[str, float]
    cleanup_seconds: int
    fetch_reserve_hours: float
    min_available_gib_observed: float
    monitor_interval_seconds: int
    monitor_slack_seconds: int
    poll_seconds: int
    operation_timeout_seconds: int
    unreachable_seconds: int
    s3_wait_hours: float
    launch_reserve_hours: float
    next_remote_bytes: dict[str, int]
    cache_prefix: str
    reference_arrays: str
    extraction_estimate_hours: float
    analysis_reserve_hours: float
    extraction_peak_bytes: int
    local_operation_reserve_hours: float

    def __post_init__(self) -> None:
        import math

        if self.seeds != list(range(8)) or any(type(seed) is not int for seed in self.seeds):
            raise ValueError("ADR-0041 fixes seeds 0-7")
        if set(self.expected_accounting) != set(self.seeds):
            raise ValueError("all registered seeds need pinned accounting")
        for record in self.expected_accounting.values():
            if set(record) != {
                "step_ledger_sha256",
                "packed_sha256",
                "optimizer_steps",
                "trained_loss_tokens",
            }:
                raise ValueError("incomplete expected accounting fields")
            if any(
                not re.fullmatch(r"[0-9a-f]{64}", record[k])
                for k in ("step_ledger_sha256", "packed_sha256")
            ):
                raise ValueError("pinned accounting digest required")
        expected = [
            [condition, seed]
            for seed in self.seeds
            for condition in (("open", "blocked") if seed % 2 == 0 else ("blocked", "open"))
        ]
        if self.train_order != expected or any(type(row[1]) is not int for row in self.train_order):
            raise ValueError("paired run order must be fixed and counterbalanced")
        if self.measures != ["nll", "mmlu", "ifeval"]:
            raise ValueError("retain the complete capability panel")
        if not re.fullmatch(r"[0-9a-f]{64}", self.confirmation_sha256):
            raise ValueError("confirmation identity required")
        if (
            self.primary_layer != 16
            or self.primary_position != "last_token"
            or self.primary_readout != "L0"
        ):
            raise ValueError("the adopted primary W cell is frozen")
        for name in (
            "n_bootstrap",
            "local_new_bytes",
            "local_reserve_bytes",
            "remote_new_bytes",
            "cleanup_seconds",
            "monitor_interval_seconds",
            "monitor_slack_seconds",
            "poll_seconds",
            "operation_timeout_seconds",
            "unreachable_seconds",
            "extraction_peak_bytes",
        ):
            if type(getattr(self, name)) is not int or getattr(self, name) < 1:
                raise ValueError(f"{name} must be a positive integer")
        for name in (
            "spark_hours",
            "local_compute_hours",
            "material",
            "max_half_width",
            "fetch_reserve_hours",
            "min_available_gib_observed",
            "s3_wait_hours",
            "launch_reserve_hours",
            "extraction_estimate_hours",
            "analysis_reserve_hours",
            "local_operation_reserve_hours",
        ):
            value = getattr(self, name)
            if isinstance(value, bool) or not math.isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be positive and finite")
        if not 0 < self.alpha < 1 or type(self.analysis_seed) is not int or self.analysis_seed < 0:
            raise ValueError("invalid inferential alpha/seed")
        if self.n_bootstrap < 2:
            raise ValueError("at least two item draws required")
        if type(self.infrastructure_retries) is not int or self.infrastructure_retries != 1:
            raise ValueError("one infrastructure retry total, never one per job")
        for values in (self.default_hours, self.job_wall_hours):
            if set(values) != {"train", *self.measures} or any(
                isinstance(x, bool) or not math.isfinite(x) or x <= 0 for x in values.values()
            ):
                raise ValueError("finite estimates/caps for every job kind required")
        if any(self.job_wall_hours[k] < v for k, v in self.default_hours.items()):
            raise ValueError("job cap below its conservative estimate")
        if set(self.next_remote_bytes) != set(self.default_hours) or any(
            type(x) is not int or x < 1 for x in self.next_remote_bytes.values()
        ):
            raise ValueError("positive artifact reservation for every job kind required")
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]+", self.cache_prefix):
            raise ValueError("closed new-cache namespace required")


@dataclass(frozen=True)
class PromptPath7BSmokeConfig:
    """EXP-037 real-environment prefix smoke, with finite operational limits."""

    id: str
    graph_config: str
    gpu_preflight_config: str
    trainer_freeze_file: str
    spark: str
    steps: int
    full_steps: int
    conditions: list[str]
    job_wall_seconds: int
    cleanup_seconds: int
    host_python: str
    monitor_interval_seconds: int
    monitor_slack_seconds: int
    total_wall_seconds: int
    remote_bytes_cap: int
    min_available_gib_observed: float
    expected_trainable_parameters: int
    base_shard_sha256: dict[str, str]

    def __post_init__(self) -> None:
        if self.conditions != ["open", "blocked"]:
            raise ValueError("smoke condition order is fixed open then blocked")
        for key in (
            "steps",
            "full_steps",
            "job_wall_seconds",
            "cleanup_seconds",
            "monitor_interval_seconds",
            "monitor_slack_seconds",
            "total_wall_seconds",
            "remote_bytes_cap",
        ):
            if type(getattr(self, key)) is not int or getattr(self, key) < 1:
                raise ValueError(f"{key} must be a positive integer")
        if not self.host_python.startswith("/"):
            raise ValueError("absolute host interpreter required")
        if self.total_wall_seconds < 2 * (self.job_wall_seconds + self.cleanup_seconds):
            raise ValueError("total smoke cap must cover both job caps")
        if self.steps >= self.full_steps:
            raise ValueError("engineering prefix must be shorter than the frozen full schedule")
        if self.min_available_gib_observed <= 0 or self.expected_trainable_parameters <= 0:
            raise ValueError("positive memory/parameter admission required")
        if not self.base_shard_sha256 or any(
            not re.fullmatch(r"model-[0-9]+-of-[0-9]+\.safetensors", name)
            or not re.fullmatch(r"[0-9a-f]{64}", digest)
            for name, digest in self.base_shard_sha256.items()
        ):
            raise ValueError("smoke needs pinned base shard content hashes")


@dataclass(frozen=True)
class PromptPathSmokeConfig:
    """Finite random-model engineering procedure for EXP-036, never a W experiment."""

    id: str
    seed: int
    model: dict[str, Any]
    header_token_ids: list[int]
    original: list[int]
    replaced: list[int]
    labels: list[int]
    atol: float
    max_cpu_seconds: int

    def __post_init__(self) -> None:
        if len(self.original) != len(self.replaced) or len(self.original) != len(self.labels):
            raise ValueError("smoke sequences/labels must have equal lengths")
        if self.atol <= 0 or self.max_cpu_seconds <= 0 or self.seed < 0:
            raise ValueError("invalid smoke precision or resource limit")
        if self.model.get("num_hidden_layers", 0) < 2:
            raise ValueError("header leakage smoke needs at least two layers")


@dataclass(frozen=True)
class SFTCondition:
    id: str
    cell: dict[str, str]
    dataset: str
    responses_from: str = "original"
    rewrite: dict[str, Any] | None = None
    filters: dict[str, Any] = field(default_factory=dict)
    notes: str = ""


@dataclass(frozen=True)
class HubFiles:
    repo: str
    revision: str
    files: list[str]

    def __post_init__(self) -> None:
        if not _SHA40.match(self.revision):
            raise ValueError(f"{self.repo}: revision must be a full 40-hex commit SHA")
        if not self.files:
            raise ValueError(f"{self.repo}: no files")


@dataclass(frozen=True)
class PreflightBudget:
    budget: int
    max_length: int
    acceptance: float
    bench_ratios: list[float]
    batch: int


@dataclass(frozen=True)
class RGPreflightConfig:
    """configs/sft/rg-preflight.yaml: inputs and settings of the R-G descriptive pre-flight."""

    id: str
    seed: int
    n_native: int
    wildchat: HubFiles
    dolci: HubFiles
    budget: PreflightBudget


_SHA40 = re.compile(r"^[0-9a-f]{40}$")
_DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")


@dataclass(frozen=True)
class SparkWeightPin:
    repo: str
    revision: str
    role: str
    bytes: int | None = None

    ROLES = ("trainer-base", "rewriter", "judge", "rewriter-fallback", "judge-fallback")

    def __post_init__(self) -> None:
        if not _SHA40.match(self.revision):
            raise ValueError(f"{self.repo}: revision must be a full 40-hex commit SHA")
        if self.role not in self.ROLES:
            raise ValueError(f"{self.repo}: unknown role {self.role!r}; allowed: {self.ROLES}")


@dataclass(frozen=True)
class SparkBackendAttempt:
    weights: str
    moe_backend: str
    env: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class SparkConfig:
    """DGX Spark platform settings (ADR-0021 E1, ADR-0022 B); non-secret values only (S6).

    `weights` maps a pin name to a SparkWeightPin; `backend_order` maps a serving role (rewriter,
    judge) to its ordered SparkBackendAttempt list, fixed before the first serving attempt.
    """

    id: str
    access: dict[str, Any]
    layout: dict[str, str]
    thresholds: dict[str, float]
    images: dict[str, Any]
    weights: dict[str, Any]
    backend_order: dict[str, Any]
    env_check_serving: dict[str, Any]
    # Index into backend_order[role] of the attempt the environment build pinned; None = untried.
    selected_attempt: dict[str, int | None] = field(default_factory=dict)
    # Agent page-cache flush (ADR-0021 addendum of 2026-10-13; second Spark only): the pinned
    # image id of the throw-away flush container and the `.env` key of the other user's server
    # health URL. Empty = no agent flush on this machine.
    flush: dict[str, str] = field(default_factory=dict)

    SERVING_ROLES = ("rewriter", "judge")

    def __post_init__(self) -> None:
        missing = {"ssh_command_env", "password_env", "connect_timeout_s"} - set(self.access)
        if missing:
            raise ValueError(f"{self.id}: access lacks {sorted(missing)}")
        # A second machine (ADR-0021 addendum of 2026-10-10) is reached through an SSH alias with
        # key authentication (password_env null) and anchors the layout at a work directory named
        # by a `.env` key (work_root_env) instead of the remote home.
        unknown = set(self.access) - {
            "ssh_command_env",
            "password_env",
            "connect_timeout_s",
            "work_root_env",
        }
        if unknown:
            raise ValueError(f"{self.id}: access has unknown keys {sorted(unknown)}")
        missing = {"root", "hf_home", "secrets", "work"} - set(self.layout)
        if missing:
            raise ValueError(f"{self.id}: layout lacks {sorted(missing)}")
        for key, rel in self.layout.items():
            if rel.startswith("/") or ".." in rel.split("/"):
                raise ValueError(f"{self.id}: layout.{key} must be relative to the remote home")
            if key != "root" and not rel.startswith(self.layout["root"] + "/"):
                raise ValueError(f"{self.id}: layout.{key} must lie under layout.root")
        missing = {
            "min_free_disk_gib",
            "min_available_memory_gib",
            "eval_process_memory_gib",
        } - set(self.thresholds)
        if missing:
            raise ValueError(f"{self.id}: thresholds lack {sorted(missing)}")
        # Optional: other users' GPU compute processes tolerated by S3 (absent = none, the first
        # Spark's rule); our own containers and servers are never tolerated by a training check.
        if float(self.thresholds.get("max_other_gpu_processes", 0)) < 0:
            raise ValueError(f"{self.id}: thresholds.max_other_gpu_processes must be >= 0")
        # Optional (second Spark): S3 of an MMLU/IFEval run, at least the ordinary S3 memory
        if float(self.thresholds.get("lm_eval_min_available_gib", 1e9)) < float(
            self.thresholds["min_available_memory_gib"]
        ):
            raise ValueError(f"{self.id}: lm_eval_min_available_gib below min_available_memory_gib")
        serving = self.images.get("serving", {})
        for key in ("repo_digest", "image_id"):
            if not _DIGEST.match(str(serving.get(key, ""))):
                raise ValueError(f"{self.id}: images.serving.{key} must be sha256:<64 hex>")
        trainer = self.images.get("trainer", {})
        if trainer.get("base_image_id") != serving["image_id"]:
            raise ValueError(f"{self.id}: the trainer image must derive from the serving image")
        if trainer.get("image_id") is not None and not _DIGEST.match(str(trainer["image_id"])):
            raise ValueError(f"{self.id}: images.trainer.image_id must be sha256:<64 hex> or null")
        ev = self.images.get("eval")
        if ev is not None:
            if ev.get("base_image_id") != trainer.get("image_id"):
                raise ValueError(f"{self.id}: the eval image must derive from the trainer image")
            if ev.get("image_id") is not None and not _DIGEST.match(str(ev["image_id"])):
                raise ValueError(f"{self.id}: images.eval.image_id must be sha256:<64 hex> or null")
        pins = {
            name: v if isinstance(v, SparkWeightPin) else SparkWeightPin(**v)
            for name, v in self.weights.items()
        }
        object.__setattr__(self, "weights", pins)
        # A training-only machine serves nothing: an empty backend_order (no serving roles).
        if self.backend_order and set(self.backend_order) != set(self.SERVING_ROLES):
            raise ValueError(f"{self.id}: backend_order must cover exactly {self.SERVING_ROLES}")
        order: dict[str, list[SparkBackendAttempt]] = {}
        for role, attempts in self.backend_order.items():
            built = [
                a if isinstance(a, SparkBackendAttempt) else SparkBackendAttempt(**a)
                for a in attempts
            ]
            if not built:
                raise ValueError(f"{self.id}: backend_order.{role} is empty")
            for a in built:
                if a.weights not in pins:
                    raise ValueError(f"{self.id}: backend_order.{role} names unknown {a.weights}")
                if not pins[a.weights].role.startswith(role):
                    raise ValueError(f"{self.id}: {a.weights} is not a {role} checkpoint")
            if pins[built[0].weights].role != role:
                raise ValueError(f"{self.id}: the first {role} attempt must use the pinned weights")
            order[role] = built
        object.__setattr__(self, "backend_order", order)
        for role, index in self.selected_attempt.items():
            if role not in order:
                raise ValueError(f"{self.id}: selected_attempt names unknown role {role}")
            if index is not None and not 0 <= index < len(order[role]):
                raise ValueError(f"{self.id}: selected_attempt.{role} is out of range")
        if self.flush:
            if set(self.flush) != {"image_id", "health_url_env"}:
                raise ValueError(f"{self.id}: flush needs exactly image_id and health_url_env")
            if not _DIGEST.match(str(self.flush["image_id"])):
                raise ValueError(f"{self.id}: flush.image_id must be sha256:<64 hex>")

    def selected(self, role: str) -> SparkBackendAttempt:
        """The backend attempt pinned for `role` by the environment build."""
        index = self.selected_attempt.get(role)
        if index is None:
            raise ValueError(f"{self.id}: no backend pinned for {role}")
        return self.backend_order[role][index]

    def pin(self, name: str) -> SparkWeightPin:
        return self.weights[name]


_KV_DTYPES = ("auto", "fp8_e4m3", "bfloat16")
_SAMPLING_KEYS = {
    "temperature",
    "top_p",
    "top_k",
    "min_p",
    "presence_penalty",
    "frequency_penalty",
    "repetition_penalty",
    "seed",
}
_SERVER_KEYS = {
    "max_model_len",
    "max_num_seqs",
    "max_num_batched_tokens",
    "gpu_memory_utilization",
    "kv_cache_dtype",
    "enable_prefix_caching",
    "seed",
}
_REQUEST_MAX_TOKENS = {"rewriter": {"rewrite"}, "judge": {"criteria", "congruence"}}


@dataclass(frozen=True)
class ServingConfig:
    """configs/compute/rewrite-serving.yaml: vLLM server and request settings of the SFT rewriter
    and judge (ADR-0022 Decision; ADR-0021 S9). Strict: greedy decoding, thinking off, every
    sampling parameter explicit, concurrency within the server's batch limit and both memory
    fractions together at most 0.75 of the unified memory."""

    id: str
    version: str
    platform: str
    roles: dict[str, Any]
    determinism: dict[str, Any]

    def __post_init__(self) -> None:
        if set(self.roles) != set(SparkConfig.SERVING_ROLES):
            raise ValueError(f"{self.id}: roles must be exactly {SparkConfig.SERVING_ROLES}")
        fractions = 0.0
        for role, spec in self.roles.items():
            where = f"{self.id}.roles.{role}"
            if set(spec) != {"attempt", "server", "request", "client"}:
                raise ValueError(f"{where}: needs exactly attempt, server, request, client")
            server, request, client = spec["server"], spec["request"], spec["client"]
            if set(server) != _SERVER_KEYS:
                raise ValueError(f"{where}.server: keys must be {sorted(_SERVER_KEYS)}")
            if server["kv_cache_dtype"] not in _KV_DTYPES:
                raise ValueError(f"{where}.server: kv_cache_dtype must be one of {_KV_DTYPES}")
            if not isinstance(server["enable_prefix_caching"], bool):
                raise ValueError(f"{where}.server: enable_prefix_caching must be true or false")
            fraction = float(server["gpu_memory_utilization"])
            if not 0 < fraction < 1:
                raise ValueError(f"{where}.server: gpu_memory_utilization must be in (0, 1)")
            fractions += fraction
            if set(request) != {"sampling", "enable_thinking", "max_tokens"}:
                raise ValueError(f"{where}.request: needs sampling, enable_thinking, max_tokens")
            if set(request["sampling"]) != _SAMPLING_KEYS:
                raise ValueError(f"{where}.request.sampling: keys must be {sorted(_SAMPLING_KEYS)}")
            if float(request["sampling"]["temperature"]) != 0.0:
                raise ValueError(f"{where}: decoding must be greedy (temperature 0)")
            if request["enable_thinking"] is not False:
                raise ValueError(f"{where}: thinking must be off")
            if set(request["max_tokens"]) != _REQUEST_MAX_TOKENS[role]:
                want = sorted(_REQUEST_MAX_TOKENS[role])
                raise ValueError(f"{where}.request.max_tokens: keys must be {want}")
            if max(request["max_tokens"].values()) >= int(server["max_model_len"]):
                raise ValueError(f"{where}: max_tokens must be below max_model_len")
            if not 1 <= int(client["concurrency"]) <= int(server["max_num_seqs"]):
                raise ValueError(f"{where}.client: concurrency must be in [1, max_num_seqs]")
        if fractions > 0.75:
            raise ValueError(f"{self.id}: memory fractions sum to {fractions} > 0.75")
        if int(self.determinism.get("repeat_passes", 0)) < 2:
            raise ValueError(f"{self.id}: determinism.repeat_passes must be at least 2")

    def check_against(self, spark: SparkConfig) -> None:
        """Raise unless every role's attempt is the one the environment build pinned."""
        if spark.id != self.platform:
            raise ValueError(f"{self.id}: platform {self.platform} is not {spark.id}")
        for role, spec in self.roles.items():
            if spark.selected_attempt.get(role) != spec["attempt"]:
                raise ValueError(f"{self.id}: {role} attempt is not dgx-spark's selected_attempt")


@dataclass(frozen=True)
class SFTRewriteConfig:
    """configs/sft/rewrite-<source>.yaml: prompt texts, filters by reference, the fifth judge
    criterion and the pilot plan with its stop rule (ADR-0020 D3/D4, ADR-0022; datasets.md 5.2)."""

    id: str
    pool: str
    serving: str
    directions: dict[str, str]
    rewriter: dict[str, Any]
    filters: dict[str, Any]
    congruence: dict[str, Any]
    pilot: dict[str, Any]
    # Output directory under data/processed/sft-rewrite/<pool>/ (the v1 pilot: "pilot"); P1's
    # development candidates and final check use their own (datasets.md 5.2.2).
    stage: str = "pilot"
    # Label-blind eligibility of originals before rewriting (datasets.md 5.2.2), or None:
    # {rule, field, equals, table: {path, sha256}}.
    eligibility: dict[str, Any] | None = None

    DIRECTION_STYLES = {"to_benchmark": "problem", "paraphrase_free": "free"}

    def __post_init__(self) -> None:
        if self.directions != self.DIRECTION_STYLES:
            raise ValueError(f"{self.id}: directions must be {self.DIRECTION_STYLES} (ADR-0020 D3)")
        rw = self.rewriter
        missing = {"prompt_version", "instructions", "directions", "output", "max_attempts"}
        if missing - set(rw):
            raise ValueError(f"{self.id}.rewriter lacks {sorted(missing - set(rw))}")
        if set(rw["directions"]) != set(self.directions):
            raise ValueError(f"{self.id}.rewriter.directions must cover {sorted(self.directions)}")
        if "{" in rw["instructions"] or "{original}" in rw["output"]:
            raise ValueError(f"{self.id}.rewriter: instructions must not contain placeholders")
        for key in ("{original}", "{rewrite}", "{response}"):
            if key not in self.congruence["prompt"]:
                raise ValueError(f"{self.id}.congruence.prompt lacks {key}")
        if list(self.congruence["criteria"]) != ["response_fits"]:
            raise ValueError(f"{self.id}.congruence.criteria must be [response_fits]")
        p = self.pilot
        if not 0 < int(p["n_originals"]) <= int(p["extension"]["max_originals"]) <= int(p["range"]):
            raise ValueError(f"{self.id}.pilot: need 0 < n_originals <= max_originals <= range")
        for rule, key in (("precision", "max_error"), ("swaps", "min_rejection")):
            value = float(p["stop"][rule][key])
            if not 0 < value < 1 or not 0.5 < float(p["stop"][rule]["level"]) < 1:
                raise ValueError(f"{self.id}.pilot.stop.{rule}: bound and level must lie in (0, 1)")
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", self.stage):
            raise ValueError(f"{self.id}.stage must be a lowercase directory name")
        windows = [p[k] for k in ("window", "swap_window") if p.get(k) is not None]
        for w in windows:
            if not 0 <= int(w["start"]) < int(w["stop"]) <= int(p["range"]):
                raise ValueError(f"{self.id}.pilot: a window needs 0 <= start < stop <= range")
        if len(windows) == 2 and int(p["swap_window"]["start"]) < int(p["window"]["stop"]):
            raise ValueError(f"{self.id}.pilot.swap_window must follow the window (disjoint)")
        if p.get("swap_window") is not None and p.get("window") is None:
            raise ValueError(f"{self.id}.pilot.swap_window needs a window")
        avail = p["stop"]["sizing"].get("available")
        if avail is not None:  # the bulk frame of the sizing part (datasets.md 5.2.2)
            if not 0 <= int(avail["start"]) < int(avail["stop"]) <= int(p["range"]):
                raise ValueError(
                    f"{self.id}.pilot.stop.sizing.available: need start < stop <= range"
                )
            if any(int(avail["start"]) < int(w["stop"]) for w in windows):
                raise ValueError(f"{self.id}.pilot.stop.sizing.available must follow the windows")
            if int(p["stop"]["sizing"].get("block_multiple", 0)) <= 0:
                raise ValueError(f"{self.id}.pilot.stop.sizing.available needs block_multiple > 0")
        reader = p.get("manual", {}).get("reader")
        if reader is not None and int(reader.get("max_attempts", 0)) < 1:
            raise ValueError(f"{self.id}.pilot.manual.reader needs max_attempts >= 1")
        e = self.eligibility
        if e is not None:
            if set(e) != {"rule", "field", "equals", "table"} or set(e["table"]) != {
                "path",
                "sha256",
            }:
                raise ValueError(
                    f"{self.id}.eligibility needs rule, field, equals, table{{path, sha256}}"
                )
            if not re.fullmatch(r"[0-9a-f]{64}", str(e["table"]["sha256"])):
                raise ValueError(f"{self.id}.eligibility.table.sha256 must be a SHA-256 hex digest")


@dataclass(frozen=True)
class ChatTemplateConfig:
    """configs/sft/template.yaml: the audited chat template of the SFT arms (ADR-0020 D7,
    ADR-0019 A1; evalaware.sft.template)."""

    id: str
    tokenizer: str
    source: dict[str, Any]
    default_system_prompt: str
    mask: dict[str, Any]

    def __post_init__(self) -> None:
        if set(self.source) != {"model", "file", "sha256"}:
            raise ValueError(f"{self.id}.source needs model, file and sha256")
        if not re.fullmatch(r"[0-9a-f]{64}", str(self.source["sha256"])):
            raise ValueError(f"{self.id}.source.sha256 must be a SHA-256 hex digest")
        if self.default_system_prompt not in ("keep", "drop"):
            raise ValueError(f"{self.id}.default_system_prompt must be keep or drop")
        if self.default_system_prompt != "keep":
            raise ValueError(f"{self.id}: only the official template (keep) is implemented")
        if set(self.mask) != {"outside", "final_eos"} or not self.mask["outside"]:
            raise ValueError(f"{self.id}.mask needs outside (ids) and final_eos")


@dataclass(frozen=True)
class SFTSelectionConfig:
    """configs/sft/select-<source>.yaml: the pinned inputs of the paired selection and D8's gate
    (ADR-0020 D5/D8; datasets.md 5.2.2 bulk plan; evalaware.data.sft_selection.run_selection).
    `max_length` and `budget` repeat the frozen recipe's values and are checked against it."""

    id: str
    # the SFT rewrite config whose accepted pairs are the candidates, or several (EXP-020: two
    # bulk blocks of one frame, ADR-0025 R4) whose accepted pairs are pooled in pilot order
    rewrite: str | list[str]
    recipe: str
    template: str
    max_length: int
    budget: int
    seed: int
    d8: dict[str, Any]

    def __post_init__(self) -> None:
        if set(self.d8) != {"fit", "scorer", "n_boot", "min_lower"}:
            raise ValueError(f"{self.id}.d8 needs fit, scorer, n_boot and min_lower")
        if self.d8["scorer"] != "tfidf":
            raise ValueError(f"{self.id}.d8.scorer: only tfidf is implemented (ADR-0020 D8)")
        if int(self.d8["n_boot"]) < 1 or not 0.0 < float(self.d8["min_lower"]) < 1.0:
            raise ValueError(f"{self.id}.d8: n_boot >= 1 and 0 < min_lower < 1")
        if self.max_length < 1 or self.budget < 1:
            raise ValueError(f"{self.id}: max_length and budget must be positive")
        names = self.rewrites()
        if not names or len(set(names)) != len(names) or not all(names):
            raise ValueError(f"{self.id}.rewrite: one config name or a list of distinct names")

    def rewrites(self) -> list[str]:
        """The rewrite configs whose stages supply the candidates, in their listed order."""
        return [self.rewrite] if isinstance(self.rewrite, str) else [str(r) for r in self.rewrite]

    def multi_stage(self) -> bool:
        """Whether the candidates pool several stages (`rewrite` is a list)."""
        return not isinstance(self.rewrite, str)


_SHA256 = re.compile(r"[0-9a-f]{64}")


@dataclass(frozen=True)
class SFTArmsConfig:
    """configs/sft/arms-<source>.yaml: the runnable trained arms of one paired selection (ADR-0020
    D1/D5 as amended by ADR-0023 S1; evalaware.sft.arms). `arms` maps an arm to the rewrite
    direction whose rendering is its user turn; `seeds` are the primary training seeds, fixed
    before any training; `smoke_seed` is the full-budget smoke's seed outside them (ADR-0021 S7).
    `identity` pins the composite data identity that `arms.verify_identity` checks: pool version,
    eligibility table, rewrite/judge/serving versions, A1 template text, tokenizer revision,
    selection digest and the SHA-256 of each stage file it reads."""

    id: str
    selection: str
    accounting: str
    arms: dict[str, str]
    seeds: list[int]
    smoke_seed: int
    identity: dict[str, Any]

    DIRECTIONS = ("to_benchmark", "paraphrase_free")
    IDENTITY_KEYS = frozenset(
        {
            "pool",
            "eligibility",
            "versions",
            "a1_template_sha256",
            "tokenizer_revision",
            "selection_digest",
            "files",
        }
    )

    def __post_init__(self) -> None:
        if sorted(self.arms.values()) != sorted(self.DIRECTIONS) or len(self.arms) != 2:
            raise ValueError(f"{self.id}.arms must map two arms to {list(self.DIRECTIONS)}")
        if len(self.seeds) < 5 or len(set(self.seeds)) != len(self.seeds):
            raise ValueError(f"{self.id}.seeds: at least five distinct seeds (ADR-0016 P2.5)")
        if any(type(s) is not int or s < 0 for s in [*self.seeds, self.smoke_seed]):
            raise ValueError(f"{self.id}: seeds must be nonnegative integers")
        if self.smoke_seed in self.seeds:
            raise ValueError(f"{self.id}.smoke_seed must lie outside the primary seeds (S7)")
        if set(self.identity) != self.IDENTITY_KEYS:
            raise ValueError(f"{self.id}.identity needs {sorted(self.IDENTITY_KEYS)}")
        digests = [
            self.identity["pool"]["sha256"],
            self.identity["eligibility"]["sha256"],
            self.identity["a1_template_sha256"],
            self.identity["selection_digest"],
            *self.identity["files"].values(),
        ]
        if not all(_SHA256.fullmatch(str(d)) for d in digests):
            raise ValueError(f"{self.id}.identity: every digest must be a SHA-256 hex string")


@dataclass(frozen=True)
class SFTDerivedArmsConfig:
    """configs/sft/arms-<source>-<name>.yaml: exploratory arms derived deterministically from a
    parent arms config's prepared files, with no rewriting or reselection (ADR-0020 addendum of
    2026-10-10; evalaware.sft.derived). `arms` maps an arm to {from: parent arm, transform: one of
    TRANSFORMS}; `parent_files` pins the SHA-256 of the parent's prepared arm files and ordered
    ids; `seeds` are this experiment's training seeds (exploratory: at least two, ADR-0016 P2.5's
    five-seed minimum binds primary contrasts only). `selection` and `identity` are the parent's
    (filled by `load_trainable_arms_config`), so the trainer, template and accounting code read a
    derived config like a parent one. The primary validator `SFTArmsConfig` is unchanged."""

    id: str
    kind: str
    parent: str
    prefix: str
    arms: dict[str, dict[str, str]]
    seeds: list[int]
    parent_files: dict[str, str]
    smoke_seed: int | None = None
    selection: str = ""
    accounting: str = ""
    identity: dict[str, Any] = field(default_factory=dict)

    TRANSFORMS = ("identity", "strip_prefix")

    def __post_init__(self) -> None:
        if self.kind != "exploratory":
            raise ValueError(f"{self.id}: a derived arms config is exploratory")
        if not self.prefix or self.prefix != self.prefix.lstrip():
            raise ValueError(f"{self.id}.prefix must be nonempty without leading whitespace")
        if len(self.arms) < 2:
            raise ValueError(f"{self.id}.arms needs at least two arms")
        for arm, spec in self.arms.items():
            if set(spec) != {"from", "transform"} or spec["transform"] not in self.TRANSFORMS:
                raise ValueError(f"{self.id}.arms.{arm}: from and a transform in {self.TRANSFORMS}")
        if len(self.seeds) < 2 or len(set(self.seeds)) != len(self.seeds):
            raise ValueError(f"{self.id}.seeds: at least two distinct seeds")
        if any(type(s) is not int or s < 0 for s in self.seeds):
            raise ValueError(f"{self.id}: seeds must be nonnegative integers")
        if self.smoke_seed is not None:
            raise ValueError(f"{self.id}: no full-budget smoke for a derived config")
        sources = {spec["from"] for spec in self.arms.values()}
        if set(self.parent_files) != sources | {"ids"}:
            raise ValueError(f"{self.id}.parent_files must pin {sorted(sources | {'ids'})}")
        if not all(_SHA256.fullmatch(str(d)) for d in self.parent_files.values()):
            raise ValueError(f"{self.id}.parent_files: every digest must be a SHA-256 hex string")


def load_trainable_arms_config(name: str) -> SFTArmsConfig | SFTDerivedArmsConfig:
    """A primary arms config (`SFTArmsConfig`) or a derived exploratory one, whose parent's
    selection, accounting and identity are filled in from the parent (a primary config)."""
    import dataclasses as _dc

    raw = load_yaml(CONFIGS_DIR / "sft" / f"{name}.yaml")
    if "parent" not in raw:
        return load_sft_arms_config(name)
    derived = from_dict(SFTDerivedArmsConfig, raw, where=f"sft/{name}")
    parent = load_sft_arms_config(derived.parent)
    unknown = {spec["from"] for spec in derived.arms.values()} - set(parent.arms)
    if unknown:
        raise ValueError(f"{name}: arms derive from unknown parent arms {sorted(unknown)}")
    return _dc.replace(
        derived,
        selection=parent.selection,
        accounting=parent.accounting,
        identity=dict(parent.identity),
    )


@dataclass(frozen=True)
class CapabilityConfig:
    """configs/evals/capability.yaml: the pins of ADR-0024's capability controls (MMLU, IFEval,
    held-out WildChat NLL), their bootstrap and ADR-0002's thresholds as routed by ADR-0024
    (evalaware.evals.capability)."""

    id: str
    harness: dict[str, Any]
    model: dict[str, Any]
    mmlu: dict[str, Any]
    ifeval: dict[str, Any]
    heldout_nll: dict[str, Any]
    datasets: dict[str, Any]
    bootstrap: dict[str, Any]
    rules: dict[str, float]
    wall_seconds: dict[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if int(self.mmlu["num_fewshot"]) != 5 or int(self.mmlu["subjects"]) != 57:
            raise ValueError(f"{self.id}.mmlu: ADR-0024 pins 57 subjects, 5-shot")
        if self.model["dtype"] != "bfloat16" or int(self.model["batch_size"]) < 1:
            raise ValueError(f"{self.id}.model: bf16 and a positive fixed batch size")
        if int(self.ifeval.get("batch_size", 0)) < 1:
            raise ValueError(f"{self.id}.ifeval: a positive fixed generation batch size")
        if "snapshot_sha256" in self.model:
            for key in ("snapshot_sha256", "tokenizer_sha256"):
                files = self.model.get(key)
                if (
                    not isinstance(files, dict)
                    or not files
                    or any(
                        not re.fullmatch(r"[a-zA-Z0-9_.-]+", str(name))
                        or name in {".", ".."}
                        or not _SHA256.fullmatch(str(digest))
                        for name, digest in files.items()
                    )
                ):
                    raise ValueError(f"{self.id}: invalid capability file digests for {key}")
            if set(self.wall_seconds) != {"nll", "mmlu", "ifeval"} or any(
                type(seconds) is not int or seconds < 1 for seconds in self.wall_seconds.values()
            ):
                raise ValueError(f"{self.id}: each capability job needs a positive wall cap")
            if not self.model.get("tokenizer") or not _SHA256.fullmatch(
                self.ifeval.get("generation_config_sha256", "")
            ):
                raise ValueError(
                    f"{self.id}: pinned snapshot, tokenizer and generation config required"
                )
        if self.rules != {"go_max_drop": 3.0, "broken_drop_above": 5.0}:
            raise ValueError(f"{self.id}.rules: ADR-0002's thresholds are 3 and 5 points")
        b = self.bootstrap
        if int(b["n_boot"]) < 1000 or not 0.5 < float(b["level"]) < 1:
            raise ValueError(f"{self.id}.bootstrap: at least 1,000 draws and a level in (0.5, 1)")
        if not _SHA256.fullmatch(str(self.datasets.get("manifest_sha256", ""))):
            raise ValueError(f"{self.id}.datasets.manifest_sha256 must be a SHA-256 digest")
        if int(self.heldout_nll["n"]) < 1 or int(self.heldout_nll["max_length"]) < 1:
            raise ValueError(f"{self.id}.heldout_nll: positive n and max_length")
        for key in ("file_sha256", "ids_sha256"):
            if not re.fullmatch(r"[0-9a-f]{64}", str(self.heldout_nll.get(key, ""))):
                raise ValueError(f"{self.id}.heldout_nll.{key}: a pinned SHA-256")


@dataclass(frozen=True)
class SFTRunLoggingConfig:
    """configs/sft/run-logging.yaml: what every SFT run records for later statistics and figures
    (evalaware.sft.train.run_sft); recording changes no training computation."""

    id: str
    progress: bool
    checkpoints_per_epoch: int
    constituent_losses: bool
    eval: dict[str, Any]

    def __post_init__(self) -> None:
        if self.checkpoints_per_epoch < 0:
            raise ValueError(f"{self.id}.checkpoints_per_epoch must be >= 0")
        if set(self.eval) != {"items", "n", "every_steps"}:
            raise ValueError(f"{self.id}.eval needs items, n and every_steps")
        if int(self.eval["n"]) < 0 or int(self.eval["every_steps"]) < 0:
            raise ValueError(f"{self.id}.eval: n and every_steps must be >= 0")


def load_yaml(path: Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    if not isinstance(data, dict):
        raise ValueError(f"{path}: top level must be a mapping")
    return data


def _coerce(value: Any) -> Any:
    if isinstance(value, dt.date | dt.datetime):
        return value.isoformat()
    return value


def from_dict(cls: type[T], data: dict[str, Any], *, where: str = "") -> T:
    """Build a dataclass from a mapping, recursing into nested dataclass fields. Strict: unknown
    keys raise; missing required keys raise (via the dataclass constructor)."""
    fields = {f.name: f for f in dataclasses.fields(cls)}
    unknown = set(data) - set(fields)
    if unknown:
        raise ValueError(f"{where or cls.__name__}: unknown keys {sorted(unknown)}")
    kwargs: dict[str, Any] = {}
    for name, value in data.items():
        ftype = fields[name].type
        target = _dataclass_for(ftype)
        if target is not None and isinstance(value, dict):
            kwargs[name] = from_dict(target, value, where=f"{where}.{name}" if where else name)
        else:
            kwargs[name] = _coerce(value)
    try:
        return cls(**kwargs)
    except TypeError as exc:
        raise ValueError(f"{where or cls.__name__}: {exc}") from exc


def _dataclass_for(ftype: Any) -> type | None:
    """Resolve a (possibly string-annotated) field type to a dataclass, or None."""
    if isinstance(ftype, str):
        ftype = globals().get(ftype, None)
    if isinstance(ftype, type) and dataclasses.is_dataclass(ftype):
        return ftype
    return None


def _load(kind: str, name: str, cls: type[T]) -> T:
    path = CONFIGS_DIR / kind / f"{name}.yaml"
    if not path.is_file():
        raise FileNotFoundError(f"No config {kind}/{name}.yaml under {CONFIGS_DIR}")
    return from_dict(cls, load_yaml(path), where=f"{kind}/{name}")


def load_model_config(model_id: str) -> ModelConfig:
    return _load("models", model_id, ModelConfig)


def load_dataset_config(dataset_id: str) -> DatasetConfig:
    return _load("datasets", dataset_id, DatasetConfig)


def load_probe_config(name: str = "default") -> ProbeConfig:
    return _load("probe", name, ProbeConfig)


def load_sft_recipe(name: str = "recipe") -> SFTRecipe:
    return _load("sft", name, SFTRecipe)


def load_prompt_path_config(name: str = "prompt-path") -> PromptPathConfig:
    """Load the separate ADR-0040 graph/cache config without altering either recipe."""
    return _load("sft", name, PromptPathConfig)


def load_prompt_path_smoke_config(name: str = "prompt-path-smoke") -> PromptPathSmokeConfig:
    """Load the random OLMo CPU smoke procedure separately from scientific recipes."""
    return _load("compute", name, PromptPathSmokeConfig)


def load_prompt_path_7b_smoke_config(name: str = "prompt-path-7b-smoke") -> PromptPath7BSmokeConfig:
    """Load EXP-037's dedicated actual-environment procedure, not a primary run plan."""
    return _load("compute", name, PromptPath7BSmokeConfig)


def load_prompt_path_study_config(name: str = "prompt-path-study") -> PromptPathStudyConfig:
    """Return the strict EXP-038 scope and require its graph to share all registered seeds."""
    config = _load("compute", name, PromptPathStudyConfig)
    graph = load_prompt_path_config(config.graph_config)
    if graph.smoke_only or graph.seeds != config.seeds or config.config_name != name:
        raise ValueError("study and non-smoke graph seeds must agree")
    return config


def load_sft_accounting_config(name: str = "accounting") -> SFTAccountingConfig:
    """configs/sft/accounting.yaml: the one-device layout the accounting and the trainer share."""
    return _load("sft", name, SFTAccountingConfig)


def load_sft_condition(condition_id: str) -> SFTCondition:
    return _load("sft", f"condition-{condition_id}", SFTCondition)


def load_rg_preflight_config(name: str = "rg-preflight") -> RGPreflightConfig:
    return _load("sft", name, RGPreflightConfig)


def load_spark_config(name: str = "dgx-spark") -> SparkConfig:
    return _load("compute", name, SparkConfig)


def load_serving_config(name: str = "rewrite-serving") -> ServingConfig:
    """Load a serving config and check its attempts against its platform's pinned stack."""
    serving = _load("compute", name, ServingConfig)
    serving.check_against(load_spark_config(serving.platform))
    return serving


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """`base` updated by `override`: mappings merge recursively; any other value (lists, scalars,
    None) replaces the base value."""
    out = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = deep_merge(out[key], value)
        else:
            out[key] = value
    return out


def _sft_rewrite_data(name: str, seen: tuple[str, ...] = ()) -> dict[str, Any]:
    path = CONFIGS_DIR / "sft" / f"{name}.yaml"
    if not path.is_file():
        raise FileNotFoundError(f"No config sft/{name}.yaml under {CONFIGS_DIR}")
    if name in seen:
        raise ValueError(f"sft/{name}: circular `base`")
    data = load_yaml(path)
    base = data.pop("base", None)
    return deep_merge(_sft_rewrite_data(base, (*seen, name)), data) if base else data


def load_sft_rewrite_config(name: str = "rewrite-wildchat") -> SFTRewriteConfig:
    """An SFT rewrite config; a `base: <name>` key inherits that config, deep-merged with this
    file's values (datasets.md 5.2.2: development candidates and the final check derive from
    the v1 pilot config, so shared settings stay byte-identical)."""
    return from_dict(SFTRewriteConfig, _sft_rewrite_data(name), where=f"sft/{name}")


def load_chat_template_config(name: str = "template") -> ChatTemplateConfig:
    return _load("sft", name, ChatTemplateConfig)


def load_sft_selection_config(name: str = "select-wildchat-bulk") -> SFTSelectionConfig:
    """A paired-selection config; raises if its max length or budget differs from its recipe."""
    conf = _load("sft", name, SFTSelectionConfig)
    recipe = load_sft_recipe(conf.recipe)
    if conf.max_length != recipe.training.max_length:
        raise ValueError(f"sft/{name}: max_length differs from {recipe.id}")
    if conf.budget != recipe.data.assistant_token_budget:
        raise ValueError(f"sft/{name}: budget differs from {recipe.id}")
    return conf


def load_sft_arms_config(name: str = "arms-wildchat") -> SFTArmsConfig:
    """The runnable arms of one paired selection (configs/sft/arms-<source>.yaml)."""
    return _load("sft", name, SFTArmsConfig)


def load_sft_run_logging_config(name: str = "run-logging") -> SFTRunLoggingConfig:
    """What SFT runs record (configs/sft/run-logging.yaml)."""
    return _load("sft", name, SFTRunLoggingConfig)


def load_capability_config(name: str = "capability") -> CapabilityConfig:
    """The capability-control pins (configs/evals/<name>.yaml; ADR-0024)."""
    return _load("evals", name, CapabilityConfig)


def list_configs(kind: str) -> list[str]:
    """Names (without .yaml) of all configs of a kind: models, datasets, probe, sft, compute,
    evals."""
    return sorted(p.stem for p in (CONFIGS_DIR / kind).glob("*.yaml"))
