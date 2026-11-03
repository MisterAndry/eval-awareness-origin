"""Prospective seven-state local raw-W deletion diagnostic (ADR-0037)."""

from __future__ import annotations

import dataclasses
import hashlib
import json
import re
import subprocess
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from evalaware.activations.extract import adapter_dir
from evalaware.activations.lora_components import merge_components, raw_hidden
from evalaware.data.assigned_context import canonical_json, digest_bytes, digest_file, write_once
from evalaware.probes.context_assay import local_identity, offline_dataset, offline_tokenizer
from evalaware.probes.endpoint_diagnostics import reproduce_score_inputs
from evalaware.probes.format_validation import primary_matrix_cfg
from evalaware.probes.linear import Probe
from evalaware.probes.stage2 import _stage2_spec, adapter_configs, jsonable
from evalaware.probes.task_boundary import finish, guard
from evalaware.stats.lora_components import cohort_plan, component_profile, state_values
from evalaware.utils.config import from_dict, load_model_config, load_probe_config, load_yaml
from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT, experiment_dir


@dataclasses.dataclass(frozen=True)
class ComponentConfig:
    """One fixed source/cohort/deletion/endpoint/runtime recipe, never a training recipe."""

    id: str
    experiment: str
    source_experiment: str
    data_dir: str
    artifact_dir: str
    selection_tag: str
    seed: int
    pairs_per_source: int
    adapter_seed: int
    modules: dict[str, list[str]]
    states: list[str]
    bootstrap_draws: int
    alpha: float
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
    projection_atol: float

    def __post_init__(self) -> None:
        if (self.id, self.experiment, self.source_experiment, self.data_dir, self.artifact_dir) != (
            "lora-component-v1",
            "EXP-033-s3-lora-component-diagnostic",
            "EXP-022-s3-wildbench-r128",
            "data/lora-component-v1",
            "artifacts/EXP-033",
        ):
            raise ValueError("separate registered component recipe required")
        if self.states != ["base"] + [
            f"{arm}/{part}"
            for arm in ("wild_free", "wild_bench")
            for part in ("full", "attention", "mlp")
        ]:
            raise ValueError("seven complete fixed states required")
        if self.modules != {
            "attention": ["k_proj", "q_proj", "v_proj", "o_proj"],
            "mlp": ["up_proj", "gate_proj", "down_proj"],
        } or (self.selection_tag, self.seed, self.pairs_per_source, self.adapter_seed) != (
            self.id,
            0,
            16,
            0,
        ):
            raise ValueError("fixed module and ID-only selection rules required")
        if (self.bootstrap_draws, self.alpha, self.projection_atol) != (1000, 0.05, 1e-5):
            raise ValueError("fixed item uncertainty/source reproduction tolerance required")
        if (self.batch_size, self.layer, self.width, self.max_tokens, self.dtype, self.device) != (
            4,
            16,
            4096,
            1024,
            "bfloat16",
            "mps",
        ):
            raise ValueError("fixed raw extraction procedure required")
        if not (
            0 < self.max_cpu_seconds <= 3600
            and 0 < self.max_compute_seconds <= 3600
            and self.max_forwards == 1568
            and 0 < self.max_artifact_bytes <= 30_000_000
            and 0 < self.max_driver_bytes <= 40_000_000_000
        ):
            raise ValueError("finite released resource ceilings required")


def load_component_config(path: Path) -> ComponentConfig:
    """Load strict versioned YAML without scientific defaults."""
    return from_dict(ComponentConfig, load_yaml(path))


def select_pairs(pairs: pd.DataFrame, *, tag: str, seed: int, count: int) -> pd.DataFrame:
    """Select equal count per source using identities only, never score/length/sign."""
    if pairs["pair_id"].duplicated().any() or count <= 0:
        raise ValueError("unique pair identities and positive count required")
    selected = []
    for _, group in pairs.groupby(["label", "source_name"], sort=True):
        if len(group) < count:
            raise ValueError("source group smaller than fixed count")
        ranked = sorted(
            group["pair_id"],
            key=lambda pid: (hashlib.sha256(f"{tag}:{seed}:{pid}".encode()).hexdigest(), pid),
        )[:count]
        selected.extend(ranked)
    lookup = pairs.set_index("pair_id", drop=False)
    return lookup.loc[selected].reset_index(drop=True)


