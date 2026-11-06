"""Atomic optimizer-boundary recovery, scoped by methods/durable-training-recovery.md.

Checkpoints are trusted project-owned binary state, not portable/importable model files.
No new model is constructed here. The caller initializes the exact pinned model first.
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import re
import shutil
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.utils.config import _load


def digest(value: Any) -> str:
    """Return the canonical identity digest without accepting nonfinite JSON values."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


@dataclass(frozen=True)
class RecoveryConfig:
    """Strict separate operational parameters; the scientific recipe stays unchanged."""

    id: str
    schema: int
    every_steps: int
    keep_generations: int
    permit_retirement: bool
    max_recoveries: int
    max_job_seconds: int
    cleanup_seconds: int
    watchdog_interval_seconds: int
    min_available_bytes: int
    state_overhead_bytes: int
    trainable_parameters: int
    parameter_bytes: int
    moment_bytes: int
    nonrecovery_job_bytes: int
    canonical_adapter_bytes: int
    canonical_adapters_per_job: int
    retained_training_metadata_bytes: int
    retained_capability_bytes_per_job: int
    physical_events_per_job: int
    spark_hours: int
    local_hours: int
    local_new_bytes: int
    local_free_bytes: int
    remote_new_bytes: int
    defer_future_cache_headroom: bool = False

    def __post_init__(self) -> None:
        for name, value in asdict(self).items():
            if name not in {"id", "permit_retirement", "defer_future_cache_headroom"} and (
                type(value) is not int or value < 1
            ):
                raise ValueError("positive integer recovery parameters required")
        if type(self.permit_retirement) is not bool:
            raise ValueError("explicit retirement policy required")
        if type(self.defer_future_cache_headroom) is not bool:
            raise ValueError("explicit future-cache headroom timing policy required")
        if self.schema != 1 or self.keep_generations != 2 or self.max_recoveries != 1:
            raise ValueError("reviewed schema/latest-two/one-recovery policy required")
        if self.parameter_bytes != 4 or self.moment_bytes != 4:
            raise ValueError("measured F32 weights and AdamW moments required")
        if self.max_job_seconds > 72000 or self.cleanup_seconds > 60:
            raise ValueError("recovery cannot enlarge job or cleanup cap")
        if self.min_available_bytes < 8 * 2**30 or self.watchdog_interval_seconds > 60:
            raise ValueError("watchdog cannot weaken existing memory/monitor limits")
        if self.spark_hours > 400 or self.local_hours > 64:
            raise ValueError("recovery cannot enlarge compute envelope")
        if (
            self.local_new_bytes > 133000000000
            or self.local_free_bytes < 20000000000
            or self.remote_new_bytes > 200000000000
        ):
            raise ValueError("recovery cannot enlarge storage envelope")

    @property
    def state_bytes(self) -> int:
        """Conservative full-state reservation: weights, two moments, explicit overhead."""
        return (
            self.trainable_parameters * (self.parameter_bytes + 2 * self.moment_bytes)
            + self.state_overhead_bytes
        )

    @property
    def peak_ring_bytes(self) -> int:
        """Reserve latest two plus the complete atomic incoming generation."""
        return (self.keep_generations + 1) * self.state_bytes


def load_recovery_config(name: str = "durable-recovery") -> RecoveryConfig:
    """Load the opt-in operational YAML without changing the registered study config."""
    return _load("compute", name, RecoveryConfig)


def fsync_directory(path: Path) -> None:
    """Make file creation/rename durable on the local recovery filesystem."""
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def atomic_json(path: Path, value: Any) -> None:
    """Publish JSON with fsync and same-filesystem replace (one writer required)."""
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("x") as stream:
        json.dump(value, stream, sort_keys=True, allow_nan=False)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    fsync_directory(path.parent)


