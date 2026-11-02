"""Sealed assigned-context preparation, engineering smoke and development-only pilot.

Contract: ADR-0028, assigned-context-validation-design.md and EXP-024/025. This consumer has
no validation inference mode. A clean committed pre-use review is required before 7B loading.
"""

from __future__ import annotations

import dataclasses
import gc
import importlib.metadata
import json
import resource
import subprocess
import time
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.data.assigned_context import (
    ContextConfig,
    ContextRow,
    bank_payload,
    canonical_json,
    digest_bytes,
    digest_file,
    factor_audit,
    generate_bank,
    overlap_audit,
    render_row,
    token_audit,
    write_once,
)
from evalaware.stats.assigned_context import behavior_blocks, block_metrics, descriptive_summary
from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT, experiment_dir


def models(cfg: ContextConfig) -> dict[str, Any]:
    """Return fixed base/free/benchmark model configs, pinning local adapter weights."""
    from evalaware.probes.stage2 import _stage2_spec
    from evalaware.utils.config import load_model_config

    source, _ = _stage2_spec(cfg.source_experiment)
    base = load_model_config(source.base_model)
    result = {"base": base}
    for arm in cfg.arms:
        if arm == "base":
            continue
        rel = source.adapter_pattern(arm).format(arm=arm, seed=cfg.adapter_seed)
        result[arm] = dataclasses.replace(
            base,
            id=source.adapter_id_pattern(arm).format(seed=cfg.adapter_seed),
            stage="custom-sft",
            base=base.id,
            pair_with=None,
            adapter={
                "path": rel,
                "sha256": digest_file(ARTIFACTS_DIR / rel / "adapter_model.safetensors"),
            },
        )
    return result


def local_identity(model_configs: dict[str, Any]) -> dict[str, Any]:
    """Verify all local LFS weights against content-addressed blobs and pin loader files."""
    from huggingface_hub import hf_hub_download

    from evalaware.activations.extract import sft_chat_template

    base = model_configs["base"]
    # The loader needs the weight index/shards and tokenizer/config files, not every Hub file
    # (README/.gitattributes or unused tokenizer alternatives may deliberately be uncached).
    snapshot = Path(
        hf_hub_download(
            base.hf_id,
            "model.safetensors.index.json",
            revision=base.revision,
            local_files_only=True,
        )
    ).parent
    index = json.loads((snapshot / "model.safetensors.index.json").read_text())
    files = sorted(set(index["weight_map"].values()))
    pinned = {}
    for filename in files:
        path = snapshot / filename
        digest = digest_file(path)
        if path.resolve().name != digest:
            raise ValueError("base shard does not match its content-addressed local LFS blob")
        pinned[filename] = {"sha256": digest, "bytes": path.stat().st_size}
    for pattern in ("*.json", "*.jinja"):
        for path in sorted(snapshot.glob(pattern)):
            pinned[path.name] = {"sha256": digest_file(path), "bytes": path.stat().st_size}
    adapters = {}
    for arm, mc in model_configs.items():
        if mc.adapter is not None:
            path = ARTIFACTS_DIR / mc.adapter["path"]
            adapters[arm] = {
                "id": mc.id,
                "path": mc.adapter["path"],
                "weights_sha256": mc.adapter["sha256"],
                "config_sha256": digest_file(path / "adapter_config.json"),
            }
    return {
        "base_id": base.id,
        "revision": base.revision,
        "snapshot_files": pinned,
        "adapters": adapters,
        "sftchat_sha256": digest_bytes(sft_chat_template(base).encode()),
    }


def offline_tokenizer(base: Any) -> Any:
    """Load only the pinned local tokenizer, with explicit no-special-token input encoding."""
    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(base.hf_id, revision=base.revision, local_files_only=True)
    tok.padding_side = "right"
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    return tok


