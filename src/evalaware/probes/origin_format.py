"""Pooled signed source-label discrimination versus paired-format W (ADR-0035)."""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.data.assigned_context import digest_file, write_once
from evalaware.probes.context_information import budget, finish
from evalaware.probes.endpoint_diagnostics import (
    pair_statistic,
    reproduce_score_inputs,
    summarise_panel,
)
from evalaware.probes.format_validation import label_diagnostics
from evalaware.probes.specificity import pair_wins
from evalaware.probes.stage2 import jsonable
from evalaware.stats.auroc import auroc
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT, experiment_dir


@dataclass(frozen=True)
class OriginFormatConfig:
    """Fixed source and complete two-readout/four-quantity exploratory family."""

    id: str
    experiment: str
    artifact_dir: str
    source_experiment: str
    baseline_summary: str
    baseline_summary_sha256: str
    max_cpu_seconds: float
    build_cpu_reservation: float
    max_artifact_bytes: int

    def __post_init__(self) -> None:
        if (
            self.id != "origin-format-profile-v1"
            or self.source_experiment != "EXP-022-s3-wildbench-r128"
            or self.artifact_dir != "artifacts/EXP-031"
            or not self.experiment.startswith("EXP-031-")
        ):
            raise ValueError("fixed source/complete-profile version required")
        if Path(self.baseline_summary).is_absolute() or ".." in Path(self.baseline_summary).parts:
            raise ValueError("repository-relative pinned baseline required")
        if (
            not 0 <= self.build_cpu_reservation < self.max_cpu_seconds <= 3600
            or not 0 < self.max_artifact_bytes <= 5_000_000
        ):
            raise ValueError("bounded cumulative CPU/new-byte envelope required")


def load_origin_format_config(path: Path) -> OriginFormatConfig:
    """Load strict source/budget YAML, inheriting all old seeds/draws/weights unchanged."""
    return from_dict(OriginFormatConfig, load_yaml(path))


def rendering_statistics(
    pairs: Any, index: tuple[np.ndarray, np.ndarray], scores: np.ndarray, plan: Any
) -> dict[str, tuple[float, np.ndarray]]:
    """Return macro W and pooled positive-origin AUROC in each rendering plus paired delta.

    Only format-pair items enter each AUROC, exactly as format_validation.label_diagnostics.
    Shared source-stratified whole-pair draws preserve rendering/head/model dependence.
    Positive labels stay fixed; AUROC<.5 is reverse association, not information absence.
    """
    scores = np.asarray(scores)
    if scores.ndim != 1 or not np.isfinite(scores).all():
        raise ValueError("finite saved score vector required")
    y = pairs["label"].to_numpy()
    if len(y) != len(index[0]) or len(y) != len(index[1]) or set(y) != {0, 1}:
        raise ValueError("same complete paired cohort with both origin labels required")
    draws = [np.concatenate(list(d.values())) for d in plan.format_draws]
    result = {"w": pair_statistic(pairs, pair_wins(scores, index), plan, "macro")}
    for label, indices in zip(("auc_b", "auc_f"), index, strict=True):
        s = scores[indices]
        result[label] = (float(auroc(y, s)), np.asarray([auroc(y[ix], s[ix]) for ix in draws]))
    result["auc_b_minus_f"] = (
        result["auc_b"][0] - result["auc_f"][0],
        result["auc_b"][1] - result["auc_f"][1],
    )
    return result