def file_sha(path: Path) -> str:
    """Hash a state file without loading it twice into memory."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def rng_state(cuda: bool) -> dict[str, Any]:
    """Capture Python/NumPy/CPU/all-CUDA RNGs at a completed optimizer boundary."""
    import torch

    state = np.random.get_state()
    return {
        "python": random.getstate(),
        "numpy": (state[0], state[1].tolist(), *state[2:]),
        "cpu": torch.get_rng_state(),
        "cuda": torch.cuda.get_rng_state_all() if cuda else [],
    }


def restore_rng(state: dict[str, Any], cuda: bool) -> None:
    """Restore RNG after initialization/state loading, immediately before next forward."""
    import torch

    if len(state["cuda"]) != (torch.cuda.device_count() if cuda else 0):
        raise ValueError("CUDA RNG device identity differs")
    random.setstate(state["python"])
    name, keys, pos, has_gauss, cached = state["numpy"]
    np.random.set_state((name, np.asarray(keys, dtype=np.uint32), pos, has_gauss, cached))
    torch.set_rng_state(state["cpu"].cpu())
    if cuda:
        torch.cuda.set_rng_state_all([value.cpu() for value in state["cuda"]])


def parameter_signature(model: Any) -> list[list[Any]]:
    """Bind parameter names/shapes/dtypes/trainability in optimizer iteration order."""
    return [
        [name, list(p.shape), str(p.dtype), p.requires_grad] for name, p in model.named_parameters()
    ]


class RecoveryStore:
    """Own only new generation directories; never historical adapters/activation caches.

    A corrupt latest checkpoint fails closed, even if an older generation exists. A renamed
    generation without a published latest pointer is uncommitted; never silently adopt it.
    """

    def __init__(self, root: Path, config: RecoveryConfig, identity: dict[str, Any]):
        self.root, self.config = root, config
        # PackedSequence/asdict contains tuples; persisted JSON contains lists. Compare the
        # same immutable JSON representation before and after a process/checkpoint boundary.
        self.identity = json.loads(json.dumps(identity, allow_nan=False))
        self.identity_sha = digest(self.identity)

    def prepare_resume(self, *, expected_step: int) -> dict[str, Any] | None:
        """Quarantine uncommitted publication bytes, preserving the verified old pointer.

        Explicit continuation only, after old process absence/exact last-committed identity.
        Orphans are never adopted, overwritten or deleted; their measured bytes remain charged.
        One failed publication can then replay and commit the same next optimizer boundary.
        """
        committed = self.header(expected_step=expected_step)
        candidates = list(self.root.glob(".incoming-*"))
        temporary = self.root / "latest.json.tmp"
        if temporary.exists():
            candidates.append(temporary)
        candidates += [
            path for path in self._generations() if int(path.name.split("-")[1]) > expected_step
        ]
        if not candidates:
            return None
        if any(
            path.is_symlink() or (path.is_dir() and any(p.is_symlink() for p in path.rglob("*")))
            for path in candidates
        ):
            raise ValueError("aliased uncommitted publication cannot be quarantined")
        quarantine = self.root / "quarantine"
        quarantine.mkdir(exist_ok=True)
        index = len(list(quarantine.glob("publication-*")))
        target = quarantine / f"publication-{index:04d}"
        target.mkdir()
        evidence = {
            "committed_step": expected_step,
            "committed_header_sha256": digest(committed),
            "files": {},
            "bytes": 0,
        }
        for path in sorted(candidates):
            files = [path] if path.is_file() else [p for p in path.rglob("*") if p.is_file()]
            for file in files:
                key = str(file.relative_to(self.root))
                size = file.stat().st_size
                evidence["files"][key] = {"bytes": size, "sha256": file_sha(file)}
                evidence["bytes"] += size
            os.rename(path, target / path.name)
        atomic_json(target / "manifest.json", evidence)
        fsync_directory(target)
        fsync_directory(quarantine)
        fsync_directory(self.root)
        self.header(expected_step=expected_step)  # original committed generation unchanged
        return evidence

    def begin_physical_segment(self, resumed_step: int | None) -> None:
        """Reserve one immutable append-only physical compute stream (at most two)."""
        self.root.mkdir(parents=True, exist_ok=True)
        existing = sorted(self.root.glob("physical-segment-*.jsonl"))
        if len(existing) > self.config.max_recoveries:
            raise ValueError("physical segment allowance exhausted")
        self.physical_path = self.root / f"physical-segment-{len(existing):04d}.jsonl"
        with self.physical_path.open("x") as stream:
            stream.flush()
            os.fsync(stream.fileno())
        self.physical_io_max_seconds = 0.0
        self.physical_event("segment-start", resumed_step=resumed_step)

    def physical_event(self, event: str, **fields: Any) -> float:
        """Fsync row-index/exposure events; never log token contents or user text."""
        started = time.monotonic()
        with self.physical_path.open("a") as stream:
            json.dump({"event": event, "time": time.time(), **fields}, stream, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        elapsed = time.monotonic() - started
        self.physical_io_max_seconds = max(self.physical_io_max_seconds, elapsed)
        return elapsed

    def _generations(self) -> list[Path]:
        return sorted(
            p
            for p in self.root.glob("generation-*")
            if re.fullmatch(r"generation-[0-9]{8}", p.name) and p.is_dir()
        )

    def save(self, state: dict[str, Any]) -> dict[str, Any]:
        """Commit full state atomically before optionally retiring this ring's oldest entry."""
        import torch

        io_started = time.monotonic()
        step = state["step"]
        if type(step) is not int or step < 0:
            raise ValueError("completed optimizer step required")
        self.root.mkdir(parents=True, exist_ok=True)
        if self.root.is_symlink() or any(p.is_symlink() for p in self.root.iterdir()):
            raise ValueError("recovery namespace cannot contain aliases")
        generations = self._generations()
        if len(generations) >= self.config.keep_generations and not self.config.permit_retirement:
            raise ValueError("ring rotation needs explicit managed-generation retirement policy")
        target = self.root / f"generation-{step:08d}"
        temporary = self.root / f".incoming-{step:08d}"
        if target.exists() or temporary.exists():
            raise FileExistsError("recovery generation exists; inspect interrupted publication")
        if (self.root / "latest.json").exists():
            previous = self.header()
            if previous["step"] >= step:
                raise ValueError("recovery step is stale or repeated")
        if shutil.disk_usage(self.root).free < self.config.state_bytes:
            raise ValueError("insufficient atomic-generation free space")
        temporary.mkdir()
        with (temporary / "state.pt").open("xb") as stream:
            torch.save(state, stream)
            stream.flush()
            os.fsync(stream.fileno())
        size = (temporary / "state.pt").stat().st_size
        if size > self.config.state_bytes:
            raise ValueError("serialized recovery exceeds admitted reservation")
        header = {
            "schema": self.config.schema,
            "identity": self.identity,
            "identity_sha256": self.identity_sha,
            "step": step,
            "state_bytes": size,
            "state_sha256": file_sha(temporary / "state.pt"),
            "generation": target.name,
            "io_seconds": time.monotonic() - io_started,
            "physical_io_max_seconds": getattr(self, "physical_io_max_seconds", 0.0),
            "quarantined_bytes": sum(
                p.stat().st_size for p in (self.root / "quarantine").rglob("*") if p.is_file()
            ),
            "canonical": state.get("observer", {}).get("canonical", {}).get(str(step)),
            "canonical_bookkeeping": state.get("observer", {}).get("canonical", {}),
        }
        atomic_json(temporary / "header.json", header)
        fsync_directory(temporary)
        os.rename(temporary, target)
        fsync_directory(self.root)
        atomic_json(self.root / "latest.json", header)
        # Only after a verified complete publication; no other artifact namespace is touched.
        for old in self._generations()[: -self.config.keep_generations]:
            old_header = json.loads((old / "header.json").read_text())
            if old_header["identity_sha256"] != self.identity_sha:
                raise ValueError("refused retirement of foreign recovery generation")
            shutil.rmtree(old)
        fsync_directory(self.root)
        return header

    def header(self, *, expected_step: int | None = None) -> dict[str, Any]:
        """Verify pointer, complete header, bytes and checksum before deserializing."""
        if (self.root / "latest.json").is_symlink():
            raise ValueError("recovery pointer cannot be an alias")
        pointer = json.loads((self.root / "latest.json").read_text())
        name = pointer.get("generation", "")
        if not re.fullmatch(r"generation-[0-9]{8}", name):
            raise ValueError("invalid recovery generation")
        folder = self.root / name
        if self.root.is_symlink() or folder.is_symlink() or not folder.is_dir():
            raise ValueError("missing/aliased recovery generation")
        if (folder / "header.json").is_symlink():
            raise ValueError("recovery header cannot be an alias")
        header = json.loads((folder / "header.json").read_text())
        path = folder / "state.pt"
        if (
            header != pointer
            or header.get("schema") != self.config.schema
            or header.get("identity") != self.identity
            or header.get("identity_sha256") != self.identity_sha
            or type(header.get("step")) is not int
            or header["step"] < 0
            or name != f"generation-{header['step']:08d}"
            or (expected_step is not None and header["step"] != expected_step)
            or path.is_symlink()
            or path.stat().st_size != header.get("state_bytes")
            or path.stat().st_size > self.config.state_bytes
            or file_sha(path) != header.get("state_sha256")
        ):
            raise ValueError("stale/corrupt/incomplete/wrong-identity recovery checkpoint")
        return header

    def load(self, *, expected_step: int) -> dict[str, Any]:
        """Load only the exact externally committed step, never a best/older candidate."""
        import torch

        io_started = time.monotonic()
        header = self.header(expected_step=expected_step)
        state = torch.load(
            self.root / header["generation"] / "state.pt", map_location="cpu", weights_only=True
        )
        self.last_load_seconds = time.monotonic() - io_started
        if state.get("step") != expected_step:
            raise ValueError("recovery state cursor differs from committed header")
        return state