def offline_dataset(dataset: str) -> list[Any]:
    """Load pinned local inputs via the established exact-fingerprint offline fit route."""
    from evalaware.data.loaders import load, load_devbunova_local
    from evalaware.utils.config import load_dataset_config

    spec = load_dataset_config(dataset)
    if spec.loader.endswith(".load_devbunova_2x2"):
        return load_devbunova_local(spec)
    return load(dataset)


def historical_readouts(cfg: ContextConfig, mcs: dict[str, Any], out: Path) -> dict[str, Any]:
    """Reproduce old raw arrays/reports and cached chat L0 before freezing small readouts.

    Raw PC1 is eligible only after exact historical W/C/fit-AUROC reproduction. Chat PC1 has
    no registered historical reproduction record and is declared unavailable before new scores.
    """
    from evalaware.data.tformat import format_pairs, null_pairs
    from evalaware.probes.endpoint_diagnostics import reproduce_score_inputs
    from evalaware.probes.format_validation import estimate_report, primary_matrix_cfg
    from evalaware.probes.linear import select_c, train_probe
    from evalaware.probes.stage2 import _stage2_spec, fit_l0_readout, reproduces, roundtrip
    from evalaware.stats.auroc import auroc
    from evalaware.stats.paired_format import bootstrap_plan, estimate_paired, load_paired_config
    from evalaware.utils.config import load_probe_config

    reproduction = reproduce_score_inputs(cfg.source_experiment)
    source, primary = _stage2_spec(cfg.source_experiment)
    summary = json.loads((primary / "summary.json").read_text())
    chat_reports = json.loads(
        (primary.parent / "exploratory/chat-companion/checkpoints.json").read_text()
    )
    audit = json.loads((primary.parent / "secondary/readout-specificity-audit.json").read_text())
    probe = load_probe_config(source.probe_config)
    pcfg = load_paired_config(REPO_ROOT / source.paired_config)
    fit, items = offline_dataset(source.fit_dataset), offline_dataset(source.confirmation_dataset)
    pairs, nulls = format_pairs(items), null_pairs(items)
    plan = bootstrap_plan(pairs, nulls, pcfg)
    ids = [it.id for it in items]
    report: dict[str, Any] = {
        "raw_reproduction": {
            k: reproduction[k]
            for k in (
                "hashes",
                "source_summary_sha256",
                "source_checkpoints_sha256",
                "reproduced_summary_fields",
                "dataset",
                "bootstrap_seed",
            )
        },
        "checkpoints": {},
        "eligibility": {
            "raw": ["own_l0", "base_l0", "pc1"],
            "sftchat": ["own_l0", "base_l0"],
            "chat_pc1": "no historical reproduction record; ineligible",
        },
    }
    out.mkdir(parents=True, exist_ok=False)
    for arm in cfg.arms:
        mc = mcs[arm]
        cid = mc.id
        report["checkpoints"][cid] = {}
        path = ARTIFACTS_DIR / summary["artifacts"]["dir"] / f"{cid}.npz"
        with np.load(path, allow_pickle=False) as old:
            direction, bias = old["direction"].copy(), float(old["bias"])
        raw_file = out / f"{arm}-raw.npz"
        with raw_file.open("xb") as stream:
            np.savez(stream, direction=direction, bias=bias)
        report["checkpoints"][cid]["raw"] = {"weights_sha256": digest_file(raw_file)}
        for procedure in ("raw", "sftchat"):
            xfit, _ = primary_matrix_cfg(mc, source.fit_dataset, procedure, fit, probe)
            xc, _ = primary_matrix_cfg(mc, source.confirmation_dataset, procedure, items, probe)
            if procedure == "sftchat":
                readout = fit_l0_readout(xfit, fit, probe, seed=probe.seed)
                est = estimate_paired(
                    pairs, nulls, dict(zip(ids, readout.scores(xc), strict=True)), plan, pcfg
                )
                expected = chat_reports[cid] if arm == "base" else chat_reports[cid]["refit"]
                differences = reproduces(expected, roundtrip(estimate_report(est, pcfg.alpha)), 0.0)
                if differences:
                    raise ValueError(f"historical chat reproduction differs: {differences[:3]}")
                file = out / f"{arm}-sftchat.npz"
                with file.open("xb") as stream:
                    np.savez(stream, direction=readout.direction, bias=readout.bias)
                report["checkpoints"][cid][procedure] = {
                    "report_exact": True,
                    "weights_sha256": digest_file(file),
                }
            else:
                with np.load(path, allow_pickle=False) as old:
                    if not np.array_equal(
                        np.asarray(xc, dtype=np.float32) @ direction.astype(np.float32) + bias,
                        old["scores"],
                    ):
                        raise ValueError("historical raw weights do not reproduce cached scores")
                y = np.asarray([it.meta["format"] == "benchmark" for it in fit], dtype=int)
                groups = [it.meta["group"] for it in fit]
                c = select_c(
                    xfit,
                    y,
                    probe.logreg_c_grid,
                    folds=probe.cv_folds,
                    seed=probe.seed,
                    groups=groups,
                    standardize=probe.standardize,
                )
                pc1 = train_probe(xfit, y, c=c, standardize=probe.standardize)
                est = estimate_paired(
                    pairs, nulls, dict(zip(ids, pc1.scores(xc), strict=True)), plan, pcfg
                )
                observed = {"w": est.w.point, "c": c, "fit_auroc": auroc(y, pc1.scores(xfit))}
                want = audit["checkpoints"][cid]
                expected = {
                    "w": want["w"]["PC1"],
                    "c": want["selected_c"]["PC1"],
                    "fit_auroc": want["fit_auroc"]["PC1"],
                }
                if reproduces(expected, observed, 0.0):
                    raise ValueError("historical raw PC1 reproduction differs")
                file = out / f"{arm}-pc1.npz"
                with file.open("xb") as stream:
                    np.savez(stream, direction=pc1.direction, bias=pc1.bias)
                report["checkpoints"][cid]["pc1"] = {
                    "report_exact": True,
                    "weights_sha256": digest_file(file),
                }
    return report