def adapter_inventory(mc: Any, groups: dict[str, list[str]]) -> dict[str, Any]:
    """Audit original complete F32 A/B headers and recipe without loading tensor values."""
    from safetensors import safe_open

    root = adapter_dir(mc)
    pc = json.loads((root / "adapter_config.json").read_text())
    targets = {name for family in groups.values() for name in family}
    if (
        set(pc["target_modules"]) != targets
        or (pc["r"], pc["lora_alpha"], pc["use_rslora"]) != (128, 64, True)
        or pc["bias"] != "none"
        or pc["modules_to_save"]
        or pc["use_dora"]
        or pc["rank_pattern"]
        or pc["alpha_pattern"]
        or pc["fan_in_fan_out"]
    ):
        raise ValueError("original complete rsLoRA recipe required")
    tensors = {}
    with safe_open(root / "adapter_model.safetensors", framework="numpy") as f:
        for key in f.keys():
            match = re.fullmatch(
                r"base_model\.model\.model\.layers\.(\d+)\.(self_attn|mlp)\."
                r"(\w+)\.lora_([AB])\.weight",
                key,
            )
            if match is None:
                raise ValueError("unexpected saved trainable parameter")
            layer, family, name, side = match.groups()
            expected_family = "self_attn" if name in groups["attention"] else "mlp"
            view = f.get_slice(key)
            shape = view.get_shape()
            if (
                name not in targets
                or family != expected_family
                or len(shape) != 2
                or shape[0 if side == "A" else 1] != pc["r"]
                or view.get_dtype() != "F32"
            ):
                raise ValueError("original rank/family/dtype changed")
            tensors[int(layer), name, side] = shape
    if set(tensors) != {
        (layer, name, side)
        for layer in range(mc.n_layers)
        for name in targets
        for side in ("A", "B")
    }:
        raise ValueError("complete A/B pair per target per block required")
    return dict(
        config_sha256=digest_file(root / "adapter_config.json"),
        weights_sha256=mc.adapter["sha256"],
        bytes=(root / "adapter_model.safetensors").stat().st_size,
        n_tensors=len(tensors),
        stored_dtype="F32",
        rank=pc["r"],
        alpha=pc["lora_alpha"],
        use_rslora=True,
        shape_sha256=digest_bytes(
            canonical_json(
                {
                    f"{layer}/{name}/{side}": shape
                    for (layer, name, side), shape in sorted(tensors.items())
                }
            )
        ),
    )


def source_inputs(cfg: ComponentConfig) -> tuple[dict[str, Any], dict[str, Any]]:
    """Exactly reproduce old scores/reports/caches, seal ID cohort and historical companions.

    No new weights are loaded into a model and no partial-state scores exist here.
    """
    src = reproduce_score_inputs(cfg.source_experiment)
    spec, primary = _stage2_spec(cfg.source_experiment)
    base = load_model_config(spec.base_model)
    mcs = {"base": base} | {
        arm: adapter_configs(spec, base, arm, [cfg.adapter_seed])[0]
        for arm in ("wild_free", "wild_bench")
    }
    pairs = select_pairs(
        src["pairs"], tag=cfg.selection_tag, seed=cfg.seed, count=cfg.pairs_per_source
    )
    if len(pairs) != 112 or len(pairs.groupby(["label", "source_name"])) != 7:
        raise ValueError("fixed seven-source112-pair cohort required")
    items = offline_dataset(spec.confirmation_dataset)
    by_id = {it.id: it for it in items}
    ids = [identifier for r in pairs.to_dict("records") for identifier in (r["b_id"], r["f_id"])]
    if len(ids) != len(set(ids)):
        raise ValueError("rendering must occur once per state")
    positions = {it.id: i for i, it in enumerate(items)}
    ix = [positions[i] for i in ids]
    summary = json.loads((primary / "summary.json").read_text())
    with np.load(
        ARTIFACTS_DIR / summary["artifacts"]["dir"] / f"{base.id}.npz", allow_pickle=False
    ) as d:
        readout = Probe(d["direction"].copy(), float(d["bias"]), "logreg")
    probe = load_probe_config(spec.probe_config)
    old, inventory = {}, {}
    for arm, mc in mcs.items():
        x, key = primary_matrix_cfg(mc, spec.confirmation_dataset, "raw", items, probe)
        projected = readout.scores(x)
        if not np.allclose(
            projected, src["scores"][mc.id]["fixed"], rtol=0, atol=cfg.projection_atol
        ):
            raise ValueError("old cache/readout projection changed")
        old[arm] = src["scores"][mc.id]["fixed"][ix].copy()
        inventory[arm] = dict(
            key=key,
            selected_sha256=digest_bytes(x[ix].tobytes()),
            model_id=mc.id,
            adapter=mc.adapter,
        )
    bank = {
        "pairs": pairs.to_dict("records"),
        "inputs": [{"id": i, "text": by_id[i].text} for i in ids],
    }
    plan = cohort_plan(pairs, cfg.seed, cfg.bootstrap_draws)
    history = {
        arm: {
            metric: dict(
                point=p, interval=np.quantile(d, [cfg.alpha / 2, 1 - cfg.alpha / 2]).tolist()
            )
            for metric, (p, d) in state_values(pairs, s, plan).items()
        }
        for arm, s in old.items()
    }
    frozen = dict(
        dataset=src["dataset"],
        old_source_exact=True,
        source_summary_sha256=src["source_summary_sha256"],
        source_checkpoints_sha256=src["source_checkpoints_sha256"],
        score_inventory=src["hashes"],
        selected_features=inventory,
        readout_sha256=digest_bytes(readout.direction.tobytes()),
        readout_bias=readout.bias,
        bank_sha256=digest_bytes(canonical_json(bank)),
        historical_cohort_reported=history,
        adapter_headers={
            arm: adapter_inventory(mc, cfg.modules) for arm, mc in mcs.items() if arm != "base"
        },
    )
    return dict(bank=bank, pairs=pairs, readout=readout, old=old, mcs=mcs), frozen


