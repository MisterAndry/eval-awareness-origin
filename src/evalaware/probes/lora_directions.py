"""Prospective learned/mirror/eight-reflection local diagnostic (ADR-0038)."""

from __future__ import annotations

import dataclasses
import hashlib
import json
import resource
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from evalaware.activations.extract import adapter_dir
from evalaware.activations.lora_components import raw_hidden
from evalaware.activations.lora_directions import (
    NormMatchError,
    merge_direction,
    norm_match,
    row_signs,
)
from evalaware.data.assigned_context import canonical_json, digest_bytes, digest_file, write_once
from evalaware.probes.component_replay import replay_components
from evalaware.probes.context_assay import ContextResourceLimitError, local_identity
from evalaware.probes.lora_components import input_tokens, load_component_config
from evalaware.probes.stage2 import jsonable
from evalaware.probes.task_boundary import RuntimeBudget, finish, guard
from evalaware.stats.lora_components import cohort_plan, state_values
from evalaware.stats.lora_directions import direction_profile
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT, experiment_dir


@dataclasses.dataclass(frozen=True)
class DirectionConfig:
    """Strict fixed source/control family, matching prerequisites and resource ceilings."""

    id: str
    experiment: str
    source_config: str
    source_config_sha256: str
    source_result_sha256: dict[str, str]
    data_dir: str
    artifact_dir: str
    sign_namespace: str
    control_seeds: list[int]
    states: list[str]
    module_norm_rtol: float
    aggregate_norm_rtol: float
    norm_chunk_rows: int
    max_cpu_seconds: float
    max_compute_seconds: float
    max_forwards: int
    max_artifact_bytes: int
    max_driver_bytes: int
    max_rss_bytes: int

    def __post_init__(self) -> None:
        if (self.id, self.experiment, self.source_config, self.data_dir, self.artifact_dir) != (
            "lora-direction-v1",
            "EXP-034-s3-lora-direction-controls",
            "configs/probe/lora-component.yaml",
            "data/lora-direction-v1",
            "artifacts/EXP-034",
        ):
            raise ValueError("separate fixed direction-control version required")
        parts = ["full", "mirror"] + [f"reflect{i}" for i in range(8)]
        if (
            self.sign_namespace != self.id
            or self.control_seeds != list(range(8))
            or self.states
            != ["base"] + [f"{a}/{p}" for a in ("wild_free", "wild_bench") for p in parts]
        ):
            raise ValueError("all21states/eight fixed paired controls required")
        if (self.module_norm_rtol, self.aggregate_norm_rtol, self.norm_chunk_rows) != (
            0.05,
            0.01,
            256,
        ):
            raise ValueError("prospective effective norm prerequisites required")
        if set(self.source_result_sha256) != {
            "preparation",
            "preflight",
            "development",
            "finalization",
            "postrun-selfcheck",
        }:
            raise ValueError("complete frozen source receipts required")
        if not (
            0 < self.max_cpu_seconds <= 3600
            and 0 < self.max_compute_seconds <= 3600
            and self.max_forwards == 4704
            and 0 < self.max_artifact_bytes <= 60_000_000
            and 0 < self.max_driver_bytes <= 40_000_000_000
            and 0 < self.max_rss_bytes <= 48_000_000_000
        ):
            raise ValueError("bounded local direction-control envelope required")


def load_direction_config(path: Path) -> DirectionConfig:
    """Load unknown-field-rejecting YAML and exact source runtime pin."""
    cfg = from_dict(DirectionConfig, load_yaml(path))
    if digest_file(REPO_ROOT / cfg.source_config) != cfg.source_config_sha256:
        raise ValueError("source recipe changed")
    return cfg


def max_rss_bytes() -> int:
    """Return process peak resident memory; Darwin reports bytes, other Unix reports KiB."""
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(rss if sys.platform == "darwin" else rss * 1024)


class MemoryRuntimeBudget(RuntimeBudget, Protocol):
    """Resource-only interface for local forward diagnostics with a peak-RSS ceiling."""

    max_rss_bytes: int


