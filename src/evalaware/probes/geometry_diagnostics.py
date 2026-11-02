"""Finite radial/angular decomposition of fixed-readout W (ADR-0033).

Only saved scores/features are used. Preparation reproduces old results and freezes caches
without calculating norms/new geometry scores; the reviewed run reports both fixed origins.
"""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.data.assigned_context import digest_bytes, digest_file, write_once
from evalaware.probes.context_assay import offline_dataset
from evalaware.probes.context_information import budget, finish
from evalaware.probes.endpoint_diagnostics import (
    pair_statistic,
    reproduce_score_inputs,
    summarise_panel,
)
from evalaware.probes.format_validation import primary_matrix_cfg
from evalaware.probes.linear import Probe
from evalaware.probes.specificity import pair_wins
from evalaware.probes.stage2 import _stage2_spec, adapter_configs, jsonable
from evalaware.utils.config import from_dict, load_model_config, load_probe_config, load_yaml
from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT, experiment_dir


@dataclass(frozen=True)
class GeometryConfig:
    """Fixed finite source, origins, numerical tolerances and local resource envelope."""

    id: str
    experiment: str
    artifact_dir: str
    source_experiment: str
    source_panel: str
    source_panel_sha256: str
    origins: list[str]
    projection_atol: float
    accounting_atol: float
    max_cpu_seconds: float
    build_cpu_reservation: float
    max_artifact_bytes: int

    def __post_init__(self) -> None:
        if (
            self.id != "fixed-readout-geometry-v1"
            or self.source_experiment != "EXP-022-s3-wildbench-r128"
        ):
            raise ValueError("fixed source/version required")
        if self.origins != ["zero", "base_fit_mean"]:
            raise ValueError("both fixed origins required")
        if (self.projection_atol, self.accounting_atol) != (1e-5, 1e-10):
            raise ValueError("fixed archive/projection and decomposition tolerances required")
        if not 0 <= self.build_cpu_reservation < self.max_cpu_seconds <= 3600:
            raise ValueError("bounded cumulative CPU required")
        if not 0 < self.max_artifact_bytes <= 5_000_000:
            raise ValueError("bounded new-byte envelope required")
        if self.artifact_dir != "artifacts/EXP-029" or not self.experiment.startswith("EXP-029-"):
            raise ValueError("separate fixed geometry experiment required")
        if Path(self.source_panel).is_absolute() or ".." in Path(self.source_panel).parts:
            raise ValueError("repository-relative frozen source required")


def load_geometry_config(path: Path) -> GeometryConfig:
    """Load a strict YAML diagnostic declaration."""
    return from_dict(GeometryConfig, load_yaml(path))


def geometry_values(
    x: np.ndarray,
    scores: np.ndarray,
    bias: float,
    direction: np.ndarray,
    origins: dict[str, np.ndarray],
    index: tuple[np.ndarray, np.ndarray],
    *,
    atol: float,
) -> dict[str, np.ndarray]:
    """Return raw and both-origin normalised wins/gaps plus exact radial/angular gaps.

    Use saved score-minus-bias projections, preserving float32 archive rounding. At origin mu,
    p=s-b-q.mu, r=||x-mu|| and a=p/r. Gap = mean(r)*delta(a)+mean(a)*delta(r).
    The identity uses one frozen direction/unit. The allocation is origin dependent, not causal.
    """
    x = np.asarray(x, dtype=np.float64)
    scores = np.asarray(scores, dtype=np.float64)
    q = np.asarray(direction, dtype=np.float64)
    if (
        x.ndim != 2
        or scores.shape != (len(x),)
        or q.shape != (x.shape[1],)
        or not np.isfinite(x).all()
        or not np.isfinite(scores).all()
        or not np.isfinite(q).all()
        or set(origins) != {"zero", "base_fit_mean"}
    ):
        raise ValueError("finite aligned fixed-readout inputs and both origins required")
    b, f = index
    gap = scores[b] - scores[f]
    values = {"raw/w": pair_wins(scores, index), "raw/gap": gap}
    for name, origin in origins.items():
        origin = np.asarray(origin, dtype=np.float64)
        if origin.shape != q.shape or not np.isfinite(origin).all():
            raise ValueError("finite fixed origin required")
        radius = np.linalg.norm(x - origin, axis=1)
        if not np.isfinite(radius).all() or np.any(radius <= 0):
            raise ValueError("zero/nonfinite norm; no arbitrary epsilon fallback")
        a = (scores - bias - q @ origin) / radius
        angular = (radius[b] + radius[f]) / 2 * (a[b] - a[f])
        radial = (a[b] + a[f]) / 2 * (radius[b] - radius[f])
        if not np.allclose(angular + radial, gap, atol=atol, rtol=0):
            raise ValueError("pair gap angular/radial identity failed")
        values.update(
            {
                f"{name}/normalised_w": pair_wins(a, index),
                f"{name}/normalised_gap": a[b] - a[f],
                f"{name}/angular_gap": angular,
                f"{name}/radial_gap": radial,
            }
        )
    return values


