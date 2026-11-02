"""Score-only exploratory panel specified by EXP-023 and probes.md §10.

Existing readouts, inputs and endpoint remain frozen. Reproduce saved raw paired reports,
bootstrap arrays and consequential summary fields before reporting gaps, weights or flips.
The panel is descriptive on spent C, with no endpoint adoption or sign-based selection.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from evalaware.data.loaders import load
from evalaware.data.tformat import format_pairs, null_pairs
from evalaware.probes.format_validation import estimate_report, write_json
from evalaware.probes.specificity import contrast_interval, pair_index, pair_wins, subset_w
from evalaware.probes.stage2 import (
    _stage2_spec,
    primary_decisions,
    reproduces,
    roundtrip,
    sensitivity_report,
    source_omissions,
)
from evalaware.stats.paired_format import (
    BootstrapPlan,
    bootstrap_plan,
    estimate_paired,
    load_paired_config,
    w_lb_support,
)
from evalaware.utils.config import (
    from_dict,
    load_dataset_config,
    load_sft_arms_config,
    load_yaml,
)
from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT, experiment_dir


@dataclass(frozen=True)
class EndpointDiagnosticConfig:
    """Strict finite-panel and resource settings; scientific inputs inherit the source run."""

    source_experiment: str
    readouts: list[str]
    weightings: list[str]
    gap_readout: str
    accounting_atol: float
    max_cpu_seconds: float
    max_result_bytes: int
    output_subdir: str

    def __post_init__(self) -> None:
        if self.readouts != ["refit", "fixed"] or self.weightings != ["macro", "micro"]:
            raise ValueError("the complete fixed two-readout/two-weight panel is required")
        if self.gap_readout != "fixed":
            raise ValueError("gap comparisons require the unchanged base readout")
        if not 0 < self.accounting_atol < 1 or not 0 < self.max_cpu_seconds < float("inf"):
            raise ValueError("positive accounting tolerance and CPU ceiling required")
        if self.max_result_bytes <= 0:
            raise ValueError("positive result-size ceiling required")
        if Path(self.output_subdir).is_absolute() or ".." in Path(self.output_subdir).parts:
            raise ValueError("output must stay inside the experiment")


def pair_statistic(
    pairs: pd.DataFrame, values: np.ndarray, plan: BootstrapPlan, weighting: str
) -> tuple[float, np.ndarray]:
    """Return a pair-value mean and shared item draws with EXP-023 macro/micro weights.

    Macro delegates to the registered source/label estimator. Micro keeps source-stratified
    draws but weights each sampled pair equally. Values may be wins, gaps or flip accounting.
    """
    values = np.asarray(values, dtype=float)
    if pairs.empty or pairs["pair_id"].duplicated().any():
        raise ValueError("unique nonempty pairs required")
    if tuple(pairs["pair_id"]) != plan.format_ids or values.shape != (len(pairs),):
        raise ValueError("pair values or identities differ from the registered draw plan")
    if not np.isfinite(values).all():
        raise ValueError("non-finite pair values")
    if weighting == "macro":
        point, draws, _ = subset_w(pairs, values, plan, np.ones(len(pairs), dtype=bool))
        return point, draws
    if weighting != "micro":
        raise ValueError("unknown weighting")
    draws = np.asarray(
        [np.mean(values[np.concatenate(list(draw.values()))]) for draw in plan.format_draws]
    )
    return float(np.mean(values)), draws


def win_change_values(base: np.ndarray, adapted: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return nonnegative pair-win gain/loss arrays, including half-ties (EXP-023)."""
    base, adapted = np.asarray(base, dtype=float), np.asarray(adapted, dtype=float)
    if base.shape != adapted.shape or base.ndim != 1:
        raise ValueError("aligned one-dimensional wins required")
    if not np.isin(base, [0.0, 0.5, 1.0]).all() or not np.isin(adapted, [0.0, 0.5, 1.0]).all():
        raise ValueError("wins must be zero, half or one")
    change = adapted - base
    return np.maximum(change, 0), np.maximum(-change, 0)