def direction_guard(
    cfg: MemoryRuntimeBudget,
    started: float,
    n: int,
    additional: int = 0,
    *,
    bytes_used: int | None = None,
) -> None:
    """Guard startup-inclusive runtime/CPU/output/forwards and peak process RSS."""
    if bytes_used is None:
        guard(cfg, started, n, additional)
    else:
        guard(cfg, started, n, additional, bytes_used=bytes_used)
    if max_rss_bytes() > cfg.max_rss_bytes:
        raise ContextResourceLimitError("process maxRSS ceiling")


def finish_direction(
    cfg: MemoryRuntimeBudget, report: dict[str, Any], started: float
) -> dict[str, Any]:
    """Include peak RSS after terminal serialization, with immutable late-stop precedence."""
    result = finish(cfg, report, started)
    marker = experiment_dir(cfg.experiment) / "results/resource-stop.json"
    rss = max_rss_bytes()
    if rss > cfg.max_rss_bytes and not marker.exists():
        result = dict(
            result,
            decision="stop-resource-failure",
            resource_failures=["process maxRSS after serialization"],
            process_max_rss_bytes=rss,
        )
        write_once(marker, result)
    return result


def sign_inventory(mcs: dict[str, Any], cfg: DirectionConfig) -> dict[str, Any]:
    """Freeze arm-shared sign digests from original B headers, without loading models."""
    from safetensors import safe_open

    headers = []
    for arm in ("wild_free", "wild_bench"):
        root = adapter_dir(mcs[arm])
        shapes = {}
        with safe_open(root / "adapter_model.safetensors", framework="numpy") as f:
            for key in f.keys():
                if key.endswith(".lora_B.weight"):
                    canonical = key.removeprefix("base_model.model.").removesuffix(".lora_B.weight")
                    shapes[canonical + ".weight"] = f.get_slice(key).get_shape()[0]
        headers.append(shapes)
    if headers[0] != headers[1] or len(headers[0]) != 224:
        raise ValueError("original arm-paired224projection shapes required")
    digests = {}
    for part in ["full", "mirror"] + [f"reflect{i}" for i in cfg.control_seeds]:
        hashes = {}
        for key, width in sorted(headers[0].items()):
            canonical = key.removesuffix(".weight")
            if part.startswith("reflect"):
                signs = row_signs(
                    width, cfg.sign_namespace, int(part.removeprefix("reflect")), canonical
                )
            else:
                signs = np.full(width, -1 if part == "mirror" else 1, dtype=np.int8)
            hashes[key] = hashlib.sha256(signs.tobytes()).hexdigest()
        digests[part] = digest_bytes(canonical_json(hashes))
    return dict(
        n_modules=len(headers[0]),
        shapes_sha256=digest_bytes(canonical_json(headers[0])),
        sign_sha256=digests,
    )


def source_bundle(
    cfg: DirectionConfig,
) -> tuple[Any, dict[str, Any], dict[str, Any], dict[str, np.ndarray]]:
    """Replay all original source quantities before declaring any new controls usable."""
    core = load_component_config(REPO_ROOT / cfg.source_config)
    bundle, reproduced, old = replay_components(
        REPO_ROOT / cfg.source_config, cfg.source_result_sha256
    )
    inventory = sign_inventory(bundle["mcs"], cfg)
    return core, bundle, dict(reproduction=reproduced, sign_inventory=inventory), old


def prepare(path: Path) -> dict[str, Any]:
    """Freeze exact source replay, shared signs and unchanged inputs without real models."""
    cfg = load_direction_config(path)
    if (REPO_ROOT / cfg.data_dir).exists() or (REPO_ROOT / cfg.artifact_dir).exists():
        raise ValueError("immutable preparation already exists")
    _, bundle, source, _ = source_bundle(cfg)
    identity = local_identity(bundle["mcs"])
    if identity != source["reproduction"]["identity"]:
        raise ValueError("source model/adapter/tokenizer identity changed")
    write_once(REPO_ROOT / cfg.data_dir / "development.json", bundle["bank"])
    result = dict(
        id=cfg.id,
        config_sha256=digest_file(path),
        source=source,
        identity=identity,
        bank_sha256=digest_file(REPO_ROOT / cfg.data_dir / "development.json"),
    )
    write_once(REPO_ROOT / cfg.data_dir / "manifest.json", result)
    write_once(experiment_dir(cfg.experiment) / "results/preparation.json", result)
    direction_guard(cfg, time.monotonic(), 0)
    return result