def canonical_adapter(model: Any, path: Path, output_root: Path) -> dict[str, Any]:
    """Save or verify immutable canonical PEFT weights before the matching full-state commit.

    Existing adapters from a callback interrupted before recovery publication are reused only
    after exact tensor/dtype/key equality, never silently overwritten. No model is constructed.
    """
    import torch
    from peft import get_peft_model_state_dict
    from safetensors.torch import load_file

    from evalaware.sft.prompt_path import trainable_state_digest

    if path.is_symlink() or not path.resolve().is_relative_to(output_root.resolve()):
        raise ValueError("canonical adapter must be a real path inside this logical job")
    weights = path / "adapter_model.safetensors"
    if path.exists():
        if weights.is_symlink():
            raise ValueError("canonical adapter aliases another file")
        actual = load_file(str(weights), device="cpu")
        expected = get_peft_model_state_dict(model)
        if set(actual) != set(expected) or any(
            actual[k].dtype != expected[k].dtype or not torch.equal(actual[k], expected[k].cpu())
            for k in actual
        ):
            raise ValueError("existing canonical adapter differs from replayed training weights")
    else:
        model.save_pretrained(path)
    return {
        "path": str(path.relative_to(output_root)),
        "sha256": file_sha(weights),
        "bytes": weights.stat().st_size,
        "trainable_sha256": trainable_state_digest(model),
    }


