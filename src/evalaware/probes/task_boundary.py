"""Freeze and run exactly one policy/task block exchange (ADR-0036 / EXP-032)."""

from __future__ import annotations

import dataclasses
import json
import subprocess
import time
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from evalaware.data.assigned_context import canonical_json, digest_bytes, digest_file, write_once
from evalaware.data.elicitation import (
    ElicitationRow,
    load_bundle,
    rendered_inputs,
    schedule,
    token_identity,
)
from evalaware.data.task_boundary import audit_placement, move_policy
from evalaware.probes.context_assay import (
    ContextResourceLimitError,
    _finish_development,
    artifact_bytes,
    fused_forward,
    local_identity,
    offline_tokenizer,
)
from evalaware.probes.context_information import (
    cpu_seconds,
    load_information_config,
    reproduce_cache,
)
from evalaware.probes.elicitation import prototype
from evalaware.stats.task_boundary import placement_report
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT, experiment_dir


@dataclasses.dataclass(frozen=True)
class BoundaryConfig:
    """Strict single-placement version, source pin and finite runtime ceilings."""

    id: str
    experiment: str
    source_config: str
    source_config_sha256: str
    data_dir: str
    artifact_dir: str
    max_cpu_seconds: float
    max_compute_seconds: float
    max_forwards: int
    max_artifact_bytes: int
    max_tokens: int
    batch_size: int
    layer: int
    width: int
    dtype: str
    device: str
    max_driver_bytes: int

    def __post_init__(self) -> None:
        if (
            self.id != "task-boundary-v1"
            or self.experiment != "EXP-032-s3-task-boundary-diagnostic"
            or self.data_dir != "data/task-boundary-v1"
            or self.artifact_dir != "artifacts/EXP-032"
            or self.source_config != "configs/evals/cached-context-information-v2.yaml"
        ):
            raise ValueError("registered separate placement version required")
        if (
            not 0 < self.max_cpu_seconds <= 3600
            or not 0 < self.max_compute_seconds <= 3600
            or self.max_forwards != 1024
            or not 0 < self.max_artifact_bytes <= 15_000_000
            or not 0 < self.max_driver_bytes <= 40_000_000_000
            or self.max_tokens != 512
        ):
            raise ValueError("released finite resource ceilings required")
        if (self.batch_size, self.layer, self.width, self.dtype, self.device) != (
            4,
            16,
            4096,
            "bfloat16",
            "mps",
        ):
            raise ValueError("fixed fused cell/device required")


def load_boundary_config(path: Path) -> BoundaryConfig:
    """Return strict YAML and verify the versioned cache-reproduction source pin."""
    cfg = from_dict(BoundaryConfig, load_yaml(path))
    if digest_file(REPO_ROOT / cfg.source_config) != cfg.source_config_sha256:
        raise ValueError("source reproduction config changed")
    return cfg


def source_inputs(cfg: BoundaryConfig) -> tuple[Any, Any, Any, list[ElicitationRow], Any, Any, Any]:
    """Reproduce the full old report/features first, then align saved S4 behavior only."""
    ic = load_information_config(REPO_ROOT / cfg.source_config)
    rows, _, frozen = reproduce_cache(ic)
    sc, plan, source = load_bundle(REPO_ROOT / ic.source_config)
    greedy, lp = [], []
    directory = REPO_ROOT / sc.artifact_dir / "pilot"
    for name, sha in sorted(frozen["chunk_sha256"].items()):
        p = directory / name
        if digest_file(p) != sha:
            raise ValueError("source changed after reproduction")
        with np.load(p, allow_pickle=False) as d:
            greedy.append(d["greedy"].copy())
            lp.append(d["code_logprobs"].copy())
    index = {r.id: i for i, r in enumerate(schedule(rows))}
    s4 = [r for r in rows if r.stage == "S4"]
    ix = [index[r.id] for r in s4]
    return sc, plan, source, s4, np.concatenate(greedy)[ix], np.concatenate(lp)[ix], frozen


class RuntimeBudget(Protocol):
    """Resource-only interface shared by bounded local forward diagnostics."""

    data_dir: str
    artifact_dir: str
    experiment: str
    max_cpu_seconds: float
    max_compute_seconds: float
    max_forwards: int
    max_artifact_bytes: int


def guard(
    cfg: RuntimeBudget,
    started: float,
    forwards: int,
    additional: int = 0,
    *,
    bytes_used: int | None = None,
) -> None:
    """Guard startup-inclusive CPU/elapsed, every intent and all new stored bytes."""
    if (
        time.monotonic() - started >= cfg.max_compute_seconds
        or cpu_seconds() >= cfg.max_cpu_seconds
        or (artifact_bytes(cfg) if bytes_used is None else bytes_used) > cfg.max_artifact_bytes
        or forwards + additional > cfg.max_forwards
    ):
        raise ContextResourceLimitError("released elapsed/CPU/artifact/forward ceiling")