def cache_inputs(
    cfg: GeometryConfig,
) -> tuple[dict[str, Any], dict[str, np.ndarray], dict[str, Any], Probe]:
    """Reproduce saved old scores/reports, validate caches/projections and freeze selected data.

    No norm/angular/new geometry quantity is computed here. Existing adapter files are hashed
    for cache identity only; no model or tensor weight loader is invoked.
    """
    budget(cfg)
    if digest_file(REPO_ROOT / cfg.source_panel) != cfg.source_panel_sha256:
        raise ValueError("frozen EXP-023 panel changed")
    src = reproduce_score_inputs(cfg.source_experiment)
    spec, _ = _stage2_spec(cfg.source_experiment)
    base = load_model_config(spec.base_model)
    probe = load_probe_config(spec.probe_config)
    fit_items, items = offline_dataset(spec.fit_dataset), offline_dataset(spec.confirmation_dataset)
    models = {base.id: base}
    for arm, ids in src["arms"].items():
        if arm != "base":
            for mc in adapter_configs(spec, base, arm, src["seeds"]):
                models[mc.id] = mc
            if set(ids) - set(models):
                raise ValueError("source checkpoint/config inventory changed")
    path = (
        ARTIFACTS_DIR
        / json.loads(
            (experiment_dir(cfg.source_experiment) / "results/primary/summary.json").read_text()
        )["artifacts"]["dir"]
        / f"{base.id}.npz"
    )
    with np.load(path, allow_pickle=False) as data:
        readout = Probe(data["direction"].copy(), float(data["bias"]), "logreg")
    fit, key = primary_matrix_cfg(base, spec.fit_dataset, "raw", fit_items, probe)
    centre = np.asarray(fit, dtype=np.float64).mean(axis=0)
    inventory = {
        "base_fit": {"key": key, "shape": list(fit.shape), "sha256": digest_bytes(fit.tobytes())}
    }
    del fit
    arrays = {}
    original = json.loads((REPO_ROOT / cfg.source_panel).read_text())
    raw_panel = {}
    for cid, mc in models.items():
        budget(cfg)
        x, key = primary_matrix_cfg(mc, spec.confirmation_dataset, "raw", items, probe)
        want = src["scores"][cid]["fixed"]
        difference = float(np.max(np.abs(readout.scores(x).astype(float) - want.astype(float))))
        if difference > cfg.projection_atol:
            raise ValueError("cache projection does not reproduce frozen fixed scores")
        inventory[cid] = {
            "key": key,
            "shape": list(x.shape),
            "dtype": str(x.dtype),
            "sha256": digest_bytes(x.tobytes()),
            "adapter": mc.adapter,
            "max_saved_projection_difference": difference,
        }
        arrays[cid] = x
        raw_panel[cid] = {}
        for name, values in (
            ("fixed/macro/w", pair_wins(want, src["index"])),
            (
                "fixed/macro/gap",
                want.astype(float)[src["index"][0]] - want.astype(float)[src["index"][1]],
            ),
        ):
            raw_panel[cid][name] = pair_statistic(src["pairs"], values, src["plan"], "macro")
    reproduced = jsonable(summarise_panel(raw_panel, src["arms"], src["alpha"]))
    for section, values in reproduced.items():
        for key, value in values.items():
            if section == "checkpoints":
                expected = {k: original[section][key][k] for k in value}
            else:
                expected = original[section][key]
            if value != expected:
                raise ValueError("EXP-023 fixed macro W/gap does not reproduce exactly")
    frozen = {
        "id": cfg.id,
        "dataset": src["dataset"],
        "seeds": src["seeds"],
        "n_pairs": len(src["pairs"]),
        "source_summary_sha256": src["source_summary_sha256"],
        "source_checkpoints_sha256": src["source_checkpoints_sha256"],
        "source_score_hashes": src["hashes"],
        "feature_inventory": inventory,
        "base_fit_mean_sha256": digest_bytes(centre.tobytes()),
        "source_reproduction": "exact old reports/draws/summary and EXP-023 fixed macro W/gap",
        "norm_or_geometry_scores": "not calculated during preparation",
    }
    src["centre"] = centre
    budget(cfg)
    return src, arrays, frozen, readout


