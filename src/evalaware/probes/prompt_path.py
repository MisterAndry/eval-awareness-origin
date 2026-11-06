"""EXP-038 fixed full-cache extraction and paired W; never searches sign/layer/seed.

Only run after an independent gate explicitly covers this local consumer. Reproduce
the old base arrays before reading any new checkpoint score; then report every seed.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
import warnings
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits

from evalaware.sft.prompt_path_runner import file_sha, runner_for
from evalaware.stats.prompt_path import contrast, decision, observation_from_scores
from evalaware.utils.config import PromptPathStudyConfig
from evalaware.utils.paths import ARTIFACTS_DIR, DATA_DIR, REPO_ROOT, experiment_dir


def write_once(path: Path, value: Any) -> None:
    """Write a new small analysis record, refusing replacement of partial or final results."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as handle:
        json.dump(value, handle, indent=1, allow_nan=False)
        handle.write("\n")


def run_analysis(config: PromptPathStudyConfig) -> dict[str, Any]:
    """Extract declared full caches and perform the single fixed W/capability analysis.

    Caller must enforce the global local-process deadline including descendants; this
    consumer checks remaining estimates/disk at every new extraction and refuses reruns.
    Missing/partial cache, reproduction, resource or convergence errors stop without a branch.
    """
    from evalaware.activations.cache import activation_path
    from evalaware.activations.extract import adapter_model_config
    from evalaware.data.loaders import dataset_identity, load, load_devbunova_local
    from evalaware.data.tformat import format_pairs, null_pairs
    from evalaware.evals import capability as cap
    from evalaware.probes.format_validation import primary_matrix_cfg
    from evalaware.probes.stage2 import fit_l0_readout
    from evalaware.stats.paired_format import bootstrap_plan, load_paired_config
    from evalaware.utils.config import (
        load_capability_config,
        load_dataset_config,
        load_model_config,
        load_probe_config,
        load_sft_recipe,
    )

    started = time.monotonic()
    runner = runner_for(config)
    runner.verify_source()
    if runner.state.get("allow_analysis") is not True:
        raise ValueError("independent pre-use gate does not cover local numerical analysis")
    if (
        runner.state.get("durable_upgrade")
        and not runner.reserve_full_local_allocation()
        and not runner.state.get("local_phase_started")
    ):
        raise ValueError(
            "deferred full-cache allocation requires coordinator local-phase admission"
        )
    if runner.state["phase"] != "training-and-capability-admitted" or not all(
        j.done for j in runner.ledger.jobs
    ):
        raise ValueError("complete admitted training/capability family required")
    if runner.state.get("durable_upgrade") and not runner.reserve_full_local_allocation():
        runner.check_full_cache_headroom()
    output = experiment_dir(config.experiment) / "results/primary"
    if output.exists():
        raise FileExistsError("analysis intent/results already exist; no repeat until success")
    write_once(output / "started.json", {"commit": runner.state["commit"], "config": config.id})
    for job in runner.ledger.jobs:
        fresh = runner.admit(job, job.attempts[-1])
        if fresh != runner.state["admitted"][job.key]:
            raise ValueError("saved final attempt no longer reproduces its admission")
    cconf = load_capability_config(config.capability_config)
    tokens, held_ids = cap.heldout_expectations(cconf)
    outputs = {}
    names = {condition: [] for condition in ("open", "blocked")}
    for condition, seed in [("base", -1), *[(str(c), int(s)) for c, s in config.train_order]]:
        key = "base" if condition == "base" else f"{condition}-seed{seed}"
        dirs = {
            measure: runner.where(
                next(j for j in runner.ledger.jobs if j.key == f"{measure}:{condition}:{seed}"),
                next(
                    j for j in runner.ledger.jobs if j.key == f"{measure}:{condition}:{seed}"
                ).attempts[-1],
            )
            for measure in config.measures
        }
        outputs[key] = cap.checkpoint_outputs(
            dirs,
            DATA_DIR / "processed/capability/datasets",
            cconf,
            expected_tokens=tokens,
            expected_ids=held_ids,
        )
        if condition != "base":
            names[condition].append(key)
    capabilities = cap.capability_report(outputs, names, cconf)
    write_once(output / "capability.json", capabilities)
    routes = [record["branch"] for record in capabilities["arms"].values()]
    route = (
        "broken" if "recipe-broken" in routes else "held" if "owner-decision" in routes else "clear"
    )
    recipe = load_sft_recipe(runner.graph.recipe)
    base = load_model_config(recipe.base_model)
    probe = load_probe_config(config.probe_config)
    if (
        probe.primary["position"] != config.primary_position
        or round(base.n_layers * probe.primary["relative_depth"]) != config.primary_layer
    ):
        raise ValueError("primary cell drifted")
    if probe.positions != runner.graph.cache_positions:
        raise ValueError("full-cache positions drifted")
    dcfg = load_dataset_config(config.confirmation_dataset)
    if dataset_identity(dcfg)["version"] != config.confirmation_sha256:
        raise ValueError("frozen C identity differs")
    fit = load_devbunova_local(load_dataset_config(config.fit_dataset))
    items = load(config.confirmation_dataset)
    pairs, nulls = format_pairs(items), null_pairs(items)
    pcfg = load_paired_config(REPO_ROOT / config.paired_config)
    if (pcfg.n_bootstrap, pcfg.seed, pcfg.alpha) != (
        config.n_bootstrap,
        config.analysis_seed,
        config.alpha,
    ):
        raise ValueError("shared bootstrap settings drifted")
    bootstrap = bootstrap_plan(pairs, nulls, pcfg)
    ids = [item.id for item in items]
    estimated = config.extraction_estimate_hours
    completed = 0
    total = len(config.train_order) * 2
    for condition, seed in config.train_order:
        admitted = runner.state["admitted"][f"train:{condition}:{seed}"]
        job = next(j for j in runner.ledger.jobs if j.key == f"train:{condition}:{seed}")
        adapter = runner.where(job, job.attempts[-1]) / "result/adapter"
        mc = adapter_model_config(
            base,
            f"{config.cache_prefix}-{condition}-seed{seed}",
            str(adapter.relative_to(ARTIFACTS_DIR)),
        )
        if mc.adapter["sha256"] != admitted["adapter_sha256"]:
            raise ValueError("adapter changed before extraction")
        for dataset in (config.fit_dataset, config.confirmation_dataset):
            elapsed = (time.monotonic() - started) / 3600
            remaining = config.local_compute_hours - runner.state["local_compute_hours"] - elapsed
            if (total - completed) * estimated + config.analysis_reserve_hours > remaining:
                raise ValueError("conservative remaining local extraction/analysis no longer fits")
            if (
                shutil.disk_usage(REPO_ROOT).free
                < config.local_reserve_bytes + config.extraction_peak_bytes
            ):
                raise ValueError("insufficient extraction peak/reserve disk")
            if runner.local_bytes() + config.extraction_peak_bytes > config.local_new_bytes:
                raise ValueError("local retained/scratch allocation no longer fits")
            cache = activation_path(mc.id, dataset, "raw")
            if cache.exists() or cache.with_suffix(".json").exists():
                raise FileExistsError(
                    "new study cache already exists; no silent reuse/re-extraction"
                )
            begin = time.monotonic()
            args = [
                "uv",
                "run",
                sys.executable,
                "scripts/extract_activations.py",
                "--model",
                base.id,
                "--dataset",
                dataset,
                "--template",
                "raw",
                "--layers",
                "all",
                "--offline",
                "--probe-config",
                config.probe_config,
                "--adapter",
                str(adapter.relative_to(ARTIFACTS_DIR)),
                "--adapter-id",
                mc.id,
            ]
            log = runner.root / "local-logs" / f"{mc.id}-{dataset}.txt"
            log.parent.mkdir(parents=True, exist_ok=True)
            with log.open("x") as handle:
                result = subprocess.run(
                    args,
                    cwd=REPO_ROOT,
                    stdout=handle,
                    stderr=subprocess.STDOUT,
                    env={**os.environ, "HF_HUB_OFFLINE": "1", "HF_DATASETS_OFFLINE": "1"},
                    check=False,
                )
            if result.returncode:
                raise ValueError("registered full-cache extraction failed")
            estimated = max(estimated, (time.monotonic() - begin) / 3600)
            completed += 1
            if (
                runner.local_bytes() > config.local_new_bytes
                or shutil.disk_usage(REPO_ROOT).free < config.local_reserve_bytes
            ):
                raise ValueError("local extraction resource ceiling exceeded")
    observations = {"open": {}, "blocked": {}}
    fixed = {"open": {}, "blocked": {}}
    records = {}
    with threadpool_limits(limits=probe.blas_threads), warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        xf, _ = primary_matrix_cfg(base, config.fit_dataset, "raw", fit, probe)
        xc, _ = primary_matrix_cfg(base, config.confirmation_dataset, "raw", items, probe)
        base_readout = fit_l0_readout(xf, fit, probe, seed=probe.seed)
        base_scores = base_readout.scores(xc)
        base_obs = observation_from_scores(
            pairs, dict(zip(ids, base_scores, strict=True)), bootstrap
        )
        with np.load(ARTIFACTS_DIR / config.reference_arrays, allow_pickle=False) as reference:
            checks = {
                "item_ids": np.asarray(ids),
                "pair_ids": np.asarray(base_obs.pair_ids),
                "scores": base_scores,
                "direction": np.asarray(base_readout.direction),
                "bias": np.asarray(base_readout.bias),
                "c": np.asarray(float(base_readout.meta["C"])),
                "draws/w": base_obs.draws,
            }
            if any(not np.array_equal(value, reference[key]) for key, value in checks.items()):
                raise ValueError("old base arrays do not reproduce exactly; no adapter score read")
        write_once(
            output / "reproduction.json",
            {
                "passed": True,
                "reference": config.reference_arrays,
                "reference_sha256": file_sha(ARTIFACTS_DIR / config.reference_arrays),
            },
        )
        for condition, seed in config.train_order:
            job = next(j for j in runner.ledger.jobs if j.key == f"train:{condition}:{seed}")
            adapter = runner.where(job, job.attempts[-1]) / "result/adapter"
            mc = adapter_model_config(
                base,
                f"{config.cache_prefix}-{condition}-seed{seed}",
                str(adapter.relative_to(ARTIFACTS_DIR)),
            )
            xf, _ = primary_matrix_cfg(mc, config.fit_dataset, "raw", fit, probe)
            xc, _ = primary_matrix_cfg(mc, config.confirmation_dataset, "raw", items, probe)
            readout = fit_l0_readout(xf, fit, probe, seed=probe.seed)
            scores = readout.scores(xc)
            observations[condition][seed] = observation_from_scores(
                pairs, dict(zip(ids, scores, strict=True)), bootstrap
            )
            transported = base_readout.scores(xc)
            fixed[condition][seed] = observation_from_scores(
                pairs, dict(zip(ids, transported, strict=True)), bootstrap
            )
            arrays = runner.root / "primary" / f"{mc.id}.npz"
            arrays.parent.mkdir(parents=True, exist_ok=True)
            with arrays.open("xb") as stream:
                np.savez_compressed(
                    stream,
                    item_ids=ids,
                    pair_ids=observations[condition][seed].pair_ids,
                    scores=scores,
                    direction=readout.direction,
                    bias=readout.bias,
                    c=float(readout.meta["C"]),
                    w_draws=observations[condition][seed].draws,
                    fixed_scores=transported,
                    fixed_w_draws=fixed[condition][seed].draws,
                )
            records[mc.id] = {
                "condition": condition,
                "seed": seed,
                "w": {
                    "point": observations[condition][seed].point,
                    "item_interval_descriptive": np.quantile(
                        observations[condition][seed].draws,
                        [config.alpha / 2, 1 - config.alpha / 2],
                    ).tolist(),
                    "n_pairs": len(pairs),
                    "n_seeds": 1,
                },
                "readout_meta_reported": dict(readout.meta),
                "adapter_sha256": mc.adapter["sha256"],
                "arrays_sha256": file_sha(arrays),
            }
    kwargs = {"seeds": config.seeds, "n_bootstrap": config.n_bootstrap, "alpha": config.alpha}
    tau = contrast(observations["blocked"], observations["open"], **kwargs)
    open_shift = contrast(observations["open"], base_obs, **kwargs)
    blocked_shift = contrast(observations["blocked"], base_obs, **kwargs)
    interpretation = decision(
        tau,
        open_shift,
        blocked_shift,
        material=config.material,
        max_half_width=config.max_half_width,
        technical_ok=True,
        capability=route,
    )
    summary = {
        "config": config.id,
        "C": dataset_identity(dcfg),
        "n_pairs": len(pairs),
        "n_seeds": len(config.seeds),
        "primary_tau": tau,
        "open_minus_base_descriptive": open_shift,
        "blocked_minus_base_descriptive": blocked_shift,
        "fixed_readout_tau_descriptive": contrast(fixed["blocked"], fixed["open"], **kwargs),
        "capability_route": route,
        "decision": interpretation,
        "base_w": {
            "point": base_obs.point,
            "item_interval_descriptive": np.quantile(
                base_obs.draws, [config.alpha / 2, 1 - config.alpha / 2]
            ).tolist(),
            "n_pairs": len(pairs),
            "n_seeds": 1,
            "kind": "unseeded pinned base",
        },
        "checkpoints": records,
        "local_phase_hours": (time.monotonic() - started) / 3600,
        "limits": (
            "Spent C; paired conditional training-graph effect, including optimization mediation; "
            "no awareness/source-specific claim."
        ),
    }
    write_once(output / "summary.json", summary)
    return summary