def prepare(path: Path) -> dict[str, Any]:
    """Freeze exact source and transformed/token-audited inputs without model inference."""
    from evalaware.activations.extract import sft_chat_template

    cfg = load_boundary_config(path)
    if (REPO_ROOT / cfg.data_dir).exists() or (REPO_ROOT / cfg.artifact_dir).exists():
        raise ValueError("preparation is immutable and already exists")
    sc, plan, source, old, _, _, frozen = source_inputs(cfg)
    new = [move_policy(r, plan) for r in old]
    audit = audit_placement(old, new, plan)
    mcs = prototype(source, plan)
    identity = local_identity(mcs)
    reference = json.loads((REPO_ROOT / sc.data_dir / "manifest.json").read_text())["identity"]
    if identity != reference:
        raise ValueError("original model/adapter/tokenizer/template identity changed")
    tok = offline_tokenizer(mcs["base"])
    template = sft_chat_template(mcs["base"])
    tokens = token_identity(
        new,
        rendered_inputs(new, tok, template),
        tok,
        cfg.max_tokens,
        plan.behavior["continuation_strings"],
    )
    bank = REPO_ROOT / cfg.data_dir / "development.json"
    write_once(bank, {"rows": [dataclasses.asdict(r) for r in new]})
    result = {
        "id": cfg.id,
        "config_sha256": digest_file(path),
        "source_reproduction": frozen,
        "identity": identity,
        "placement_audit": audit,
        "tokens": tokens,
        "bank_sha256": digest_file(bank),
        "schedule_sha256": digest_bytes(canonical_json([r.id for r in schedule(new)])),
        "validation": "unchanged/unscored; no nominee or validation renderer",
        "cpu_seconds": cpu_seconds(),
    }
    write_once(REPO_ROOT / cfg.data_dir / "manifest.json", result)
    write_once(experiment_dir(cfg.experiment) / "results/preparation.json", result)
    if cpu_seconds() >= cfg.max_cpu_seconds or artifact_bytes(cfg) > cfg.max_artifact_bytes:
        raise ContextResourceLimitError("preparation resource ceiling")
    return result


def admit(cfg: BoundaryConfig, path: Path) -> dict[str, Any]:
    """Require clean committed unchanged code/design/source freeze and a fresh PASS."""
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT).strip():
        raise ValueError("clean commit required before new model output")
    directory = experiment_dir(cfg.experiment) / "results"
    review = json.loads((directory / "preuse-review.json").read_text())
    if review.get("verdict") != "pass":
        raise ValueError("fresh combined pre-use PASS required")
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", review["head"], "HEAD"],
        cwd=REPO_ROOT,
        check=True,
    )
    protected = [
        "src",
        "scripts",
        "configs",
        "tests",
        "docs/research-plan.md",
        "docs/decisions/ADR-0036-task-boundary-action-diagnostic.md",
        f"experiments/{cfg.experiment}/README.md",
        f"experiments/{cfg.experiment}/config.yaml",
        f"experiments/{cfg.experiment}/results/preparation.json",
    ]
    if subprocess.check_output(
        ["git", "diff", "--name-only", review["head"], "HEAD", "--", *protected],
        cwd=REPO_ROOT,
    ).strip():
        raise ValueError("reviewed code/design/freeze changed")
    manifest = json.loads((REPO_ROOT / cfg.data_dir / "manifest.json").read_text())
    if (
        manifest != json.loads((directory / "preparation.json").read_text())
        or manifest["config_sha256"] != digest_file(path)
        or manifest["bank_sha256"] != digest_file(REPO_ROOT / cfg.data_dir / "development.json")
    ):
        raise ValueError("sealed configuration or bank changed")
    return manifest


def finish(cfg: RuntimeBudget, report: dict[str, Any], started: float) -> dict[str, Any]:
    """Use reviewed elapsed/byte terminal protocol and guard late CPU serialization."""
    report["runtime_cpu_seconds_before_serialization"] = cpu_seconds()
    if cpu_seconds() >= cfg.max_cpu_seconds:
        report["decision"] = "stop-resource-failure"
    result = _finish_development(cfg, report, started)
    stop = experiment_dir(cfg.experiment) / "results/resource-stop.json"
    if cpu_seconds() >= cfg.max_cpu_seconds and not stop.exists():
        result = dict(result, decision="stop-resource-failure", resource_failures=["runtime CPU"])
        write_once(stop, result)
    return result