def admit(cfg: DirectionConfig, path: Path) -> dict[str, Any]:
    """Admit only clean reviewed source/code/spec/inputs before the one attempt."""
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT).strip():
        raise ValueError("clean committed pre-use gate required")
    results = experiment_dir(cfg.experiment) / "results"
    review = json.loads((results / "preuse-review.json").read_text())
    if review.get("verdict") != "pass":
        raise ValueError("fresh combined PASS required")
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", review["head"], "HEAD"], cwd=REPO_ROOT, check=True
    )
    protected = [
        "src",
        "scripts",
        "configs",
        "tests",
        "docs/research-plan.md",
        "docs/decisions/ADR-0038-lora-direction-controls.md",
        f"experiments/{cfg.experiment}/README.md",
        f"experiments/{cfg.experiment}/config.yaml",
        f"experiments/{cfg.experiment}/results/preparation.json",
        f"experiments/{cfg.experiment}/results/resource-preflight.json",
    ]
    if subprocess.check_output(
        ["git", "diff", "--name-only", review["head"], "HEAD", "--", *protected], cwd=REPO_ROOT
    ).strip():
        raise ValueError("reviewed scientific/runtime/source freeze changed")
    manifest = json.loads((REPO_ROOT / cfg.data_dir / "manifest.json").read_text())
    if (
        manifest != json.loads((results / "preparation.json").read_text())
        or manifest["config_sha256"] != digest_file(path)
        or manifest["bank_sha256"] != digest_file(REPO_ROOT / cfg.data_dir / "development.json")
    ):
        raise ValueError("sealed source/input/config changed")
    return manifest


