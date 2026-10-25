"""Template companion of a Stage 2 measurement: `run_stage2`'s per-checkpoint procedure applied to
another rendering's caches (descriptive; ADR-0020 addendum of 2026-10-25).

Contract: the steps of `stage2.run_stage2` unchanged except the template of the caches read: the
L0 readout refitted per checkpoint on the fit set, the base readout transported unchanged, NC2's
oriented random directions, Γ1/Γ2 through `primary_decisions`, source omissions, sensitivities
and per-seed W.
1. `template_summary` returns that summary and the per-checkpoint reports; it writes nothing.
2. `run_template_companion` first requires the raw summary to reproduce the experiment's stored
   `results/primary/summary.json` and `checkpoints.json` exactly (atol 0; every field except the
   experiment name, commit and artifact paths). Only then does it compute the companion
   template, and it writes `reproduction.json`, `summary.json` and `checkpoints.json` once.

Its numbers are descriptive and exploratory. Chat W is unvalidated (ADR-0017 Context 2), never an
endpoint or a branch; the Γ outcome categories it reports are the registered function's output at
m = 2, read descriptively.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from evalaware.probes.stage2 import (
    _stage2_spec,
    adapter_configs,
    checkpoint_estimate,
    primary_decisions,
    random_direction_contrasts,
    random_direction_w,
    reproduces,
    roundtrip,
    sensitivity_report,
    source_omissions,
)

# Fields of the stored Stage 2 summary that name the run rather than measure it.
RUN_FIELDS = ("experiment", "commit", "artifacts")


def template_summary(experiment: str, template: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """(summary, per-checkpoint reports) of `run_stage2`'s procedure on the `template` caches of
    `experiment`'s base and adapters, with the summary's run fields (RUN_FIELDS) left out. The
    caches are read through the validated loader, so each must match its items, model, adapter
    digest and rendering."""
    from threadpoolctl import threadpool_limits

    from evalaware.data.loaders import load, load_devbunova_local
    from evalaware.data.tformat import format_pairs, null_pairs
    from evalaware.probes.format_validation import estimate_report, primary_matrix_cfg
    from evalaware.stats.paired_format import bootstrap_plan, load_paired_config, w_lb_support
    from evalaware.utils.config import (
        load_dataset_config,
        load_model_config,
        load_probe_config,
        load_sft_arms_config,
    )
    from evalaware.utils.paths import REPO_ROOT

    cfg, _ = _stage2_spec(experiment)
    pcfg = load_paired_config(REPO_ROOT / cfg.paired_config)
    probe = load_probe_config(cfg.probe_config)
    arms = load_sft_arms_config(cfg.arms_config)
    base = load_model_config(cfg.base_model)
    fit = load_devbunova_local(load_dataset_config(cfg.fit_dataset))
    items = load(cfg.confirmation_dataset)
    pairs, nulls = format_pairs(items), null_pairs(items)
    plan = bootstrap_plan(pairs, nulls, pcfg)
    common = dict(pairs=pairs, nulls=nulls, plan=plan, pcfg=pcfg, probe=probe)
    with threadpool_limits(limits=probe.blas_threads):
        x_fit, _ = primary_matrix_cfg(base, cfg.fit_dataset, template, fit, probe)
        x_c, _ = primary_matrix_cfg(base, cfg.confirmation_dataset, template, items, probe)
        base_est, base_readout, _ = checkpoint_estimate(x_fit, fit, x_c, items, **common)
        random_w = {"base": [random_direction_w(x_fit, fit, x_c, items, **common)]}
        estimates = {"base": [base_est]}
        fixed: dict[str, list[Any]] = {}
        per_checkpoint: dict[str, Any] = {base.id: estimate_report(base_est, pcfg.alpha)}
        contrasts = cfg.primary_contrasts()
        trained = list(cfg.trained_arms) if cfg.trained_arms is not None else list(arms.arms)
        for arm in trained:
            estimates[arm], fixed[arm], random_w[arm] = [], [], []
            for mc in adapter_configs(cfg, base, arm, arms.seeds):
                xf, _ = primary_matrix_cfg(mc, cfg.fit_dataset, template, fit, probe)
                xc, _ = primary_matrix_cfg(mc, cfg.confirmation_dataset, template, items, probe)
                est, _, fx = checkpoint_estimate(
                    xf, fit, xc, items, **common, reference=base_readout
                )
                estimates[arm].append(est)
                fixed[arm].append(fx)
                random_w[arm].append(random_direction_w(xf, fit, xc, items, **common))
                per_checkpoint[mc.id] = {
                    "adapter": mc.adapter,
                    "refit": estimate_report(est, pcfg.alpha),
                    "fixed_base_readout": estimate_report(fx, pcfg.alpha),
                }
    decisions = primary_decisions(estimates, pcfg, contrasts)
    summary = {
        "seeds": list(arms.seeds),
        "n_pairs": len(base_est.pair_ids),
        "primary": decisions,
        "source_omissions": source_omissions(estimates, pcfg, contrasts),
        "fixed_base_readout": primary_decisions({"base": [base_est], **fixed}, pcfg, contrasts),
        "sensitivities": sensitivity_report(estimates, w_lb_support(pairs, pcfg), contrasts),
        "random_directions": {
            "w": random_w,
            "contrasts": random_direction_contrasts(random_w, decisions, contrasts),
        },
        "per_seed_w": {arm: [e.w.point for e in ests] for arm, ests in estimates.items()},
    }
    return roundtrip(summary), roundtrip(per_checkpoint)


def run_template_companion(experiment: str, template: str, out: Path) -> dict[str, Any]:
    """The descriptive companion of `experiment` under `template` (module docstring, item 2).
    Refuses a dirty tree or an existing `out`; raises after writing `reproduction.json` if the raw
    procedure does not reproduce the stored primary outputs exactly. Returns the summary."""
    from evalaware.probes.format_validation import write_json
    from evalaware.utils.paths import REPO_ROOT

    if template == "raw":
        raise ValueError("the companion is another template; raw is the stored primary")
    if out.exists():
        raise FileExistsError(f"{out} exists; descriptive outputs are written once")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT, text=True).strip():
        raise ValueError("commit the code before computing descriptive numbers")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    _, primary = _stage2_spec(experiment)
    stored = json.loads((primary / "summary.json").read_text())
    stored_ckpt = json.loads((primary / "checkpoints.json").read_text())
    raw, raw_ckpt = template_summary(experiment, "raw")
    measured = {k: v for k, v in stored.items() if k not in RUN_FIELDS}
    diff = reproduces(measured, raw, 0.0)
    ckpt_diff = reproduces(stored_ckpt, raw_ckpt, 0.0)
    out.mkdir(parents=True)
    write_json(
        out / "reproduction.json",
        {
            "commit": commit,
            "stored": ["results/primary/summary.json", "results/primary/checkpoints.json"],
            "summary_differences": diff,
            "checkpoint_differences": ckpt_diff,
            "passed": not (diff or ckpt_diff),
        },
    )  # fmt: skip
    if diff or ckpt_diff:
        raise ValueError(f"raw does not reproduce the stored primary: {(diff + ckpt_diff)[:5]}")
    summary, per_checkpoint = template_summary(experiment, template)
    head = {
        "experiment": experiment,
        "template": template,
        "commit": commit,
        "status": "descriptive, exploratory, not decision-bearing (ADR-0020 addendum 2026-10-25)",
    }
    write_json(out / "checkpoints.json", per_checkpoint)
    write_json(out / "summary.json", {**head, **summary})
    return {**head, **summary}