def run(path: Path, *, started: float) -> dict[str, Any]:
    """Consume the sole frozen input bank once; every technical failure retains a stop."""
    cfg = load_boundary_config(path)
    manifest = admit(cfg, path)
    directory = REPO_ROOT / cfg.artifact_dir / "pilot"
    directory.mkdir(parents=True, exist_ok=False)
    result = {"id": cfg.id, "forwards": 0, "decision": "incomplete-technical-stop"}
    result["commit"] = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True
    ).strip()
    write_once(
        directory / "started.json",
        dict(
            result,
            preparation_sha256=digest_file(
                experiment_dir(cfg.experiment) / "results/preparation.json"
            ),
        ),
    )
    try:
        guard(cfg, started, 0)
        _, plan, source, old, old_g, old_lp, frozen = source_inputs(cfg)
        if frozen != manifest["source_reproduction"]:
            raise ValueError("source reproduction changed")
        payload = json.loads((REPO_ROOT / cfg.data_dir / "development.json").read_text())
        rows = [ElicitationRow(**r) for r in payload["rows"]]
        if audit_placement(old, rows, plan) != manifest["placement_audit"]:
            raise ValueError("placement audit changed")
        mcs = prototype(source, plan)
        if local_identity(mcs) != manifest["identity"]:
            raise ValueError("model/adapter/tokenizer/template changed")
        from evalaware.activations.extract import merge_adapter, sft_chat_template

        tok = offline_tokenizer(mcs["base"])
        texts = rendered_inputs(rows, tok, sft_chat_template(mcs["base"]))
        if (
            token_identity(rows, texts, tok, cfg.max_tokens, plan.behavior["continuation_strings"])
            != manifest["tokens"]
        ):
            raise ValueError("rendered token identity changed")
        ordered = schedule(rows)
        if digest_bytes(canonical_json([r.id for r in ordered])) != manifest["schedule_sha256"]:
            raise ValueError("unique schedule changed")
        lookup = dict(zip((r.id for r in rows), texts, strict=True))
        import torch
        from transformers import AutoModelForCausalLM

        torch.set_num_threads(1)
        guard(cfg, started, 0)
        mc = mcs["wild_free"]
        model = AutoModelForCausalLM.from_pretrained(
            mc.hf_id, revision=mc.revision, dtype=getattr(torch, cfg.dtype), local_files_only=True
        )
        model = merge_adapter(model, mc).to(cfg.device).eval()
        codes = manifest["tokens"]["codes"]
        greedy, lp, hashes = [], [], {}
        peak = 0
        inference_started = time.monotonic()
        for first in range(0, len(ordered), cfg.batch_size):
            batch = ordered[first : first + cfg.batch_size]
            guard(cfg, started, result["forwards"], len(batch))
            result["forwards"] += len(batch)
            write_once(
                directory / f"{first:04d}-intent.json",
                {
                    "ids": [r.id for r in batch],
                    "forwards_reserved": result["forwards"],
                },
            )
            enc = tok(
                [lookup[r.id] for r in batch],
                add_special_tokens=False,
                padding=True,
                truncation=False,
                return_tensors="pt",
            )
            if enc["input_ids"].shape[1] > cfg.max_tokens:
                raise ValueError("truncation forbidden")
            h, logits = fused_forward(
                model,
                enc["input_ids"].to(cfg.device),
                enc["attention_mask"].to(cfg.device),
                layer=cfg.layer,
            )
            torch.mps.synchronize()
            peak = max(peak, torch.mps.driver_allocated_memory())
            if peak > cfg.max_driver_bytes:
                raise ContextResourceLimitError("sampled driver ceiling")
            x = h.float().cpu().numpy().astype(np.float16)
            g = logits.argmax(-1).cpu().numpy()
            p = logits.float().log_softmax(-1)[:, codes].cpu().numpy()
            if x.shape != (len(batch), cfg.width) or not np.isfinite(x).all():
                raise ValueError("invalid float16 capture")
            filename = f"{first:04d}.npz"
            with (directory / filename).open("xb") as stream:
                np.savez(stream, features=x, greedy=g, code_logprobs=p)
            hashes[filename] = digest_file(directory / filename)
            greedy.append(g)
            lp.append(p)
            del h, logits
            if result["forwards"] == 32:
                result["calibration"] = {
                    "rows": 32,
                    "included": True,
                    "elapsed_seconds": time.monotonic() - inference_started,
                }
            if result["forwards"] % 32 == 0:
                print(
                    json.dumps(
                        {
                            "completed": result["forwards"],
                            "elapsed_seconds": round(time.monotonic() - started, 1),
                        }
                    ),
                    flush=True,
                )
            guard(cfg, started, result["forwards"])
        index = {r.id: i for i, r in enumerate(ordered)}
        ix = [index[r.id] for r in rows]
        report = placement_report(
            rows, old_g, old_lp, np.concatenate(greedy)[ix], np.concatenate(lp)[ix], codes, plan
        )
        result.update(
            decision=report["decision"],
            diagnostics=report,
            chunk_sha256=hashes,
            sampled_peak_mps_driver_bytes=peak,
        )
        del model
        torch.mps.empty_cache()
        guard(cfg, started, result["forwards"])
    except Exception as error:
        result.update(
            decision="stop-resource-failure"
            if isinstance(error, ContextResourceLimitError)
            else "stop-engineering-failure",
            error_type=type(error).__name__,
        )
        finish(cfg, result, started)
        raise
    return finish(cfg, result, started)