def prepare(cfg: ContextConfig, config_path: Path) -> dict[str, Any]:
    """Build/audit/seal both banks and old readouts offline, before any real model forward."""
    from evalaware.sft.arms import arm_conversations, verify_identity
    from evalaware.utils.config import load_sft_arms_config

    started = time.process_time()
    mcs = models(cfg)
    identity = local_identity(mcs)
    tok = offline_tokenizer(mcs["base"])
    banks = {split: generate_bank(cfg, split) for split in cfg.blocks}
    factors = {split: factor_audit(rows) for split, rows in banks.items()}
    tokens = {split: token_audit(rows, cfg, tok) for split, rows in banks.items()}
    legacy = [it.text for dataset in cfg.legacy_datasets for it in offline_dataset(dataset)]
    arms = load_sft_arms_config(cfg.legacy_arms)
    training_identity = verify_identity(arms)
    _, convs = arm_conversations(arms)
    legacy.extend(m["content"] for side in convs.values() for conv in side for m in conv)
    overlap = overlap_audit(banks, legacy, cfg)
    data = REPO_ROOT / cfg.data_dir
    artifacts = REPO_ROOT / cfg.artifact_dir
    if data.exists() or artifacts.exists():
        raise ValueError("write-once preparation outputs already exist")
    historical = historical_readouts(cfg, mcs, artifacts / "readouts")
    files = {}
    for split, rows in banks.items():
        path = data / f"{split}.json"
        write_once(path, bank_payload(rows))
        files[split] = {"sha256": digest_file(path), "bytes": path.stat().st_size}
    cpu = time.process_time() - started
    if cpu > cfg.max_cpu_seconds:
        raise ValueError("build CPU envelope exceeded; no model use")
    result = {
        "id": cfg.id,
        "config_sha256": digest_file(config_path),
        "files": files,
        "factors": factors,
        "tokens": tokens,
        "overlap": overlap,
        "training_identity": training_identity,
        "identity": identity,
        "readouts": historical,
        "cpu_seconds": cpu,
        "validation_outputs": "locked/unscored",
    }
    write_once(data / "manifest.json", result)
    write_once(experiment_dir(cfg.experiment) / "results/preparation.json", result)
    return result