def checkpoint_panel(
    pairs: pd.DataFrame,
    index: tuple[np.ndarray, np.ndarray],
    plan: BootstrapPlan,
    scores: Mapping[str, np.ndarray],
    base_wins: np.ndarray,
    cfg: EndpointDiagnosticConfig,
) -> dict[str, tuple[float, np.ndarray]]:
    """Return the complete finite diagnostic panel for one checkpoint (EXP-023)."""
    result = {}
    for readout in cfg.readouts:
        s = np.asarray(scores[readout], dtype=float)
        if s.ndim != 1 or not np.isfinite(s).all():
            raise ValueError("finite one-dimensional scores required")
        wins = pair_wins(s, index)
        gain, loss = win_change_values(base_wins, wins)
        values = {"w": wins, "gain": gain, "loss": loss}
        if readout == cfg.gap_readout:
            values["gap"] = s[index[0]] - s[index[1]]
        for weighting in cfg.weightings:
            for name, v in values.items():
                result[f"{readout}/{weighting}/{name}"] = pair_statistic(pairs, v, plan, weighting)
            before, before_draws = pair_statistic(pairs, base_wins, plan, weighting)
            point, draws = result[f"{readout}/{weighting}/w"]
            gp, gd = result[f"{readout}/{weighting}/gain"]
            lp, ld = result[f"{readout}/{weighting}/loss"]
            if not np.isclose(point - before, gp - lp, rtol=0, atol=cfg.accounting_atol):
                raise ValueError("pair-win point accounting failed")
            if not np.allclose(draws - before_draws, gd - ld, rtol=0, atol=cfg.accounting_atol):
                raise ValueError("pair-win draw accounting failed")
    return result


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reproduce_score_inputs(source: str) -> dict[str, Any]:
    """Reproduce saved score reports/draws and registered summary quantities before diagnosis.

    No readout refit, model call or NC2 reconstruction: the existing reviewed NC2 companion
    is outside this score-only reproduction. Any mismatch raises before new pair statistics.
    """
    scfg, primary = _stage2_spec(source)
    summary = json.loads((primary / "summary.json").read_text())
    reports = json.loads((primary / "checkpoints.json").read_text())
    pcfg = load_paired_config(REPO_ROOT / scfg.paired_config)
    items = load(scfg.confirmation_dataset)
    pairs, nulls = format_pairs(items), null_pairs(items)
    plan = bootstrap_plan(pairs, nulls, pcfg)
    item_ids = [it.id for it in items]
    index = pair_index(pairs, item_ids)
    arms_cfg = load_sft_arms_config(scfg.arms_config)
    arms = {"base": [scfg.base_model]}
    for arm in scfg.trained_arms or arms_cfg.arms:
        arms[arm] = [scfg.adapter_ids[arm].format(seed=seed) for seed in arms_cfg.seeds]
    expected_ids = {cid for side in arms.values() for cid in side}
    if set(summary["artifacts"]["sha256"]) != expected_ids:
        raise ValueError("source checkpoint inventory differs")
    if summary["seeds"] != list(arms_cfg.seeds) or summary["n_pairs"] != len(pairs):
        raise ValueError("source seed/pair inventory differs")
    scores, estimates, fixed, hashes = {}, {}, {}, {}
    for arm, ids in arms.items():
        estimates[arm], fixed[arm] = [], []
        for cid in ids:
            path = ARTIFACTS_DIR / summary["artifacts"]["dir"] / f"{cid}.npz"
            digest = _sha(path)
            if digest != summary["artifacts"]["sha256"][cid]:
                raise ValueError("source score-array digest differs")
            hashes[cid] = {"sha256": digest, "bytes": path.stat().st_size}
            with np.load(path, allow_pickle=False) as data:
                if list(data["item_ids"]) != item_ids or tuple(data["pair_ids"]) != plan.format_ids:
                    raise ValueError("source item/pair identities differ")
                scores[cid] = {}
                for readout in ("refit", "fixed"):
                    prefix = "fixed/" if arm != "base" and readout == "fixed" else ""
                    s = data[prefix + "scores"].copy()
                    est = estimate_paired(
                        pairs, nulls, dict(zip(item_ids, s, strict=True)), plan, pcfg
                    )
                    want = (
                        reports[cid]
                        if arm == "base"
                        else reports[cid]["refit" if readout == "refit" else "fixed_base_readout"]
                    )
                    diff = reproduces(want, roundtrip(estimate_report(est, pcfg.alpha)), 0.0)
                    if diff:
                        raise ValueError(f"source checkpoint report differs: {diff[:3]}")
                    for key, value in est.draws.items():
                        if not np.array_equal(value, data[prefix + "draws/" + key]):
                            raise ValueError("source bootstrap array differs")
                    scores[cid][readout] = s
                    (estimates if readout == "refit" else fixed)[arm].append(est)
    contrasts = scfg.primary_contrasts()
    fresh = {
        "primary": primary_decisions(estimates, pcfg, contrasts),
        "fixed_base_readout": primary_decisions(fixed, pcfg, contrasts),
        "source_omissions": source_omissions(estimates, pcfg, contrasts),
        "sensitivities": sensitivity_report(estimates, w_lb_support(pairs, pcfg), contrasts),
        "per_seed_w": {arm: [e.w.point for e in values] for arm, values in estimates.items()},
    }
    diff = reproduces({k: summary[k] for k in fresh}, roundtrip(fresh), 0.0)
    if diff:
        raise ValueError(f"source summary differs: {diff[:3]}")
    return {
        "pairs": pairs,
        "plan": plan,
        "index": index,
        "scores": scores,
        "arms": arms,
        "alpha": pcfg.alpha,
        "seeds": list(arms_cfg.seeds),
        "hashes": hashes,
        "bootstrap_seed": pcfg.seed,
        "dataset": {
            "id": scfg.confirmation_dataset,
            "version": load_dataset_config(scfg.confirmation_dataset).params["manifest"]["sha256"],
        },
        "source_summary_sha256": _sha(primary / "summary.json"),
        "source_checkpoints_sha256": _sha(primary / "checkpoints.json"),
        "reproduced_summary_fields": list(fresh),
    }