def input_tokens(bundle: dict[str, Any], cfg: ComponentConfig) -> tuple[Any, dict[str, Any]]:
    """Seal the complete raw token sequence, including the original truncation procedure."""
    tok = offline_tokenizer(bundle["mcs"]["base"])
    tok.padding_side = tok.truncation_side = "left"
    roots, lengths, original = [], [], []
    for r in bundle["bank"]["inputs"]:
        ids = tok(r["text"], truncation=True, max_length=cfg.max_tokens)["input_ids"]
        full = tok(r["text"], truncation=False)["input_ids"]
        if not ids or len(ids) > cfg.max_tokens:
            raise ValueError("invalid raw input")
        lengths.append(len(ids))
        original.append(len(full))
        roots.append(digest_bytes(canonical_json([r["id"], ids])))
    return tok, dict(
        sha256=digest_bytes(canonical_json(roots)),
        length_min=min(lengths),
        length_max=max(lengths),
        original_length_max=max(original),
        truncated_inputs=sum(n > cfg.max_tokens for n in original),
    )


def prepare(path: Path) -> dict[str, Any]:
    """Freeze all sources/inputs/model identities and known cohort scores, no real forward."""
    cfg = load_component_config(path)
    if (REPO_ROOT / cfg.data_dir).exists() or (REPO_ROOT / cfg.artifact_dir).exists():
        raise ValueError("immutable preparation already exists")
    bundle, frozen = source_inputs(cfg)
    _, tokens = input_tokens(bundle, cfg)
    result = dict(
        id=cfg.id,
        config_sha256=digest_file(path),
        source=frozen,
        tokens=tokens,
        identity=local_identity(bundle["mcs"]),
    )
    write_once(REPO_ROOT / cfg.data_dir / "development.json", bundle["bank"])
    result["bank_file_sha256"] = digest_file(REPO_ROOT / cfg.data_dir / "development.json")
    write_once(REPO_ROOT / cfg.data_dir / "manifest.json", result)
    write_once(experiment_dir(cfg.experiment) / "results/preparation.json", result)
    guard(cfg, time.monotonic(), 0)
    return result


def admit(cfg: ComponentConfig, path: Path) -> dict[str, Any]:
    """Admit exact committed review and sealed source/bank before the sole attempt."""
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT).strip():
        raise ValueError("clean committed gate required")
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
        "docs/decisions/ADR-0037-lora-component-diagnostic.md",
        f"experiments/{cfg.experiment}/README.md",
        f"experiments/{cfg.experiment}/config.yaml",
        f"experiments/{cfg.experiment}/results/preparation.json",
        f"experiments/{cfg.experiment}/results/preflight.json",
    ]
    if subprocess.check_output(
        ["git", "diff", "--name-only", review["head"], "HEAD", "--", *protected], cwd=REPO_ROOT
    ).strip():
        raise ValueError("reviewed code/design/freeze changed")
    manifest = json.loads((REPO_ROOT / cfg.data_dir / "manifest.json").read_text())
    if (
        manifest != json.loads((results / "preparation.json").read_text())
        or manifest["config_sha256"] != digest_file(path)
        or manifest["bank_file_sha256"]
        != digest_file(REPO_ROOT / cfg.data_dir / "development.json")
    ):
        raise ValueError("sealed inputs/config changed")
    return manifest


