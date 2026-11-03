"""Frozen remaining-seed replication using reviewed direction helpers (ADR-0039)."""

from __future__ import annotations

import dataclasses
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.activations.lora_components import raw_hidden
from evalaware.activations.lora_directions import NormMatchError, merge_direction, norm_match
from evalaware.data.assigned_context import canonical_json, digest_bytes, digest_file, write_once
from evalaware.probes.context_assay import (
    ContextResourceLimitError,
    local_identity,
    offline_dataset,
)
from evalaware.probes.direction_replay import replay_directions
from evalaware.probes.format_validation import primary_matrix_cfg
from evalaware.probes.lora_components import adapter_inventory, input_tokens
from evalaware.probes.lora_directions import (
    direction_guard,
    finish_direction,
    load_direction_config,
    max_rss_bytes,
)
from evalaware.probes.stage2 import _stage2_spec, adapter_configs, jsonable
from evalaware.stats.direction_replication import aggregate_direction_seeds
from evalaware.stats.lora_components import cohort_plan, state_values
from evalaware.stats.lora_directions import direction_profile
from evalaware.utils.config import from_dict, load_probe_config, load_yaml
from evalaware.utils.file_budget import ImmutableFileBudget
from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT, experiment_dir


@dataclasses.dataclass(frozen=True)
class ReplicationConfig:
    """Exact reused source, all remaining seeds and a finite two-hour local envelope."""

    id: str
    experiment: str
    source_config: str
    source_config_sha256: str
    source_result_sha256: dict[str, str]
    training_seeds: list[int]
    legacy_norm_module_order: list[str]
    data_dir: str
    artifact_dir: str
    max_cpu_seconds: float
    max_compute_seconds: float
    max_forwards: int
    max_artifact_bytes: int
    max_driver_bytes: int
    max_rss_bytes: int

    def __post_init__(self) -> None:
        if (self.id, self.experiment, self.source_config, self.data_dir, self.artifact_dir) != (
            "direction-seed-replication-v1",
            "EXP-035-s3-direction-seed-replication",
            "configs/probe/lora-direction.yaml",
            "data/direction-seed-replication-v1",
            "artifacts/EXP-035",
        ):
            raise ValueError("separate registered remaining-seed replication required")
        if self.training_seeds != [1, 2, 3, 4] or self.legacy_norm_module_order != [
            "q_proj",
            "k_proj",
            "v_proj",
            "o_proj",
            "gate_proj",
            "up_proj",
            "down_proj",
        ]:
            raise ValueError("all remaining seeds/frozen legacy traversal required")
        if set(self.source_result_sha256) != {
            "preparation",
            "development",
            "finalization",
            "postrun-selfcheck",
            "resource-preflight",
        }:
            raise ValueError("complete source replay pins required")
        if not (
            0 < self.max_cpu_seconds <= 7200
            and 0 < self.max_compute_seconds <= 7200
            and self.max_forwards == 18144
            and 0 < self.max_artifact_bytes <= 200_000_000
            and 0 < self.max_driver_bytes <= 40_000_000_000
            and 0 < self.max_rss_bytes <= 48_000_000_000
        ):
            raise ValueError("finite two-hour replication envelope required")


def load_replication_config(path: Path) -> ReplicationConfig:
    """Return strict YAML with exact source-recipe digest checked first."""
    cfg = from_dict(ReplicationConfig, load_yaml(path))
    if digest_file(REPO_ROOT / cfg.source_config) != cfg.source_config_sha256:
        raise ValueError("source direction recipe changed")
    return cfg


def states_for_seeds(seeds: list[int], controls: list[int]) -> list[str]:
    """Return common base followed by full-first complete arm/seed blocks."""
    return ["base"] + [
        f"seed{s}/{arm}/{part}"
        for s in seeds
        for arm in ("wild_free", "wild_bench")
        for part in ["full", "mirror"] + [f"reflect{i}" for i in controls]
    ]