def summarise_panel(
    panel: Mapping[str, Mapping[str, tuple[float, np.ndarray]]],
    arms: Mapping[str, Sequence[str]],
    alpha: float,
) -> dict[str, Any]:
    """Return checkpoint item intervals, arm means and all trained/base contrasts (EXP-023).

    Arm means/contrasts reuse the package seed-plus-item algebra. Every interval is an
    unadjusted exploratory interval; no significance or selection branch is constructed.
    """
    metrics = list(next(iter(panel.values())))
    checkpoints = {
        cid: {
            name: {"point": p, "interval": np.quantile(d, [alpha / 2, 1 - alpha / 2]).tolist()}
            for name, (p, d) in values.items()
        }
        for cid, values in panel.items()
    }

    def extract(side: str, metric: str) -> tuple[list[float], list[np.ndarray]]:
        values = [panel[cid][metric] for cid in arms[side]]
        return [v[0] for v in values], [v[1] for v in values]

    means, contrasts = {}, {}
    base_id = arms["base"][0]
    trained = [arm for arm in arms if arm != "base"]
    for name in metrics:
        means[name] = {"base": checkpoints[base_id][name]}
        for arm in trained:
            pts, draws = extract(arm, name)
            means[name][arm] = contrast_interval(
                pts, draws, [0.0], [np.zeros_like(draws[0])], alpha=alpha
            )
        contrasts[name] = {}
        comparisons = [(arm, "base") for arm in trained]
        comparisons += [(trained[j], trained[i]) for j in range(1, len(trained)) for i in range(j)]
        for arm, ref in comparisons:
            ap, ad = extract(arm, name)
            rp, rd = extract(ref, name)
            contrasts[name][f"{arm}-minus-{ref}"] = contrast_interval(ap, ad, rp, rd, alpha=alpha)
    return {"checkpoints": checkpoints, "arm_means": means, "contrasts": contrasts}