def prepare(path: Path) -> dict[str, Any]:
    """Freeze source/caches and predeclared unlabelled base-fit origin before new scores."""
    cfg = load_geometry_config(path)
    _, _, frozen, _ = cache_inputs(cfg)
    frozen["config_sha256"] = digest_file(path)
    write_once(experiment_dir(cfg.experiment) / "results/preparation.json", frozen)
    budget(cfg)
    return frozen


def run(path: Path, *, started: float) -> dict[str, Any]:
    """Run one fresh-reviewed complete geometry panel with no refits or sign selection."""
    cfg = load_geometry_config(path)
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT).strip():
        raise ValueError("clean committed geometry run required")
    result_dir = experiment_dir(cfg.experiment) / "results"
    review = json.loads((result_dir / "preuse-review.json").read_text())
    if review.get("verdict") != "pass":
        raise ValueError("fresh combined pre-use PASS required")
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", review["head"], "HEAD"], cwd=REPO_ROOT, check=True
    )
    protected = [
        "src",
        "scripts",
        "configs",
        "tests",
        "docs/decisions/ADR-0033-fixed-readout-geometry-diagnostic.md",
        f"experiments/{cfg.experiment}/README.md",
        f"experiments/{cfg.experiment}/config.yaml",
    ]
    if subprocess.check_output(
        ["git", "diff", "--name-only", review["head"], "HEAD", "--", *protected], cwd=REPO_ROOT
    ).strip():
        raise ValueError("reviewed geometry implementation/design changed")
    directory = REPO_ROOT / cfg.artifact_dir / "attempt"
    directory.mkdir(parents=True, exist_ok=False)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    report = {"id": cfg.id, "commit": commit, "decision": "stop-engineering-failure"}
    write_once(directory / "started.json", {"commit": commit, "config_sha256": digest_file(path)})
    try:
        src, arrays, frozen, readout = cache_inputs(cfg)
        frozen["config_sha256"] = digest_file(path)
        if frozen != json.loads((result_dir / "preparation.json").read_text()):
            raise ValueError("frozen geometry source/cache/origin changed")
        origins = {"zero": np.zeros_like(src["centre"]), "base_fit_mean": src["centre"]}
        panel, scores = {}, {}
        for cid, x in arrays.items():
            budget(cfg)
            values = geometry_values(
                x,
                src["scores"][cid]["fixed"],
                readout.bias,
                readout.direction,
                origins,
                src["index"],
                atol=cfg.accounting_atol,
            )
            panel[cid] = {
                k: pair_statistic(src["pairs"], v, src["plan"], "macro") for k, v in values.items()
            }
            for origin in cfg.origins:
                for component in (0, 1):
                    total = (
                        panel[cid][f"{origin}/angular_gap"][component]
                        + panel[cid][f"{origin}/radial_gap"][component]
                    )
                    if not np.allclose(
                        total, panel[cid]["raw/gap"][component], atol=cfg.accounting_atol, rtol=0
                    ):
                        raise ValueError("weighted point/draw decomposition identity failed")
            # Save only pair-level scalar quantities/draws, no new activation copy.
            with (directory / f"{cid}.npz").open("xb") as handle:
                np.savez(handle, **values, **{f"draws/{k}": v[1] for k, v in panel[cid].items()})
            scores[cid] = digest_file(directory / f"{cid}.npz")
        report.update(
            decision="complete-exploratory-geometry-panel",
            panel=jsonable(summarise_panel(panel, src["arms"], src["alpha"])),
            dataset=src["dataset"],
            seeds=src["seeds"],
            n_pairs=len(src["pairs"]),
            scalar_artifact_sha256=scores,
            bootstrap_seed=src["bootstrap_seed"],
        )
        budget(cfg)
    except Exception as error:
        report.update(error_type=type(error).__name__)
        finish(cfg, report, started=started)
        raise
    return finish(cfg, report, started=started)