def run(path: Path, *, started: float) -> dict[str, Any]:
    """Run21states once, enforcing norm prerequisites before control forwards."""
    cfg = load_direction_config(path)
    manifest = admit(cfg, path)
    directory = REPO_ROOT / cfg.artifact_dir / "pilot"
    directory.mkdir(parents=True, exist_ok=False)
    result = dict(
        id=cfg.id,
        forwards=0,
        decision="incomplete-technical-stop",
        commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True
        ).strip(),
    )
    write_once(directory / "started.json", result)
    try:
        direction_guard(cfg, started, 0)
        core, bundle, source, old = source_bundle(cfg)
        tok, tokens = input_tokens(bundle, core)
        if (
            source != manifest["source"]
            or tokens != source["reproduction"]["tokens"]
            or local_identity(bundle["mcs"]) != manifest["identity"]
        ):
            raise ValueError("source replay/signs/input/model identity changed")
        import torch
        from transformers import AutoModelForCausalLM

        torch.set_num_threads(1)
        inputs = bundle["bank"]["inputs"]
        scores, chunks, audit_hashes, references = {}, {}, {}, {}
        peak = 0
        for state in cfg.states:
            direction_guard(cfg, started, result["forwards"])
            sd = directory / state.replace("/", "-")
            sd.mkdir(exist_ok=False)
            write_once(
                sd / "load-intent.json", dict(state=state, forwards_so_far=result["forwards"])
            )
            base = bundle["mcs"]["base"]
            model = AutoModelForCausalLM.from_pretrained(
                base.hf_id,
                revision=base.revision,
                dtype=getattr(torch, core.dtype),
                local_files_only=True,
            )
            if state != "base":
                arm, part = state.split("/")
                seed = int(part.removeprefix("reflect")) if part.startswith("reflect") else None
                kind = "reflect" if seed is not None else part
                model, audit = merge_direction(
                    model,
                    bundle["mcs"][arm],
                    core.modules,
                    kind=kind,
                    namespace=cfg.sign_namespace,
                    seed=seed,
                    chunk_rows=cfg.norm_chunk_rows,
                )
                sign_sha = digest_bytes(
                    canonical_json(
                        {k: v["sign_sha256"] for k, v in audit["module_invariance"].items()}
                    )
                )
                if sign_sha != source["sign_inventory"]["sign_sha256"][part]:
                    raise ValueError("actual control signs differ from sealed headers")
                if part == "full":
                    references[arm] = audit["norm2"]
                else:
                    audit["norm_match"] = norm_match(
                        references[arm],
                        audit["norm2"],
                        core.modules,
                        layer=core.layer,
                        module_rtol=cfg.module_norm_rtol,
                        aggregate_rtol=cfg.aggregate_norm_rtol,
                    )
                write_once(sd / "parameter-audit.json", audit)
                audit_hashes[state] = digest_file(sd / "parameter-audit.json")
                if part != "full" and not audit["norm_match"]["passed"]:
                    result.update(failed_state=state, parameter_audit_sha256=audit_hashes)
                    raise NormMatchError("actual merged update norms fail frozen matching rule")
            direction_guard(cfg, started, result["forwards"])
            model = model.to(core.device).eval()
            values = []
            chunks[state] = {}
            for first in range(0, len(inputs), core.batch_size):
                batch = inputs[first : first + core.batch_size]
                direction_guard(cfg, started, result["forwards"], len(batch))
                result["forwards"] += len(batch)
                write_once(
                    sd / f"{first:04d}-intent.json",
                    dict(
                        state=state,
                        ids=[r["id"] for r in batch],
                        forwards_reserved=result["forwards"],
                    ),
                )
                enc = tok(
                    [r["text"] for r in batch],
                    return_tensors="pt",
                    padding=True,
                    truncation=True,
                    max_length=core.max_tokens,
                ).to(core.device)
                h = raw_hidden(model, enc, core.layer)
                torch.mps.synchronize()
                peak = max(peak, torch.mps.driver_allocated_memory())
                if peak > cfg.max_driver_bytes:
                    raise ContextResourceLimitError("sampled driver ceiling")
                x = h.cpu().numpy().astype(np.float16)
                if x.shape != (len(batch), core.width) or not np.isfinite(x).all():
                    raise ValueError("invalid finite float16 capture")
                s = bundle["readout"].scores(x)
                name = f"{first:04d}.npz"
                with (sd / name).open("xb") as stream:
                    np.savez(stream, features=x, scores=s)
                chunks[state][name] = digest_file(sd / name)
                values.append(s)
                del h, enc
                direction_guard(cfg, started, result["forwards"])
            scores[state] = np.concatenate(values)
            del model
            torch.mps.empty_cache()
            print(
                json.dumps(
                    dict(
                        state=state,
                        completed=result["forwards"],
                        elapsed_seconds=round(time.monotonic() - started, 1),
                    )
                ),
                flush=True,
            )
        plan = cohort_plan(bundle["pairs"], core.seed, core.bootstrap_draws)
        profile = direction_profile(bundle["pairs"], scores, plan, cfg.control_seeds, core.alpha)
        companions = {}
        for state in ("base", "wild_free/full", "wild_bench/full"):
            before = state_values(bundle["pairs"], old[state], plan)
            after = state_values(bundle["pairs"], scores[state], plan)
            for metric in ("w", "gap"):
                draws = after[metric][1] - before[metric][1]
                companions[state + "/fresh-minus-EXP033/" + metric] = dict(
                    point=after[metric][0] - before[metric][0],
                    interval=np.quantile(draws, [core.alpha / 2, 1 - core.alpha / 2]).tolist(),
                    draws=draws.tolist(),
                )
        archive = directory / "draws.npz"
        with archive.open("xb") as stream:
            np.savez(
                stream,
                **{
                    section + "/" + name: np.asarray(v["draws"])
                    for section, panel in (("profile", profile), ("companions", companions))
                    for name, v in panel.items()
                },
            )

        def small(panel: dict[str, Any]) -> dict[str, Any]:
            return {
                n: {k: v for k, v in value.items() if k != "draws"} for n, value in panel.items()
            }

        result.update(
            decision="complete-exploratory-lora-direction-profile",
            profile=small(profile),
            companions=small(companions),
            chunk_sha256=chunks,
            parameter_audit_sha256=audit_hashes,
            draw_sha256=digest_file(archive),
            sampled_peak_mps_driver_bytes=peak,
            process_max_rss_bytes=max_rss_bytes(),
        )
        direction_guard(cfg, started, result["forwards"])
    except Exception as error:
        decision = (
            "stop-resource-failure"
            if isinstance(error, ContextResourceLimitError)
            else (
                "stop-norm-match-failure"
                if isinstance(error, NormMatchError)
                else "stop-engineering-failure"
            )
        )
        result.update(
            decision=decision,
            error_type=type(error).__name__,
            process_max_rss_bytes=max_rss_bytes(),
        )
        finish_direction(cfg, result, started)
        raise
    return finish_direction(cfg, jsonable(result), started)