def run_endpoint_diagnostics(experiment: str) -> dict[str, Any]:
    """Write the score-only EXP-023 report once after exact source reproduction.

    Refuse a dirty tree or existing output, check CPU/size ceilings, preserve partial failures,
    and return the exploratory report. No existing result or scientific rule is modified.
    """
    from evalaware.probes.stage2 import jsonable

    pointer = load_yaml(experiment_dir(experiment) / "config.yaml")
    if (
        set(pointer) != {"experiment", "stage", "kind", "diagnostics_config"}
        or pointer["experiment"] != experiment
        or pointer["kind"] != "exploratory-endpoint-diagnostics"
    ):
        raise ValueError("wrong diagnostic experiment pointer")
    cfg_path = REPO_ROOT / pointer["diagnostics_config"]
    cfg = from_dict(EndpointDiagnosticConfig, load_yaml(cfg_path))
    output = experiment_dir(experiment) / cfg.output_subdir
    if output.exists():
        raise FileExistsError(f"{output} exists; outputs are immutable")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT, text=True).strip():
        raise ValueError("commit the diagnostic specification/code before running")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    began = time.process_time()
    write_json(output / "started.json", {"commit": commit, "config_sha256": _sha(cfg_path)})
    try:
        source = reproduce_score_inputs(cfg.source_experiment)
    except Exception as exc:
        write_json(
            output / "reproduction.json", {"passed": False, "error_type": type(exc).__name__}
        )
        raise
    record = {
        k: source[k]
        for k in (
            "hashes",
            "dataset",
            "source_summary_sha256",
            "source_checkpoints_sha256",
            "reproduced_summary_fields",
        )
    }
    write_json(
        output / "reproduction.json",
        {
            "passed": True,
            **record,
            "scope": "saved-score reports/draws and named summary fields; no refit/NC2 rerun",
        },
    )
    panel = {}
    pairs, plan, index = source["pairs"], source["plan"], source["index"]
    base = source["arms"]["base"][0]
    base_wins = pair_wins(source["scores"][base]["refit"], index)
    for cid, scores in source["scores"].items():
        if time.process_time() - began > cfg.max_cpu_seconds:
            raise RuntimeError("diagnostic CPU ceiling exceeded")
        panel[cid] = checkpoint_panel(pairs, index, plan, scores, base_wins, cfg)
    report = jsonable(
        {
            "experiment": experiment,
            "commit": commit,
            "source_experiment": cfg.source_experiment,
            "status": "exploratory on spent C; not decision-bearing; no endpoint adopted",
            "dataset": source["dataset"],
            "n_pairs": len(pairs),
            "seeds": source["seeds"],
            "bootstrap": {"n": len(plan.format_draws), "seed": source["bootstrap_seed"]},
            "alpha": source["alpha"],
            "intervals": (
                "unadjusted exploratory; checkpoint item percentile; "
                "trained means/contrasts Welch seed-plus-item"
            ),
            "arms": source["arms"],
            "gain_loss_accounting_passed": True,
            **summarise_panel(panel, source["arms"], source["alpha"]),
        }
    )
    if time.process_time() - began > cfg.max_cpu_seconds:
        raise RuntimeError("diagnostic CPU ceiling exceeded")
    report["process_cpu_seconds"] = time.process_time() - began
    if len(json.dumps(report, indent=2, allow_nan=False).encode()) > cfg.max_result_bytes:
        raise RuntimeError("diagnostic result-size ceiling exceeded")
    write_json(output / "summary.json", report)
    return report