def source_inputs(cfg: OriginFormatConfig) -> tuple[dict[str, Any], dict[str, Any]]:
    """Reproduce original summaries/arrays and known R-E4 baseline AUROCs only.

    No trained-checkpoint AUROC is evaluated during source preparation; all its W scores were
    already known. The original base conditional AUROCs are explicitly spent prior evidence.
    """
    budget(cfg)
    p = REPO_ROOT / cfg.baseline_summary
    if digest_file(p) != cfg.baseline_summary_sha256:
        raise ValueError("known baseline summary changed")
    src = reproduce_score_inputs(cfg.source_experiment)
    base = src["arms"]["base"][0]
    baseline = json.loads(p.read_text())["reported_not_decision_bearing"]["diagnostics"][base][
        "label_aurocs"
    ]
    mapped = {}
    for rendering, indices in zip(("b", "f"), src["index"], strict=True):
        mapped.update(
            zip(src["pairs"][rendering + "_id"], src["scores"][base]["refit"][indices], strict=True)
        )
    if label_diagnostics(src["pairs"], mapped, src["plan"], src["alpha"]) != baseline:
        raise ValueError("known R-E4 conditional baseline AUROC does not reproduce exactly")
    frozen = {
        "id": cfg.id,
        "dataset": src["dataset"],
        "n_pairs": len(src["pairs"]),
        "origin_label_counts": {
            str(k): int(v) for k, v in src["pairs"]["label"].value_counts().items()
        },
        "seeds": src["seeds"],
        "bootstrap_seed": src["bootstrap_seed"],
        "score_hashes": src["hashes"],
        "source_summary_sha256": src["source_summary_sha256"],
        "source_checkpoints_sha256": src["source_checkpoints_sha256"],
        "reproduced_summary_fields": src["reproduced_summary_fields"],
        "known_base_label_aurocs_exact": baseline,
        "baseline_summary_sha256": cfg.baseline_summary_sha256,
        "new_trained_label_aurocs": "not computed in preparation",
    }
    budget(cfg)
    return src, frozen


def prepare(path: Path) -> dict[str, Any]:
    """Freeze old-score reproduction/identities and known base diagnostics before new AUROCs."""
    cfg = load_origin_format_config(path)
    _, frozen = source_inputs(cfg)
    frozen["config_sha256"] = digest_file(path)
    write_once(experiment_dir(cfg.experiment) / "results/preparation.json", frozen)
    budget(cfg)
    return frozen


def run(path: Path, *, started: float) -> dict[str, Any]:
    """Execute all eight fixed families from saved scores, after independent clean admission."""
    cfg = load_origin_format_config(path)
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT).strip():
        raise ValueError("clean committed origin/format run required")
    result = experiment_dir(cfg.experiment) / "results"
    review = json.loads((result / "preuse-review.json").read_text())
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
        "docs/decisions/ADR-0035-origin-format-score-profile.md",
        f"experiments/{cfg.experiment}/README.md",
        f"experiments/{cfg.experiment}/config.yaml",
    ]
    if subprocess.check_output(
        ["git", "diff", "--name-only", review["head"], "HEAD", "--", *protected], cwd=REPO_ROOT
    ).strip():
        raise ValueError("reviewed source/score profile changed")
    directory = REPO_ROOT / cfg.artifact_dir / "attempt"
    directory.mkdir(parents=True, exist_ok=False)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    report = {"id": cfg.id, "commit": commit, "decision": "stop-engineering-failure"}
    write_once(directory / "started.json", {"commit": commit, "config_sha256": digest_file(path)})
    try:
        src, frozen = source_inputs(cfg)
        frozen["config_sha256"] = digest_file(path)
        if frozen != json.loads((result / "preparation.json").read_text()):
            raise ValueError("frozen source identity/reproduction changed")
        panel = {}
        hashes = {}
        for cid, sides in src["scores"].items():
            budget(cfg)
            values = {}
            for name in ("refit", "fixed"):
                metrics = rendering_statistics(src["pairs"], src["index"], sides[name], src["plan"])
                values.update({f"{name}/{k}": v for k, v in metrics.items()})
                budget(cfg)
            panel[cid] = values
            with (directory / f"{cid}.npz").open("xb") as out:
                np.savez(out, **{f"draws/{k}": v[1] for k, v in values.items()})
            hashes[cid] = digest_file(directory / f"{cid}.npz")
            print(
                json.dumps(
                    {"checkpoint": cid, "completed": len(panel), "total": len(src["scores"])}
                ),
                flush=True,
            )
        report.update(
            decision="complete-exploratory-origin-format-profile",
            panel=jsonable(summarise_panel(panel, src["arms"], src["alpha"])),
            dataset=src["dataset"],
            n_pairs=len(src["pairs"]),
            seeds=src["seeds"],
            bootstrap_seed=src["bootstrap_seed"],
            draw_artifact_sha256=hashes,
        )
        budget(cfg)
    except Exception as error:
        report.update(error_type=type(error).__name__)
        finish(cfg, report, started=started)
        raise
    return finish(cfg, report, started=started)