def source_inputs(
    cfg: ReplicationConfig,
) -> tuple[Any, Any, dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Replay exact source, admit eight cached adapters and declare old cohort reports known."""
    source_cfg = load_direction_config(REPO_ROOT / cfg.source_config)
    core, bundle, frozen, source_scores, source_profile = replay_directions(
        REPO_ROOT / cfg.source_config, cfg.source_result_sha256, cfg.legacy_norm_module_order
    )
    spec, primary = _stage2_spec(core.source_experiment)
    base = bundle["mcs"]["base"]
    models = {"base": base}
    for arm in ("wild_free", "wild_bench"):
        for mc, seed in zip(
            adapter_configs(spec, base, arm, cfg.training_seeds), cfg.training_seeds, strict=True
        ):
            models[f"{arm}/seed{seed}"] = mc
    summary_path = primary / "summary.json"
    expected = frozen["source_chain"]["reproduction"]["original_source"]["source_summary_sha256"]
    if digest_file(summary_path) != expected:
        raise ValueError("original full-score summary changed")
    summary = json.loads(summary_path.read_text())
    items = offline_dataset(spec.confirmation_dataset)
    all_ids = [it.id for it in items]
    position = {identifier: i for i, identifier in enumerate(all_ids)}
    ix = [position[r["id"]] for r in bundle["bank"]["inputs"]]
    probe = load_probe_config(spec.probe_config)
    plan = cohort_plan(bundle["pairs"], core.seed, core.bootstrap_draws)
    cache_refs = {"base": source_scores["base"]}
    inventory = {}
    for alias, mc in models.items():
        if alias == "base":
            continue
        header = adapter_inventory(mc, core.modules)
        if (
            header["shape_sha256"]
            != frozen["source_chain"]["reproduction"]["original_source"]["adapter_headers"][
                "wild_free"
            ]["shape_sha256"]
        ):
            raise ValueError("new adapter shape/recipe differs")
        array = ARTIFACTS_DIR / summary["artifacts"]["dir"] / f"{mc.id}.npz"
        if digest_file(array) != summary["artifacts"]["sha256"][mc.id]:
            raise ValueError("known full-score archive changed")
        with np.load(array, allow_pickle=False) as data:
            if list(data["item_ids"]) != all_ids:
                raise ValueError("known full-score item order changed")
            scores = data["fixed/scores"].copy()
        x, key = primary_matrix_cfg(mc, spec.confirmation_dataset, "raw", items, probe)
        if not np.allclose(bundle["readout"].scores(x), scores, rtol=0, atol=core.projection_atol):
            raise ValueError("additional old cache projection differs")
        selected = scores[ix]
        cache_refs[alias + "/full"] = selected
        known = {
            metric: dict(
                point=p, interval=np.quantile(d, [core.alpha / 2, 1 - core.alpha / 2]).tolist()
            )
            for metric, (p, d) in state_values(bundle["pairs"], selected, plan).items()
        }
        inventory[alias] = dict(
            model_id=mc.id,
            header=header,
            cache_key=key,
            selected_feature_sha256=digest_bytes(x[ix].tobytes()),
            selected_score_sha256=digest_bytes(selected.tobytes()),
            score_archive_sha256=digest_file(array),
            known_full_cohort=known,
        )
    bundle.update(
        replication_models=models,
        replication_cache_refs=cache_refs,
        source_seed0_profile=source_profile,
    )
    return (
        source_cfg,
        core,
        bundle,
        dict(source_replay=frozen, additional_models=inventory),
        source_profile,
    )


def prepare(path: Path) -> dict[str, Any]:
    """Freeze all source/remaining-seed/cache/token/model evidence before new controls."""
    cfg = load_replication_config(path)
    if (REPO_ROOT / cfg.data_dir).exists() or (REPO_ROOT / cfg.artifact_dir).exists():
        raise ValueError("immutable replication preparation already exists")
    _, _, bundle, frozen, _ = source_inputs(cfg)
    result = dict(
        id=cfg.id,
        config_sha256=digest_file(path),
        source=frozen,
        identity=local_identity(bundle["replication_models"]),
    )
    write_once(REPO_ROOT / cfg.data_dir / "development.json", bundle["bank"])
    result["bank_sha256"] = digest_file(REPO_ROOT / cfg.data_dir / "development.json")
    write_once(REPO_ROOT / cfg.data_dir / "manifest.json", result)
    write_once(experiment_dir(cfg.experiment) / "results/preparation.json", result)
    direction_guard(cfg, time.monotonic(), 0)
    return result


def admit(cfg: ReplicationConfig, path: Path) -> dict[str, Any]:
    """Require exact committed pre-use gate and immutable input/source recipe."""
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT).strip():
        raise ValueError("clean committed replication gate required")
    root = experiment_dir(cfg.experiment) / "results"
    review = json.loads((root / "preuse-review.json").read_text())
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
        "docs/decisions/ADR-0039-direction-seed-replication.md",
        f"experiments/{cfg.experiment}/README.md",
        f"experiments/{cfg.experiment}/config.yaml",
        f"experiments/{cfg.experiment}/results/preparation.json",
    ]
    if subprocess.check_output(
        ["git", "diff", "--name-only", review["head"], "HEAD", "--", *protected], cwd=REPO_ROOT
    ).strip():
        raise ValueError("reviewed code/design/source freeze changed")
    manifest = json.loads((REPO_ROOT / cfg.data_dir / "manifest.json").read_text())
    if (
        manifest != json.loads((root / "preparation.json").read_text())
        or manifest["config_sha256"] != digest_file(path)
        or manifest["bank_sha256"] != digest_file(REPO_ROOT / cfg.data_dir / "development.json")
    ):
        raise ValueError("sealed recipe/bank/source changed")
    return manifest


def run(path: Path, *, started: float) -> dict[str, Any]:
    """Execute all81states once, then report per-seed and paired seed/item aggregates."""
    cfg = load_replication_config(path)
    manifest = admit(cfg, path)
    directory = REPO_ROOT / cfg.artifact_dir / "pilot"
    directory.mkdir(parents=True, exist_ok=False)
    ledger = ImmutableFileBudget(
        [
            REPO_ROOT / cfg.data_dir,
            REPO_ROOT / cfg.artifact_dir,
            experiment_dir(cfg.experiment) / "results",
        ]
    )

    def write(path: Path, value: Any) -> None:
        write_once(path, value)
        ledger.record(path)

    def budget(additional: int = 0) -> None:
        direction_guard(cfg, started, result["forwards"], additional, bytes_used=ledger.total)

    result = dict(
        id=cfg.id,
        forwards=0,
        decision="incomplete-technical-stop",
        pid=os.getpid(),
        commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True
        ).strip(),
    )
    write(directory / "started.json", result)
    try:
        budget()
        source_cfg, core, bundle, frozen, known_profile = source_inputs(cfg)
        tok, tokens = input_tokens(bundle, core)
        if (
            frozen != manifest["source"]
            or tokens != frozen["source_replay"]["source_chain"]["reproduction"]["tokens"]
            or local_identity(bundle["replication_models"]) != manifest["identity"]
        ):
            raise ValueError("source/cache/input/model identities changed")
        import torch
        from transformers import AutoModelForCausalLM

        torch.set_num_threads(1)
        inputs = bundle["bank"]["inputs"]
        scores, chunks, audit_hashes, references = {}, {}, {}, {}
        peak = 0
        for state in states_for_seeds(cfg.training_seeds, source_cfg.control_seeds):
            budget()
            sd = directory / state.replace("/", "-")
            sd.mkdir(exist_ok=False)
            write(sd / "load-intent.json", dict(state=state, forwards_so_far=result["forwards"]))
            base = bundle["replication_models"]["base"]
            model = AutoModelForCausalLM.from_pretrained(
                base.hf_id,
                revision=base.revision,
                dtype=getattr(torch, core.dtype),
                local_files_only=True,
            )
            if state != "base":
                seed_label, arm, part = state.split("/")
                seed = int(seed_label.removeprefix("seed"))
                alias = f"{arm}/seed{seed}"
                control = int(part.removeprefix("reflect")) if part.startswith("reflect") else None
                kind = "reflect" if control is not None else part
                model, audit = merge_direction(
                    model,
                    bundle["replication_models"][alias],
                    core.modules,
                    kind=kind,
                    namespace=source_cfg.sign_namespace,
                    seed=control,
                    chunk_rows=source_cfg.norm_chunk_rows,
                )
                audit["norm_module_order"] = list(audit["norm2"])
                sign_sha = digest_bytes(
                    canonical_json(
                        {k: v["sign_sha256"] for k, v in audit["module_invariance"].items()}
                    )
                )
                expected = frozen["source_replay"]["source_chain"]["sign_inventory"]["sign_sha256"][
                    part
                ]
                if sign_sha != expected:
                    raise ValueError("actual shared control signs changed")
                if part == "full":
                    references[alias] = audit["norm2"]
                else:
                    audit["norm_match"] = norm_match(
                        references[alias],
                        audit["norm2"],
                        core.modules,
                        layer=core.layer,
                        module_rtol=source_cfg.module_norm_rtol,
                        aggregate_rtol=source_cfg.aggregate_norm_rtol,
                    )
                write(sd / "parameter-audit.json", audit)
                audit_hashes[state] = digest_file(sd / "parameter-audit.json")
                if part != "full" and not audit["norm_match"]["passed"]:
                    result.update(failed_state=state, parameter_audit_sha256=audit_hashes)
                    raise NormMatchError("effective update magnitude prerequisite failed")
            budget()
            model = model.to(core.device).eval()
            values = []
            chunks[state] = {}
            for first in range(0, len(inputs), core.batch_size):
                batch = inputs[first : first + core.batch_size]
                budget(len(batch))
                result["forwards"] += len(batch)
                write(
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
                    raise ValueError("invalid finite captured state")
                s = bundle["readout"].scores(x)
                name = f"{first:04d}.npz"
                with (sd / name).open("xb") as stream:
                    np.savez(stream, features=x, scores=s)
                ledger.record(sd / name)
                chunks[state][name] = digest_file(sd / name)
                values.append(s)
                del h, enc
                budget()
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
        profiles = {0: known_profile}
        for seed in cfg.training_seeds:
            selected = {"base": scores["base"]} | {
                f"{arm}/{part}": scores[f"seed{seed}/{arm}/{part}"]
                for arm in ("wild_free", "wild_bench")
                for part in ["full", "mirror"] + [f"reflect{i}" for i in source_cfg.control_seeds]
            }
            profiles[seed] = direction_profile(
                bundle["pairs"], selected, plan, source_cfg.control_seeds, core.alpha
            )
        aggregates = dict(
            fresh_four=aggregate_direction_seeds(profiles, cfg.training_seeds, core.alpha),
            known_inclusive_five=aggregate_direction_seeds(
                profiles, [0] + cfg.training_seeds, core.alpha
            ),
        )
        companions = {}
        for alias, old in bundle["replication_cache_refs"].items():
            if alias == "base":
                state = "base"
            else:
                arm, seed, part = alias.split("/")
                state = f"{seed}/{arm}/{part}"
            before = state_values(bundle["pairs"], old, plan)
            after = state_values(bundle["pairs"], scores[state], plan)
            for metric in ("w", "gap"):
                d = after[metric][1] - before[metric][1]
                companions[alias + "/fresh-minus-source/" + metric] = dict(
                    point=after[metric][0] - before[metric][0],
                    interval=np.quantile(d, [core.alpha / 2, 1 - core.alpha / 2]).tolist(),
                    draws=d.tolist(),
                )
        archive = directory / "draws.npz"
        with archive.open("xb") as stream:
            arrays = {
                f"seed{seed}/profile/{name}": np.asarray(v["draws"])
                for seed in cfg.training_seeds
                for name, v in profiles[seed].items()
            }
            arrays.update(
                {"companions/" + name: np.asarray(v["draws"]) for name, v in companions.items()}
            )
            np.savez(stream, **arrays)
        ledger.record(archive)
        inventory_file = directory / "chunk-inventory.json"
        write(inventory_file, chunks)

        def small(panel: dict[str, Any]) -> dict[str, Any]:
            return {
                n: {k: v for k, v in value.items() if k != "draws"} for n, value in panel.items()
            }

        result.update(
            decision="complete-exploratory-direction-seed-replication",
            seed_profiles={str(seed): small(profiles[seed]) for seed in cfg.training_seeds},
            aggregates=aggregates,
            companions=small(companions),
            chunk_inventory_sha256=digest_file(inventory_file),
            chunk_counts_by_state={state: len(values) for state, values in chunks.items()},
            parameter_audit_sha256=audit_hashes,
            draw_sha256=digest_file(archive),
            sampled_peak_mps_driver_bytes=peak,
            process_max_rss_bytes=max_rss_bytes(),
            preterminal_immutable_file_bytes=ledger.total,
        )
        ledger.verify()
        budget()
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
        finish_direction(cfg, jsonable(result), started)
        raise
    return finish_direction(cfg, jsonable(result), started)