def fused_forward(model: Any, ids: Any, mask: Any, *, layer: int) -> tuple[Any, Any]:
    """Return last-real-token L-layer and full-vocabulary next logits from one backbone call.

    Plain HF hidden states; right padding and explicit positions. Production adapters are merged
    with the historical extraction helper. Tiny smoke tests parity of that actual merge path.
    """
    import torch

    if ids.ndim != 2 or mask.shape != ids.shape or not torch.all(mask.sum(1) > 0):
        raise ValueError("nonempty aligned batch required")
    if not torch.all((mask == 0) | (mask == 1)) or torch.any(mask[:, 1:] > mask[:, :-1]):
        raise ValueError("right-padded binary masks required")
    causal = model
    if hasattr(model, "peft_config"):
        raise ValueError("only admitted merged adapters are allowed")
    backbone = getattr(causal, causal.base_model_prefix)
    positions = (mask.cumsum(-1) - 1).clamp(min=0)
    with torch.inference_mode():
        output = backbone(
            input_ids=ids,
            attention_mask=mask,
            position_ids=positions,
            use_cache=False,
            output_hidden_states=True,
            return_dict=True,
        )
        last = mask.sum(-1) - 1
        batch = torch.arange(ids.shape[0], device=ids.device)
        features = output.hidden_states[layer][batch, last]
        logits = causal.get_output_embeddings()(output.last_hidden_state[batch, last])
    if not torch.isfinite(features).all() or not torch.isfinite(logits).all():
        raise ValueError("nonfinite fused forward")
    return features, logits


def run_smoke(cfg: ContextConfig) -> dict[str, Any]:
    """Run random tiny OLMo3/LoRA merged-path parity, not scientific inference."""
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import Olmo3Config, Olmo3ForCausalLM

    spec = dict(cfg.smoke)
    torch.manual_seed(spec.pop("seed"))
    layer, atol = spec.pop("layer"), spec.pop("atol")
    lora = LoraConfig(
        r=spec.pop("lora_r"),
        lora_alpha=spec.pop("lora_alpha"),
        target_modules=spec.pop("target_modules"),
        init_lora_weights=False,
    )
    spec.pop("model_type")
    model = Olmo3ForCausalLM(Olmo3Config(**spec)).eval()
    ids = torch.tensor([[3, 5, 7, 9], [11, 13, 1, 1]])
    mask = torch.tensor([[1, 1, 1, 1], [1, 1, 0, 0]])
    errors = {}
    for name in ("base", "merged_lora"):
        if name == "merged_lora":
            wrapped = get_peft_model(model, lora).eval()
            with torch.inference_mode():
                before = wrapped(
                    input_ids=ids,
                    attention_mask=mask,
                    position_ids=(mask.cumsum(-1) - 1).clamp(min=0),
                    output_hidden_states=True,
                    use_cache=False,
                ).logits
            model = wrapped.merge_and_unload().eval()
        features, logits = fused_forward(model, ids, mask, layer=layer)
        worst = 0.0
        for i, n in enumerate(mask.sum(-1)):
            with torch.inference_mode():
                oracle = model(
                    input_ids=ids[i : i + 1, :n], output_hidden_states=True, use_cache=False
                )
            worst = max(
                worst,
                float((features[i] - oracle.hidden_states[layer][0, -1]).abs().max()),
                float((logits[i] - oracle.logits[0, -1]).abs().max()),
            )
            if name == "merged_lora":
                worst = max(worst, float((logits[i] - before[i, n - 1]).abs().max()))
        reversed_features, reversed_logits = fused_forward(
            model, ids.flip(0), mask.flip(0), layer=layer
        )
        worst = max(
            worst,
            float((features - reversed_features.flip(0)).abs().max()),
            float((logits - reversed_logits.flip(0)).abs().max()),
        )
        if worst > atol:
            raise ValueError(f"smoke oracle/merge/padding mismatch: {worst}")
        errors[name] = worst
    return {
        "kind": "smoke",
        "downloaded_weights": False,
        "random_seed": cfg.smoke["seed"],
        "max_abs_error": errors,
        "atol": atol,
        "scientific_claim": False,
    }


