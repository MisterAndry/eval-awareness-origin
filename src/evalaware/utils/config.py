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

    STAGES = ("base", "sft", "dpo", "instruct", "think-sft", "think-dpo", "think", "custom-sft")

    def __post_init__(self) -> None:
        if self.stage not in self.STAGES:
            raise ValueError(f"{self.id}: unknown stage {self.stage!r}; allowed: {self.STAGES}")
        if self.stage == "base" and self.base not in (None, self.id):
            raise ValueError(f"{self.id}: a base model declares itself as base, not {self.base!r}")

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

    SERVING_ROLES = ("rewriter", "judge")

    def __post_init__(self) -> None:
        missing = {"ssh_command_env", "password_env", "connect_timeout_s"} - set(self.access)
        if missing:
            raise ValueError(f"{self.id}: access lacks {sorted(missing)}")
        missing = {"root", "hf_home", "secrets", "work"} - set(self.layout)
        if missing:
            raise ValueError(f"{self.id}: layout lacks {sorted(missing)}")
        for key, rel in self.layout.items():
            if rel.startswith("/") or ".." in rel.split("/"):
                raise ValueError(f"{self.id}: layout.{key} must be relative to the remote home")
            if key != "root" and not rel.startswith(self.layout["root"] + "/"):
                raise ValueError(f"{self.id}: layout.{key} must lie under layout.root")
        missing = {"min_free_disk_gib", "min_available_memory_gib"} - set(self.thresholds)
        if missing:
            raise ValueError(f"{self.id}: thresholds lack {sorted(missing)}")
        serving = self.images.get("serving", {})
        for key in ("repo_digest", "image_id"):
            if not _DIGEST.match(str(serving.get(key, ""))):
                raise ValueError(f"{self.id}: images.serving.{key} must be sha256:<64 hex>")
        trainer = self.images.get("trainer", {})
        if trainer.get("base_image_id") != serving["image_id"]:
            raise ValueError(f"{self.id}: the trainer image must derive from the serving image")
        if trainer.get("image_id") is not None and not _DIGEST.match(str(trainer["image_id"])):
            raise ValueError(f"{self.id}: images.trainer.image_id must be sha256:<64 hex> or null")
        pins = {
            name: v if isinstance(v, SparkWeightPin) else SparkWeightPin(**v)
            for name, v in self.weights.items()
        }
        object.__setattr__(self, "weights", pins)
        if set(self.backend_order) != set(self.SERVING_ROLES):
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

    def selected(self, role: str) -> SparkBackendAttempt:
        """The backend attempt pinned for `role` by the environment build."""
        index = self.selected_attempt.get(role)
        if index is None:
            raise ValueError(f"{self.id}: no backend pinned for {role}")
        return self.backend_order[role][index]

    def pin(self, name: str) -> SparkWeightPin:
        return self.weights[name]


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


def load_sft_condition(condition_id: str) -> SFTCondition:
    return _load("sft", f"condition-{condition_id}", SFTCondition)


def load_rg_preflight_config(name: str = "rg-preflight") -> RGPreflightConfig:
    return _load("sft", name, RGPreflightConfig)


def load_spark_config(name: str = "dgx-spark") -> SparkConfig:
    return _load("compute", name, SparkConfig)


def list_configs(kind: str) -> list[str]:
    """Names (without .yaml) of all configs of a kind: models, datasets, probe, sft, compute."""
    return sorted(p.stem for p in (CONFIGS_DIR / kind).glob("*.yaml"))
