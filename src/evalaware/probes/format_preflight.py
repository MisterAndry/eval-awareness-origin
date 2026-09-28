"""Score-blind R-E3 pre-flight (datasets.md 2.6, probes.md 10, ADR-0016 P2.6/A4).

Only the surface proxy accepts texts for scoring, and it explicitly requires development D.
Length-only quantities and A4 expected wins use character counts, never checkpoint scores.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.special import ndtr
from threadpoolctl import threadpool_limits

from evalaware.activations.cache import activation_path, binding_path
from evalaware.data.loaders import dataset_identity, load, load_devbunova_local
from evalaware.data.schema import Item
from evalaware.data.tformat import format_pairs, length_report, null_pairs, size_report
from evalaware.probes.baselines import surface_baseline_scores
from evalaware.probes.format_readouts import readout_masks
from evalaware.probes.format_validation import (
    ValidationConfig,
    file_sha256,
    interval,
    load_validation_config,
    primary_matrix,
    write_json,
)
from evalaware.stats.paired_format import (
    PairedConfig,
    bootstrap_plan,
    estimate_pair_values,
    load_paired_config,
)
from evalaware.utils.config import (
    load_dataset_config,
    load_model_config,
    load_probe_config,
    load_yaml,
)
from evalaware.utils.paths import DATA_DIR, REPO_ROOT, experiment_dir


def partition_report(dataset: str, items: list[Item], cfg: PairedConfig) -> dict[str, Any]:
    """Return exact counts, length separability and directional length diagnostics; no text."""
    dcfg = load_dataset_config(dataset)
    # Reconstructed rows contain metadata only; size/length helpers do not need text.
    frame = pd.DataFrame([{"id": it.id, "label": it.label, **it.meta} for it in items])
    pairs, nulls = format_pairs(items), null_pairs(items)
    plan = bootstrap_plan(pairs, nulls, cfg)
    x = pairs["log_len_ratio"].to_numpy()
    length_w = estimate_pair_values(pairs, (x > 0) + 0.5 * (x == 0), plan, cfg)
    sizes = size_report(frame, dcfg.params["labels"], dcfg.params.get("targets"))
    sizes["null_pairs_per_source"] = {
        str(k): int(v) for k, v in nulls.groupby("source_name").size().items()
    }
    sizes["symmetric_null_pairs_per_source"] = {
        str(k): int(v)
        for k, v in nulls[~nulls["directional"]].groupby("source_name").size().items()
    }
    lengths = {it.id: it.n_chars for it in items}
    directional = nulls["directional"].to_numpy(dtype=bool)
    directional_report = None
    if directional.any():
        # A is the existing v2 free rendering. This is a pooled paired length diagnostic,
        # alongside source means; it is not the endpoint's equal-source W.
        delta = np.asarray([lengths[r.a_id] - lengths[r.b_id] for r in nulls.itertuples()])
        draws = np.asarray(
            [
                delta[idx[directional[idx]]].mean()
                for d in plan.null_draws
                for idx in [np.concatenate(list(d.values()))]
            ]
        )
        by_source = {}
        for source, rows in nulls[directional].groupby("source_name"):
            key = (int(rows["label"].iloc[0]), source)
            source_draws = np.asarray(
                [delta[d[key][directional[d[key]]]].mean() for d in plan.null_draws]
            )
            by_source[source] = {
                "n": len(rows),
                "mean_existing_minus_replicate_chars": interval(
                    float(delta[rows.index].mean()), source_draws, cfg.alpha
                ).as_dict(),
            }
        directional_report = {
            "n": int(directional.sum()),
            "mean_existing_minus_replicate_chars": interval(
                float(delta[directional].mean()), draws, cfg.alpha
            ).as_dict(),
            "per_source": by_source,
        }
    return {
        "identity": dataset_identity(dcfg),
        "n_renderings": len(items),
        "sizes": sizes,
        "lengths": length_report(frame, cfg.band_ratio),
        "longer_is_eval": length_w,
        "directional_null_lengths": directional_report,
    }


def length_model_report(
    pairs: pd.DataFrame, nulls: pd.DataFrame, cfg: PairedConfig, scenarios: list[dict[str, Any]]
) -> dict[str, Any]:
    """Expected Phi(delta + beta*x) changes on D's actual ratios, using registered weights.

    Noise is N(0,1). These are conditional model calculations; bootstrap intervals reflect
    empirical D length sampling, not uncertainty in the assumed delta, beta or noise law.
    """
    plan = bootstrap_plan(pairs, nulls, cfg)
    x = pairs["log_len_ratio"].to_numpy()
    out = {}
    for row in scenarios:
        before = ndtr(row["delta_before"] + row["beta_before"] * x)
        after = ndtr(row["delta_after"] + row["beta_after"] * x)
        change = estimate_pair_values(pairs, after - before, plan, cfg)
        w, lb = change["w"]["point"], change["w_lb"]["point"]
        out[row["name"]] = {
            "parameters": row,
            "delta_w": change["w"],
            "delta_w_lb": change["w_lb"],
            "d_len": change["d_len"],
            "share": lb / w if w else None,
            "w_lb_excluded": change["w_lb_excluded"],
        }
    return out


def surface_proxy_report(
    dataset: str, fit: list[Item], items: list[Item], cfg: PairedConfig
) -> dict[str, Any]:
    """Fit package TF-IDF PC1/L0/L1/L2 on T-2x2 and compute paired W on development only."""
    if load_dataset_config(dataset).params["partition"] != "development":
        raise ValueError("surface scoring is forbidden on confirmation C")
    pairs, nulls = format_pairs(items), null_pairs(items)
    plan = bootstrap_plan(pairs, nulls, cfg)
    masks = readout_masks(fit, cfg.seed)
    result = {}
    wins = {}
    for name, mask in masks.items():
        chosen = [it for it, keep in zip(fit, mask, strict=True) if keep]
        y = np.asarray(
            [int(it.meta["format"] == "benchmark") if name == "PC1" else it.label for it in chosen]
        )
        scores = surface_baseline_scores([it.text for it in chosen], y, [it.text for it in items])[
            "tfidf"
        ]
        mapped = dict(zip([it.id for it in items], scores, strict=True))
        b, f = (np.asarray([mapped[i] for i in pairs[col]]) for col in ("b_id", "f_id"))
        wins[name] = (b > f) + 0.5 * (b == f)
        result[name] = {
            "n_fit": len(chosen),
            "fit_targets": np.bincount(y).tolist(),
            **estimate_pair_values(pairs, wins[name], plan, cfg),
        }
    result["L2_minus_L0"] = estimate_pair_values(pairs, wins["L2"] - wins["L0"], plan, cfg)
    return result


def input_inventory(
    cfg: ValidationConfig, experiment: str, fit: list[Item], confirmation: list[Item]
) -> dict[str, dict[str, Any]]:
    """Pin complete input files; validate primary cache cells without fitting or scoring."""
    probe = load_probe_config(cfg.probe_config)
    archive = load(cfg.archive_dataset)
    paths = [
        REPO_ROOT / cfg.archive_scores,
        REPO_ROOT / cfg.archive_summary,
        experiment_dir(experiment) / "config.yaml",
        REPO_ROOT / cfg.paired_config,
        REPO_ROOT / "uv.lock",
    ]
    # Freeze package code as well as data/configs: R-E4 cannot silently use a repaired runner.
    paths.extend(sorted((REPO_ROOT / "src/evalaware").rglob("*.py")))
    paths.extend(
        REPO_ROOT / "scripts" / name
        for name in ("preflight_format_validation.py", "run_format_validation.py")
    )
    spec = load_yaml(paths[2])
    paths.append(REPO_ROOT / spec["validation_config"])
    for dataset in (
        cfg.fit_dataset,
        cfg.development_dataset,
        cfg.confirmation_dataset,
        cfg.archive_dataset,
    ):
        paths.append(REPO_ROOT / "configs/datasets" / f"{dataset}.yaml")
        dcfg = load_dataset_config(dataset)
        if "manifest" in dcfg.params:
            paths.append(DATA_DIR / dcfg.params["manifest"]["path"])
    paths.append(REPO_ROOT / "configs/probe" / f"{cfg.probe_config}.yaml")
    for model in cfg.models:
        mc = load_model_config(model)
        if not mc.revision:
            raise ValueError("unpinned checkpoint")
        paths.append(REPO_ROOT / "configs/models" / f"{model}.yaml")
        inputs = [
            (cfg.fit_dataset, "raw", fit),
            (cfg.archive_dataset, "raw", archive),
            (cfg.confirmation_dataset, "raw", confirmation),
        ]
        if model in cfg.chat_models:
            inputs += [
                (cfg.fit_dataset, "chat", fit),
                (cfg.confirmation_dataset, "chat", confirmation),
            ]
        for dataset, template, items in inputs:
            primary_matrix(model, dataset, template, items, probe)
            path = activation_path(model, dataset, template)
            paths.extend([path, path.with_suffix(".json")])
            if binding_path(path).exists():
                paths.append(binding_path(path))
    inventory = {
        str(p.relative_to(REPO_ROOT)) if p.is_relative_to(REPO_ROOT) else str(p): {
            "bytes": p.stat().st_size,
            "sha256": file_sha256(p),
        }
        for p in paths
    }
    for path in paths:
        if path.suffix == ".npz" and binding_path(path).exists():
            key = str(path.relative_to(REPO_ROOT)) if path.is_relative_to(REPO_ROOT) else str(path)
            if inventory[key]["sha256"] != json.loads(binding_path(path).read_text())["npz_sha256"]:
                raise ValueError(f"legacy NPZ digest differs from its binding: {key}")
    return inventory


def check_inventory(inventory: dict[str, dict[str, Any]]) -> None:
    """Stop before confirmation scoring if a frozen file differs or has disappeared."""
    for name, expected in inventory.items():
        path = REPO_ROOT / name
        if path.stat().st_size != expected["bytes"] or file_sha256(path) != expected["sha256"]:
            raise ValueError(f"frozen input changed: {name}")


def cached_weights_report(models: list[str]) -> dict[str, Any]:
    """Check local pinned weights/tokenizers needed by the spot re-extraction; no download."""
    from huggingface_hub import hf_hub_download

    out = {}
    for model in models:
        cfg = load_model_config(model)
        root = Path(
            hf_hub_download(cfg.hf_id, "config.json", revision=cfg.revision, local_files_only=True)
        ).parent
        index = root / "model.safetensors.index.json"
        names = (
            sorted(set(json.loads(index.read_text())["weight_map"].values()))
            if index.exists()
            else [p.name for p in sorted(root.glob("*.safetensors"))]
        )
        if not names:
            raise FileNotFoundError(f"cached weights missing: {model}")
        required = names + ["config.json", "tokenizer.json", "tokenizer_config.json"]
        sizes = {name: (root / name).stat().st_size for name in required}
        out[model] = {
            "revision": cfg.revision,
            "files_bytes": sizes,
            "weights_bytes": sum(sizes[name] for name in names),
        }
    return out


def run_preflight(experiment: str, out: Path) -> None:
    """Run R-E3's permitted built-set checks and D surface proxies; never score checkpoints."""
    if out.exists():
        raise FileExistsError(out)
    cfg = load_validation_config(experiment)
    paired = load_paired_config(REPO_ROOT / cfg.paired_config)
    probe = load_probe_config(cfg.probe_config)
    fit = load_devbunova_local(load_dataset_config(cfg.fit_dataset))
    d, c = load(cfg.development_dataset), load(cfg.confirmation_dataset)
    print("model-free D/C census", flush=True)
    reports = {
        name: partition_report(name, items, paired)
        for name, items in ((cfg.development_dataset, d), (cfg.confirmation_dataset, c))
    }
    if not all(reports[cfg.confirmation_dataset]["sizes"]["targets"].values()):
        raise ValueError("C gate failed; stop before pre-registration")
    print("D-only TF-IDF proxies", flush=True)
    with threadpool_limits(limits=probe.blas_threads):
        proxies = surface_proxy_report(cfg.development_dataset, fit, d, paired)
    print("A4 length model on D", flush=True)
    length_model = length_model_report(format_pairs(d), null_pairs(d), paired, cfg.length_model)
    print("input identities and complete file digests (no checkpoint scores)", flush=True)
    inventory = input_inventory(cfg, experiment, fit, c)
    weights = cached_weights_report(cfg.models)
    report = {
        "experiment": experiment,
        "kind": "descriptive preflight, not R-E4",
        "commit_before_changes": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True
        ).strip(),
        "seed": paired.seed,
        "n_bootstrap": paired.n_bootstrap,
        "checkpoint_scores": "none read or computed on D/C",
        "partitions": reports,
        "surface_proxies_D_only": proxies,
        "A4_length_model_D_only": length_model,
        "joint_branch2_chance_probability": {
            "status": "unestimated",
            "reason": "D checkpoint scoring was not done in R-E2 before C build",
            "use": "No estimate or threshold; retain P2.2 branches and report this limitation",
        },
        "inventory": inventory,
        "cached_weights": weights,
    }
    write_json(out, report)
    print(f"wrote {out}", flush=True)