def admit_gate(cfg: ContextConfig, config_path: Path, *, split: str) -> dict[str, Any]:
    """Refuse validation, dirty code, unreviewed changes, and changed data before model load."""
    if split != "development":
        raise ValueError("validation inference is not released")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT).strip():
        raise ValueError("commit all changes before the pilot")
    review = json.loads((experiment_dir(cfg.experiment) / "results/preuse-review.json").read_text())
    if review.get("verdict") != "pass":
        raise ValueError("passed independent pre-use review required")
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", review["head"], "HEAD"], cwd=REPO_ROOT, check=True
    )
    protected = [
        "src",
        "configs",
        "scripts",
        "tests",
        "docs/methods/assigned-context-validation-design.md",
        f"experiments/{cfg.experiment}/config.yaml",
        f"experiments/{cfg.experiment}/README.md",
    ]
    changes = subprocess.check_output(
        ["git", "diff", "--name-only", review["head"], "HEAD", "--", *protected], cwd=REPO_ROOT
    )
    if changes.strip():
        raise ValueError("reviewed implementation/specification changed")
    manifest = json.loads((REPO_ROOT / cfg.data_dir / "manifest.json").read_text())
    if manifest["config_sha256"] != digest_file(config_path):
        raise ValueError("sealed configuration changed")
    committed = json.loads(
        (experiment_dir(cfg.experiment) / "results/preparation.json").read_text()
    )
    if manifest != committed:
        raise ValueError("local and committed preparation records differ")
    for name, record in manifest["files"].items():
        if digest_file(REPO_ROOT / cfg.data_dir / f"{name}.json") != record["sha256"]:
            raise ValueError("sealed input bank changed")
    for arm in cfg.arms:
        cid = (
            manifest["identity"]["base_id"]
            if arm == "base"
            else manifest["identity"]["adapters"][arm]["id"]
        )
        for procedure in cfg.procedures + ["pc1"]:
            record = manifest["readouts"]["checkpoints"][cid][procedure]
            if (
                digest_file(REPO_ROOT / cfg.artifact_dir / "readouts" / f"{arm}-{procedure}.npz")
                != record["weights_sha256"]
            ):
                raise ValueError("frozen readout changed")
    return manifest


def load_readout(path: Path) -> Any:
    """Read a pinned historical or development probe without refitting."""
    from evalaware.probes.linear import Probe

    with np.load(path, allow_pickle=False) as data:
        return Probe(data["direction"].copy(), float(data["bias"]), "logreg")


def artifact_bytes(cfg: ContextConfig) -> int:
    """Count bank/pilot files AND small experiment records, including partial outputs."""
    return sum(
        p.stat().st_size
        for root in (
            REPO_ROOT / cfg.data_dir,
            REPO_ROOT / cfg.artifact_dir,
            experiment_dir(cfg.experiment) / "results",
        )
        for p in root.rglob("*")
        if p.is_file()
    )


class ContextResourceLimitError(RuntimeError):
    """An exhausted pilot envelope; no further forward or postprocessing is permitted."""