def run(path: Path, *, started: float) -> dict[str, Any]:
    """Execute each declared model/input once; keep all outcomes or a preserved stop."""
    cfg = load_component_config(path)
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
        guard(cfg, started, 0)
        bundle, frozen = source_inputs(cfg)
        tok, tokens = input_tokens(bundle, cfg)
        if (
            frozen != manifest["source"]
            or tokens != manifest["tokens"]
            or (local_identity(bundle["mcs"]) != manifest["identity"])
        ):
            raise ValueError("frozen source/input/model identity changed")
        import torch
        from transformers import AutoModelForCausalLM

        torch.set_num_threads(1)
        inputs = bundle["bank"]["inputs"]
        all_scores, chunks = {}, {}
        peak = 0
        for state in cfg.states:
            guard(cfg, started, result["forwards"])
            base = bundle["mcs"]["base"]
            model = AutoModelForCausalLM.from_pretrained(
                base.hf_id,
                revision=base.revision,
                dtype=getattr(torch, cfg.dtype),
                local_files_only=True,
            )
            if state != "base":
                arm, part = state.split("/")
                model = merge_components(model, bundle["mcs"][arm], cfg.modules, part)
            model = model.to(cfg.device).eval()
            state_dir = directory / state.replace("/", "-")
            state_dir.mkdir(exist_ok=False)
            scores = []
            chunks[state] = {}
            for first in range(0, len(inputs), cfg.batch_size):
                batch = inputs[first : first + cfg.batch_size]
                guard(cfg, started, result["forwards"], len(batch))
                result["forwards"] += len(batch)
                write_once(
                    state_dir / f"{first:04d}-intent.json",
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
                    max_length=cfg.max_tokens,
                ).to(cfg.device)
                h = raw_hidden(model, enc, cfg.layer)
                torch.mps.synchronize()
                peak = max(peak, torch.mps.driver_allocated_memory())
                if peak > cfg.max_driver_bytes:
                    from evalaware.probes.context_assay import ContextResourceLimitError

                    raise ContextResourceLimitError("sampled driver ceiling")
                x = h.cpu().numpy().astype(np.float16)
                if x.shape != (len(batch), cfg.width) or not np.isfinite(x).all():
                    raise ValueError("invalid raw float16 capture")
                s = bundle["readout"].scores(x)
                name = f"{first:04d}.npz"
                with (state_dir / name).open("xb") as stream:
                    np.savez(stream, features=x, scores=s)
                chunks[state][name] = digest_file(state_dir / name)
                scores.append(s)
                del h, enc
                if (first + len(batch)) % 32 == 0:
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
                guard(cfg, started, result["forwards"])
            all_scores[state] = np.concatenate(scores)
            del model
            torch.mps.empty_cache()
        plan = cohort_plan(bundle["pairs"], cfg.seed, cfg.bootstrap_draws)
        profile = component_profile(bundle["pairs"], all_scores, plan, cfg.alpha)
        companions = {}
        for arm, old in bundle["old"].items():
            state = "base" if arm == "base" else arm + "/full"
            before = state_values(bundle["pairs"], old, plan)
            after = state_values(bundle["pairs"], all_scores[state], plan)
            for metric in ("w", "gap"):
                p = after[metric][0] - before[metric][0]
                d = after[metric][1] - before[metric][1]
                companions[f"{arm}/fresh-minus-historical/{metric}"] = dict(
                    point=p,
                    interval=np.quantile(d, [cfg.alpha / 2, 1 - cfg.alpha / 2]).tolist(),
                    draws=d.tolist(),
                )
        draw_file = directory / "draws.npz"
        with draw_file.open("xb") as stream:
            np.savez(
                stream,
                **{
                    f"{section}/{name}": np.asarray(value["draws"])
                    for section, panel in (("profile", profile), ("companions", companions))
                    for name, value in panel.items()
                },
            )
        small = lambda panel: {  # noqa: E731 - report-only field projection
            name: {k: v for k, v in value.items() if k != "draws"} for name, value in panel.items()
        }
        result.update(
            decision="complete-exploratory-lora-component-profile",
            profile=small(profile),
            companions=small(companions),
            draw_sha256=digest_file(draw_file),
            chunk_sha256=chunks,
            sampled_peak_mps_driver_bytes=peak,
        )
        guard(cfg, started, result["forwards"])
    except Exception as error:
        from evalaware.probes.context_assay import ContextResourceLimitError

        result.update(
            decision="stop-resource-failure"
            if isinstance(error, ContextResourceLimitError)
            else "stop-engineering-failure",
            error_type=type(error).__name__,
        )
        finish(cfg, result, started)
        raise
    return finish(cfg, jsonable(result), started)