def retire_success(
    store: RecoveryStore,
    *,
    output_root: Path,
    admitted_final_step: int,
    admitted_adapter_sha256: str,
) -> None:
    """Retire only managed full-state payloads after exact canonical weight admission."""
    from evalaware.compute.recovery_retirement import retire_payloads

    if not store.config.permit_retirement or output_root.resolve() != store.root.parent.resolve():
        raise ValueError("explicit managed namespace and retirement policy required")
    retire_payloads(
        store.root,
        final_step=admitted_final_step,
        adapter_sha256=admitted_adapter_sha256,
        identity_sha256=store.identity_sha,
    )


def validate_optimizer_state(
    state: dict[str, Any], model: Any, optimizer: Any, scheduler: Any, step: int
) -> None:
    """Reject invalid/dtype-castable optimizer state BEFORE copying/restoring any weights."""
    import torch

    expected = optimizer.state_dict()
    saved = state["optimizer"]
    if len(saved["param_groups"]) != len(expected["param_groups"]):
        raise ValueError("optimizer group count differs")
    for actual, reference in zip(saved["param_groups"], expected["param_groups"], strict=True):
        if (
            set(actual) != set(reference)
            or actual["params"] != reference["params"]
            or any(
                actual[key] != reference[key] for key in reference if key not in {"lr", "params"}
            )
        ):
            raise ValueError("optimizer configuration/parameter order differs")
    wanted_lr = scheduler.base_lrs[0] * scheduler.lr_lambdas[0](step)
    saved_sched = state["scheduler"]
    if (
        saved_sched["last_epoch"] != step
        or saved_sched["_step_count"] != step + 1
        or saved_sched["base_lrs"] != scheduler.base_lrs
        or saved_sched["_last_lr"] != [wanted_lr]
        or saved["param_groups"][0]["lr"] != wanted_lr
    ):
        raise ValueError("scheduler/global-step/LR cursor differs")
    params = [p for p in model.parameters() if p.requires_grad]
    ids = expected["param_groups"][0]["params"]
    if set(saved["state"]) != (set(ids) if step else set()):
        raise ValueError("incomplete AdamW moments")
    for index, param in zip(ids, params, strict=True):
        if not step:
            break
        values = saved["state"][index]
        if set(values) != {"step", "exp_avg", "exp_avg_sq"}:
            raise ValueError("full AdamW state required")
        number = values["step"]
        if (
            not isinstance(number, torch.Tensor)
            or number.dtype != torch.float32
            or number.shape != torch.Size([])
            or number.item() != step
        ):
            raise ValueError("AdamW step cursor differs")
        for key in ("exp_avg", "exp_avg_sq"):
            tensor = values[key]
            if (
                tensor.shape != param.shape
                or tensor.dtype != param.dtype
                or not torch.isfinite(tensor).all()
            ):
                raise ValueError("AdamW moment shape/dtype/finiteness differs")
    for tensor in state["trainables"].values():
        if not torch.isfinite(tensor).all():
            raise ValueError("nonfinite recovered trainable")