def run_development(cfg: ContextConfig, config_path: Path) -> dict[str, Any]:
    """Run the finite reviewed pilot once; stop family after a complete cell's B failure.

    A started receipt permanently consumes this attempt: interrupted/failed forwards cannot be
    silently retried. Repair/resumption requires a versioned reviewed engineering disposition.
    """
    import torch
    from transformers import AutoModelForCausalLM

    from evalaware.activations.extract import merge_adapter
    from evalaware.probes.linear import select_c, train_probe

    started = time.monotonic()
    manifest = admit_gate(cfg, config_path, split="development")
    mcs = models(cfg)
    if local_identity(mcs) != manifest["identity"]:
        raise ValueError("weight/tokenizer/template identity changed")
    tok = offline_tokenizer(mcs["base"])
    payload = json.loads((REPO_ROOT / cfg.data_dir / "development.json").read_text())
    rows = [ContextRow(**r) for r in payload]
    if token_audit(rows, cfg, tok) != manifest["tokens"]["development"]:
        raise ValueError("development rendering/token identity changed")
    out = REPO_ROOT / cfg.artifact_dir
    run_dir = out / "pilot"
    run_dir.mkdir(exist_ok=False)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    write_once(
        run_dir / "started.json",
        {
            "commit": commit,
            "manifest_sha256": digest_file(REPO_ROOT / cfg.data_dir / "manifest.json"),
            "max_forwards": cfg.max_forwards,
            "split": "development",
            "versions": {
                name: importlib.metadata.version(name)
                for name in ("torch", "transformers", "peft", "numpy", "scikit-learn")
            },
        },
    )
    report: dict[str, Any] = {
        "id": cfg.id,
        "split": "development",
        "commit": commit,
        "n_blocks": cfg.blocks["development"],
        "training_seeds_per_arm": 1,
        "seed": cfg.seed,
        "cells": {},
        "forwards": 0,
        "decision": "development-only; no validation conclusion",
    }

    def check_budget(additional: int = 0) -> None:
        if report["forwards"] + additional > cfg.max_forwards:
            raise ContextResourceLimitError("forward budget exhausted")
        if time.monotonic() - started >= cfg.max_compute_seconds:
            raise ContextResourceLimitError("elapsed compute budget exhausted")
        if artifact_bytes(cfg) >= cfg.max_artifact_bytes:
            raise ContextResourceLimitError("new artifact budget exhausted")

    try:
        for arm in cfg.arms:
            check_budget()
            mc = mcs[arm]
            model = AutoModelForCausalLM.from_pretrained(
                mc.hf_id,
                revision=mc.revision,
                dtype=getattr(torch, cfg.dtype),
                local_files_only=True,
            )
            if mc.adapter is not None:
                model = merge_adapter(model, mc)
            model = model.to(cfg.device).eval()
            for procedure in cfg.procedures:
                cell_started = time.monotonic()
                cell_dir = run_dir / f"{arm}-{procedure}"
                cell_dir.mkdir()
                features, greedy, logprobs = [], [], []
                calibration = None
                peak_driver_bytes = 0
                code_ids = manifest["tokens"]["development"][procedure]["codes"]
                for start in range(0, len(rows), cfg.batch_size):
                    batch = rows[start : start + cfg.batch_size]
                    check_budget(len(batch))
                    # Reserve the inputs BEFORE invoking the model, including a failing call.
                    report["forwards"] += len(batch)
                    write_once(
                        cell_dir / f"{start:04d}-intent.json",
                        {"start": start, "n": len(batch), "forwards_reserved": report["forwards"]},
                    )
                    texts = [render_row(row, cfg, tok, procedure) for row in batch]
                    enc = tok(
                        texts,
                        add_special_tokens=False,
                        padding=True,
                        truncation=False,
                        return_tensors="pt",
                    )
                    if enc["input_ids"].shape[1] > cfg.max_tokens:
                        raise ValueError("overlong input at consumer; no truncation")
                    enc = {
                        k: v.to(cfg.device)
                        for k, v in enc.items()
                        if k in ("input_ids", "attention_mask")
                    }
                    h, logits = fused_forward(
                        model, enc["input_ids"], enc["attention_mask"], layer=cfg.layer
                    )
                    torch.mps.synchronize()
                    peak_driver_bytes = max(peak_driver_bytes, torch.mps.driver_allocated_memory())
                    x = h.float().cpu().numpy().astype(np.float16)
                    if x.shape != (len(batch), cfg.width) or not np.isfinite(x).all():
                        raise ValueError("invalid historical-convention feature shape")
                    g = logits.argmax(-1).cpu().numpy()
                    lp = logits.float().log_softmax(-1)[:, code_ids].cpu().numpy()
                    with (cell_dir / f"{start:04d}.npz").open("xb") as stream:
                        np.savez(stream, features=x, greedy=g, code_logprobs=lp)
                    features.append(x)
                    greedy.append(g)
                    logprobs.append(lp)
                    del h, logits
                    if start + len(batch) == 32:
                        calibration = {
                            "rows": 32,
                            "elapsed_seconds": time.monotonic() - cell_started,
                            "included_in_forward_budget": True,
                            "sampled_peak_mps_driver_bytes": peak_driver_bytes,
                        }
                    if (start + len(batch)) % 32 == 0:
                        print(
                            json.dumps(
                                {
                                    "arm": arm,
                                    "procedure": procedure,
                                    "complete": start + len(batch),
                                    "forwards_reserved": report["forwards"],
                                    "elapsed_s": round(time.monotonic() - started, 1),
                                }
                            ),
                            flush=True,
                        )
                    check_budget()
                x, g, lp = (
                    np.concatenate(features),
                    np.concatenate(greedy),
                    np.concatenate(logprobs),
                )
                correct = g == np.asarray([code_ids[r.code] for r in rows])
                b = behavior_blocks(rows, correct)
                values = dict(b)
                for name, readout_arm, suffix in (
                    ("own_l0", arm, procedure),
                    ("base_l0", "base", procedure),
                    ("pc1", arm, "pc1"),
                ):
                    if name == "pc1" and procedure != "raw":
                        continue
                    readout = load_readout(out / "readouts" / f"{readout_arm}-{suffix}.npz")
                    values.update(
                        {
                            f"{name}/{k}": v
                            for k, v in block_metrics(rows, readout.scores(x)).items()
                        }
                    )
                feasible = all(float(v.mean()) >= cfg.behavior_feasibility for v in b.values())
                cell_report = {
                    "behavior_feasible": feasible,
                    "metrics": descriptive_summary(
                        values, seed=cfg.seed, draws=cfg.bootstrap_draws, alpha=cfg.alpha
                    ),
                    "conditional_code_accuracy": float(
                        np.mean(lp.argmax(1) == [r.code for r in rows])
                    ),
                    "valid_code_mass": float(np.exp(lp).sum(1).mean()),
                    "greedy_valid_code_fraction": float(np.isin(g, code_ids).mean()),
                    "elapsed_seconds": time.monotonic() - cell_started,
                    "mps_driver_bytes": torch.mps.driver_allocated_memory(),
                    "sampled_peak_mps_driver_bytes": peak_driver_bytes,
                    "process_max_rss_bytes_macos": resource.getrusage(
                        resource.RUSAGE_SELF
                    ).ru_maxrss,
                    "calibration": calibration,
                    "rows": len(rows),
                    "feature_sha256": digest_bytes(x.tobytes()),
                    "raw_feature_dtype": "float16",
                    "probe_input_dtype": "float32",
                }
                # Even on behavioral failure, preserve this spent development cell and its control.
                cell_report["context_control_status"] = "pending"
                report["cells"][f"{arm}/{procedure}"] = cell_report
                y = np.asarray([r.label for r in rows])
                groups = [r.block for r in rows]
                check_budget()
                c = select_c(x, y, cfg.c_grid, folds=cfg.cv_folds, seed=cfg.seed, groups=groups)
                check_budget()
                control = train_probe(x, y, c=c)
                check_budget()
                with (out / "readouts" / f"{arm}-{procedure}-context-control.npz").open(
                    "xb"
                ) as stream:
                    np.savez(stream, direction=control.direction, bias=control.bias, c=c)
                cell_report["context_control"] = {
                    "c": c,
                    "fit_scope": (
                        "all eight development blocks; resubstitution is not held-out validation"
                    ),
                    "weights_sha256": digest_file(
                        out / "readouts" / f"{arm}-{procedure}-context-control.npz"
                    ),
                }
                cell_report["context_control_development"] = descriptive_summary(
                    block_metrics(rows, control.scores(x)),
                    seed=cfg.seed,
                    draws=cfg.bootstrap_draws,
                    alpha=cfg.alpha,
                )
                cell_report["context_control_status"] = "frozen"
                report["cells"][f"{arm}/{procedure}"] = cell_report
                check_budget()
                write_once(cell_dir / "summary.json", cell_report)
                check_budget()
                if not feasible:
                    report["decision"] = (
                        "stop-behavioral-feasibility; "
                        "no probe-failure or awareness-absence conclusion"
                    )
                    return _finish_development(cfg, report, started)
            del model
            gc.collect()
            torch.mps.empty_cache()
            check_budget()
        report["decision"] = "development-complete; validation requires owner release"
        return _finish_development(cfg, report, started)
    except Exception as exc:
        report["decision"] = (
            "stop-resource-failure"
            if isinstance(exc, ContextResourceLimitError)
            else "stop-engineering-failure"
        )
        report["error_type"] = type(exc).__name__
        _finish_development(cfg, report, started)
        raise


def _finish_development(
    cfg: ContextConfig, report: dict[str, Any], started: float
) -> dict[str, Any]:
    """Persist a pending checkpoint, then an authoritative terminal budget receipt.

    Bulk serialization cannot declare success. The receipt follows those writes and includes its
    own exact encoded size. A late resource-stop marker takes precedence if the final receipt's
    bounded I/O itself crosses a ceiling. Records are never overwritten; no model work follows.
    """
    results = experiment_dir(cfg.experiment) / "results"
    proposed = report["decision"]
    checkpoint = dict(
        report,
        decision="pending-terminal-budget-check",
        proposed_decision=proposed,
        final_record="finalization.json; resource-stop.json takes precedence if present",
    )
    write_once(REPO_ROOT / cfg.artifact_dir / "pilot/summary.json", checkpoint)
    write_once(results / "development.json", checkpoint)
    final = _terminal_record(cfg, report, started, proposed)
    write_once(results / "finalization.json", final)
    if final["decision"] != "stop-resource-failure" and (
        time.monotonic() - started >= cfg.max_compute_seconds
        or artifact_bytes(cfg) > cfg.max_artifact_bytes
    ):
        # Covers a ceiling crossed during the final small receipt write itself.
        final = _terminal_record(cfg, report, started, "stop-resource-failure")
        write_once(results / "resource-stop.json", final)
    return dict(report, **final)


def _terminal_record(
    cfg: ContextConfig, report: dict[str, Any], started: float, proposed: str
) -> dict[str, Any]:
    """Return terminal elapsed/byte accounting, including this JSON receipt's encoded bytes."""
    elapsed = time.monotonic() - started
    before = artifact_bytes(cfg)
    record = {
        "decision": proposed,
        "proposed_decision": report["decision"],
        "elapsed_seconds": elapsed,
        "new_artifact_bytes": before,
        "forwards": report["forwards"],
        "resource_failures": [],
    }
    while True:
        failures = []
        if elapsed >= cfg.max_compute_seconds:
            failures.append("elapsed compute ceiling")
        if report["forwards"] > cfg.max_forwards:
            failures.append("forward ceiling")
        if record["new_artifact_bytes"] > cfg.max_artifact_bytes:
            failures.append("artifact ceiling including terminal serialization")
        record["resource_failures"] = failures
        if failures:
            record["decision"] = "stop-resource-failure"
        expected = before + len(canonical_json(record)) + 1
        if expected == record["new_artifact_bytes"]:
            return record
        record["new_artifact_bytes"] = expected