def archive_physical_tail(output: Path, root: Path, *, committed_step: int) -> Path:
    """Preserve raw mutable result streams before resume reconstructs the logical prefix.

    Does not follow aliases or change adapters/results. A completed endpoint is never resumed.
    Source absence and exact checkpoint identity are enforced by the external segment gate.
    """
    if (output / "run.json").exists():
        raise FileExistsError("completed endpoint cannot be archived for continuation")
    archive = root / "physical-streams"
    archive.mkdir(exist_ok=True)
    target = archive / "segment-0000"
    if target.exists():
        raise FileExistsError("physical tail already archived; inspect continuation intent")
    temporary = archive / ".incoming-segment-0000"
    temporary.mkdir()
    manifest = {"restored_committed_step": committed_step, "files": {}}
    for name in (
        "steps.jsonl",
        "eval.jsonl",
        "constituents.npz",
        "row_examples.json",
        "steps.json",
        "timing.json",
        "accounting.json",
    ):
        source = output / name
        if source.is_symlink():
            raise ValueError("physical result stream aliases another file")
        if source.exists():
            destination = temporary / name
            with source.open("rb") as left, destination.open("xb") as right:
                shutil.copyfileobj(left, right)
                right.flush()
                os.fsync(right.fileno())
            manifest["files"][name] = {
                "sha256": file_sha(destination),
                "bytes": destination.stat().st_size,
            }
    atomic_json(temporary / "manifest.json", manifest)
    os.rename(temporary, target)
    fsync_directory(archive)
    return target


def physical_event_bound(
    optimizer_steps: int,
    max_microbatches: int,
    checkpoint_steps: list[int],
    *,
    resume_step: int | None = None,
) -> int:
    """Bound fsynced physical events from full schedule dimensions and one quarter rollback.

    Full job reserves one possible lost interval plus a second segment. A continuation has
    already spent that allowance, so only its remaining exact suffix receives a new reserve.
    """
    if (
        type(optimizer_steps) is not int
        or optimizer_steps < 1
        or type(max_microbatches) is not int
        or max_microbatches < 1
        or checkpoint_steps != sorted(set(checkpoint_steps))
        or any(
            type(step) is not int or not 0 < step <= optimizer_steps for step in checkpoint_steps
        )
        or resume_step is not None
        and (type(resume_step) is not int or not 0 <= resume_step <= optimizer_steps)
    ):
        raise ValueError("valid complete schedule/optimizer checkpoint boundaries required")
    per_step = 2 * max_microbatches + 1  # start/complete per micro, then completed update
    if resume_step is not None:
        return (optimizer_steps - resume_step) * per_step + 2
    boundaries = [0, *checkpoint_steps]
    if boundaries[-1] != optimizer_steps:
        boundaries.append(optimizer_steps)
    rollback = max(b - a for a, b in zip(boundaries, boundaries[1:], strict=False))
    return optimizer_steps * per_step + 2 + rollback * per_step + 2
