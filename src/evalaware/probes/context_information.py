"""Cache-only source admission, fixed grouped probes and reporting (ADR-0030).

No neural model/tokenizer is loaded. Source reproduction precedes every new probe score;
both final probes are persisted before the held-out-from-fit inputs are scored.
"""

from __future__ import annotations

import dataclasses
import json
import resource
import subprocess
import time
import warnings
from pathlib import Path
from typing import Any, Protocol

import numpy as np
from sklearn.exceptions import ConvergenceWarning

from evalaware.data.assigned_context import canonical_json, digest_bytes, digest_file, write_once
from evalaware.data.elicitation import ElicitationRow, audit_rows, load_bundle, schedule
from evalaware.probes.linear import Probe, cv_splits, train_logreg_probe
from evalaware.stats.auroc import auroc
from evalaware.stats.context_information import information_profile
from evalaware.stats.elicitation import diagnostic_report
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT, experiment_dir


@dataclasses.dataclass(frozen=True)
class InformationConfig:
    """Strict released source/split/readout/resource declaration, never an LM config."""

    id: str
    experiment: str
    source_config: str
    source_config_sha256: str
    source_result_sha256: dict[str, str]
    source_manifest_sha256: str
    artifact_dir: str
    fit_parents: list[str]
    test_parents: list[str]
    c_grid: list[float]
    cv_folds: int
    seed: int
    bootstrap_draws: int
    alpha: float
    max_iter: int
    max_fits: int
    layer: int
    width: int
    max_cpu_seconds: float
    build_cpu_reservation: float
    max_artifact_bytes: int

    def __post_init__(self) -> None:
        if self.fit_parents != [f"development-{i:03d}" for i in range(4)] or self.test_parents != [
            f"development-{i:03d}" for i in range(4, 8)
        ]:
            raise ValueError("fixed disjoint original-index split required")
        recipes = {
            "cached-context-information-v1": ("EXP-027", 1000),
            "cached-context-information-v2": ("EXP-028", 10000),
        }
        if self.id not in recipes:
            raise ValueError("registered versioned probe recipe required")
        experiment_id, max_iter = recipes[self.id]
        if (self.c_grid, self.cv_folds, self.seed, self.max_iter, self.max_fits) != (
            [0.01, 0.1, 1, 10],
            4,
            0,
            max_iter,
            34,
        ):
            raise ValueError("fixed grouped true/permutation recipe required")
        if (self.bootstrap_draws, self.alpha, self.layer, self.width) != (1000, 0.05, 16, 4096):
            raise ValueError("fixed uncertainty/feature contract required")
        if not 0 <= self.build_cpu_reservation < self.max_cpu_seconds <= 3600:
            raise ValueError("released cumulative CPU envelope exceeded")
        if not 0 < self.max_artifact_bytes <= 5_000_000:
            raise ValueError("released new-byte envelope exceeded")
        if set(self.source_result_sha256) != {
            "development",
            "finalization",
            "postrun-selfcheck",
            "preparation",
        }:
            raise ValueError("complete frozen source receipts required")
        for path in (self.source_config, self.artifact_dir):
            if Path(path).is_absolute() or ".." in Path(path).parts:
                raise ValueError("repository-relative paths required")
        if self.artifact_dir != f"artifacts/{experiment_id}" or not self.experiment.startswith(
            experiment_id + "-"
        ):
            raise ValueError("separate experiment output required")


def load_information_config(path: Path) -> InformationConfig:
    """Load YAML with unknown fields rejected by the repository dataclass validator."""
    return from_dict(InformationConfig, load_yaml(path))


def cpu_seconds() -> float:
    """Return full process/child CPU since process startup, including library imports."""
    return sum(
        r.ru_utime + r.ru_stime
        for r in (
            resource.getrusage(resource.RUSAGE_SELF),
            resource.getrusage(resource.RUSAGE_CHILDREN),
        )
    )


class BudgetConfig(Protocol):
    """Shared local CPU/new-byte terminal accounting fields, without a scientific recipe."""

    artifact_dir: str
    experiment: str
    max_cpu_seconds: float
    build_cpu_reservation: float
    max_artifact_bytes: int


def output_bytes(cfg: BudgetConfig) -> int:
    """Count all new artifact and small-result files, never the reused source cache."""
    return sum(
        p.stat().st_size
        for root in (REPO_ROOT / cfg.artifact_dir, experiment_dir(cfg.experiment) / "results")
        if root.exists()
        for p in root.rglob("*")
        if p.is_file()
    )


class InformationResourceError(RuntimeError):
    """A released cumulative CPU or new-byte ceiling was reached."""


def budget(cfg: BudgetConfig) -> None:
    """Check conservative build reservation plus complete runtime CPU and all output bytes."""
    if (
        cfg.build_cpu_reservation + cpu_seconds() >= cfg.max_cpu_seconds
        or output_bytes(cfg) > cfg.max_artifact_bytes
    ):
        raise InformationResourceError("cumulative CPU/new-byte limit")


def split_indices(
    rows: list[ElicitationRow], cfg: InformationConfig
) -> tuple[np.ndarray, np.ndarray]:
    """Return strict fit/test indices; no parent variant or fixed control can cross sides."""
    fit = np.array(
        [i for i, r in enumerate(rows) if r.stage == "S4" and r.parent in cfg.fit_parents]
    )
    test = np.array(
        [i for i, r in enumerate(rows) if r.stage in ("S4", "R") and r.parent in cfg.test_parents]
    )
    if len(fit) != 512 or len(test) != 768 or len(set(fit) & set(test)):
        raise ValueError("complete fixed fit/test inventory required")
    for p in cfg.fit_parents + cfg.test_parents:
        sub = [r for r in rows if r.parent == p and r.stage == "S4"]
        if len(sub) != 128 or sum(r.y for r in sub) != 64:
            raise ValueError("balanced complete source parent required")
    return fit, test


def reproduce_cache(
    cfg: InformationConfig,
) -> tuple[list[ElicitationRow], np.ndarray, dict[str, Any]]:
    """Exactly reproduce EXP-026 behavior/inventory and return canonical float16 features.

    Every source receipt, bank/manifest, intent, chunk and feature digest is checked before
    any fit/score. The only arrays loaded are the existing diagnostic cache.
    """
    source_path = REPO_ROOT / cfg.source_config
    if digest_file(source_path) != cfg.source_config_sha256:
        raise ValueError("source runtime config changed")
    sc, plan, _ = load_bundle(source_path)
    if (sc.layer, sc.width) != (cfg.layer, cfg.width):
        raise ValueError("source feature contract changed")
    result_dir = experiment_dir(sc.experiment) / "results"
    records = {}
    for name, sha in cfg.source_result_sha256.items():
        path = result_dir / f"{name}.json"
        if digest_file(path) != sha:
            raise ValueError("source receipt changed")
        records[name] = json.loads(path.read_text())
    if (result_dir / "resource-stop.json").exists() or records["finalization"]["decision"] != (
        "no-nominee-development-failure"
    ):
        raise ValueError("source terminal branch changed")
    manifest_path = REPO_ROOT / sc.data_dir / "manifest.json"
    if digest_file(manifest_path) != cfg.source_manifest_sha256:
        raise ValueError("source manifest changed")
    manifest = json.loads(manifest_path.read_text())
    if manifest != records["preparation"] or manifest["config_sha256"] != digest_file(source_path):
        raise ValueError("source preparation/config mismatch")
    bank_path = REPO_ROOT / sc.data_dir / "development.json"
    if digest_file(bank_path) != manifest["bank_sha256"]:
        raise ValueError("source bank changed")
    bank = json.loads(bank_path.read_text())
    rows = [ElicitationRow(**r) for r in bank["rows"]]
    audit_rows(rows, plan)
    for parents in (cfg.fit_parents, cfg.test_parents):
        families = [bank["parents"][p]["family"] for p in parents]
        if sorted(families) != sorted(plan.development["family_order"]):
            raise ValueError("each split must contain one parent per task family")
    fit, test = split_indices(rows, cfg)
    ordered = schedule(rows)
    ids = [r.id for r in ordered]
    if digest_bytes(canonical_json(ids)) != manifest["schedule_sha256"]:
        raise ValueError("source unique schedule changed")
    directory = REPO_ROOT / sc.artifact_dir / "pilot"
    chunks = records["postrun-selfcheck"]["chunk_sha256"]
    expected = [f"{first:04d}.npz" for first in range(0, len(rows), sc.batch_size)]
    if sorted(chunks) != expected or sorted(p.name for p in directory.glob("*.npz")) != expected:
        raise ValueError("source chunk inventory changed")
    if sorted(p.name for p in directory.glob("*-intent.json")) != [
        name.replace(".npz", "-intent.json") for name in expected
    ]:
        raise ValueError("source intent inventory changed")
    features, greedy, logprobs, feature_digests, intent_digests = [], [], [], [], {}
    for first, name in zip(range(0, len(rows), sc.batch_size), expected, strict=True):
        budget(cfg)
        path = directory / name
        if digest_file(path) != chunks[name]:
            raise ValueError("source chunk digest changed")
        intent_path = directory / name.replace(".npz", "-intent.json")
        intent = json.loads(intent_path.read_text())
        last = min(first + sc.batch_size, len(rows))
        if intent != {"ids": ids[first:last], "forwards_reserved": last}:
            raise ValueError("source intent identity/order changed")
        intent_digests[intent_path.name] = digest_file(intent_path)
        with np.load(path, allow_pickle=False) as data:
            x, g, lp = (data[key].copy() for key in ("features", "greedy", "code_logprobs"))
        n = last - first
        if (
            x.shape != (n, cfg.width)
            or x.dtype != np.float16
            or not np.isfinite(x).all()
            or g.shape != (n,)
            or not np.issubdtype(g.dtype, np.integer)
            or lp.shape != (n, 2)
            or not np.isfinite(lp).all()
        ):
            raise ValueError("source feature/behavior shape/dtype/numerics changed")
        features.append(x)
        greedy.append(g)
        logprobs.append(lp)
        feature_digests.append(digest_bytes(x.tobytes()))
    checkpoint = records["development"]
    if feature_digests != checkpoint["feature_chunk_digests"] or checkpoint["forwards"] != len(
        rows
    ):
        raise ValueError("source feature inventory changed")
    positions = {identifier: i for i, identifier in enumerate(ids)}
    order = np.array([positions[r.id] for r in rows])
    reproduced = diagnostic_report(
        rows,
        np.concatenate(greedy)[order],
        np.concatenate(logprobs)[order],
        manifest["tokens"]["codes"],
        plan,
    )
    if reproduced != checkpoint["diagnostics"]:
        raise ValueError("source complete behavioral report does not reproduce exactly")
    frozen = {
        "exact_behavior_reproduction": True,
        "source_version": sc.id,
        "source_run_commit": checkpoint["commit"],
        "source_receipts": cfg.source_result_sha256,
        "manifest_sha256": cfg.source_manifest_sha256,
        "bank_sha256": manifest["bank_sha256"],
        "chunk_sha256": chunks,
        "intent_sha256": intent_digests,
        "fit_ids": [rows[i].id for i in fit],
        "test_ids": [rows[i].id for i in test],
        "fit_parents": cfg.fit_parents,
        "test_parents": cfg.test_parents,
        "feature_payload_sha256": digest_bytes(np.concatenate(features)[order].tobytes()),
        "feature_shape": [len(rows), cfg.width],
        "feature_dtype": "float16",
        "neural_forwards": 0,
    }
    budget(cfg)
    return rows, np.concatenate(features)[order], frozen


def prepare(config_path: Path) -> dict[str, Any]:
    """Freeze actual source reproduction and split without any probe fitting/scoring."""
    cfg = load_information_config(config_path)
    _, _, frozen = reproduce_cache(cfg)
    frozen.update(id=cfg.id, config_sha256=digest_file(config_path))
    write_once(experiment_dir(cfg.experiment) / "results/preparation.json", frozen)
    budget(cfg)
    return frozen


def admit(cfg: InformationConfig, config_path: Path) -> dict[str, Any]:
    """Require clean committed source/spec and a fresh exact-head PASS before real fits."""
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT).strip():
        raise ValueError("commit all changes before fitting")
    result_dir = experiment_dir(cfg.experiment) / "results"
    review = json.loads((result_dir / "preuse-review.json").read_text())
    if review.get("verdict") != "pass":
        raise ValueError("fresh independent pre-use PASS required")
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", review["head"], "HEAD"], cwd=REPO_ROOT, check=True
    )
    protected = [
        "src",
        "scripts",
        "configs",
        "tests",
        "docs/decisions/ADR-0030-cached-context-information-diagnostic.md",
        "docs/decisions/ADR-0032-context-probe-iteration-successor.md",
        f"experiments/{cfg.experiment}/README.md",
        f"experiments/{cfg.experiment}/config.yaml",
    ]
    if subprocess.check_output(
        ["git", "diff", "--name-only", review["head"], "HEAD", "--", *protected], cwd=REPO_ROOT
    ).strip():
        raise ValueError("reviewed code/design changed")
    frozen = json.loads((result_dir / "preparation.json").read_text())
    if frozen["config_sha256"] != digest_file(config_path):
        raise ValueError("frozen runtime changed")
    return frozen


def permuted_labels(y: np.ndarray, groups: np.ndarray, *, seed: int) -> np.ndarray:
    """Shuffle within each sorted fit parent once, retaining all within-parent class counts."""
    rng = np.random.default_rng(seed)
    shuffled = np.asarray(y).copy()
    for parent in sorted(set(groups)):
        ix = np.flatnonzero(groups == parent)
        shuffled[ix] = rng.permutation(shuffled[ix])
    return shuffled


def fit_procedures(
    x: np.ndarray, y: np.ndarray, groups: np.ndarray, cfg: InformationConfig, directory: Path
) -> tuple[dict[str, Probe], dict[str, Any]]:
    """Fit exactly two 4×4-CV plus final procedures; log every fit before/after execution."""
    x, y, groups = np.asarray(x, dtype=np.float32), np.asarray(y), np.asarray(groups)
    if x.shape[0] != len(y) or len(groups) != len(y) or len(set(groups)) != cfg.cv_folds:
        raise ValueError("four complete fit parents required")
    probes, details = {}, {}
    fits = 0
    for target, labels in (("true", y), ("permuted", permuted_labels(y, groups, seed=cfg.seed))):
        folds = cv_splits(labels, folds=cfg.cv_folds, seed=cfg.seed, groups=groups)
        logs = []

        def fitted(
            indices: np.ndarray,
            c: float,
            fold: int | None,
            *,
            target: str = target,
            labels: np.ndarray = labels,
            logs: list = logs,
        ) -> Probe:
            nonlocal fits
            budget(cfg)
            if fits >= cfg.max_fits:
                raise InformationResourceError("released fit count exhausted")
            number = fits
            fits += 1
            meta = {
                "fit": number,
                "target": target,
                "C": c,
                "fold": fold,
                "parents": sorted(set(groups[indices])),
                "n_inputs": len(indices),
            }
            write_once(directory / "fits" / f"{number:02d}-intent.json", meta)
            with warnings.catch_warnings():
                warnings.simplefilter("error", ConvergenceWarning)
                probe = train_logreg_probe(
                    x[indices], labels[indices], c=c, standardize=True, max_iter=cfg.max_iter
                )
            if (
                probe.meta["n_iter"] >= cfg.max_iter
                or not np.isfinite(probe.direction).all()
                or not np.isfinite(probe.bias)
                or np.linalg.norm(probe.direction) < 0.99
            ):
                raise ValueError("nonconverged/invalid probe")
            logs.append(dict(meta, n_iter=probe.meta["n_iter"]))
            write_once(directory / "fits" / f"{number:02d}-result.json", logs[-1])
            budget(cfg)
            return probe

        candidates = []
        best_c, best = None, -1.0
        for c in sorted(cfg.c_grid):
            fold_values = []
            for number, (tr, te) in enumerate(folds):
                if set(groups[tr]) & set(groups[te]) or len(set(groups[te])) != 1:
                    raise ValueError("grouped CV leakage")
                probe = fitted(tr, c, number)
                fold_values.append(auroc(labels[te], probe.scores(x[te])))
            mean = float(np.mean(fold_values))
            candidates.append({"C": c, "mean_cv_auroc": mean, "fold_aurocs": fold_values})
            if mean > best + 1e-12:
                best_c, best = c, mean
        assert best_c is not None
        final = fitted(np.arange(len(y)), best_c, None)
        path = directory / f"{target}.npz"
        with path.open("xb") as stream:
            np.savez(stream, direction=final.direction, bias=final.bias)
        probes[target] = final
        details[target] = {
            "selected_C": best_c,
            "candidates": candidates,
            "fits": logs,
            "weights_sha256": digest_file(path),
            "meta": final.meta,
            "fit_label_sha256": digest_bytes(labels.astype(np.int64).tobytes()),
        }
    if fits != cfg.max_fits:
        raise ValueError("incomplete fixed fit family")
    return probes, details


def finish(cfg: BudgetConfig, report: dict[str, Any], *, started: float) -> dict[str, Any]:
    """Write immutable pending report followed by authoritative CPU/byte terminal receipt."""
    result_dir = experiment_dir(cfg.experiment) / "results"
    write_once(result_dir / "profile.json", dict(report, decision="pending-terminal-budget-check"))
    receipt = {
        "decision": report["decision"],
        "proposed_decision": report["decision"],
        "runtime_cpu_seconds": cpu_seconds(),
        "reserved_build_cpu_seconds": cfg.build_cpu_reservation,
        "elapsed_seconds": time.monotonic() - started,
        "new_artifact_bytes": 0,
        "resource_failures": [],
        "neural_forwards": 0,
    }
    before = output_bytes(cfg)
    while True:
        failures = []
        if receipt["runtime_cpu_seconds"] + cfg.build_cpu_reservation >= cfg.max_cpu_seconds:
            failures.append("cumulative CPU ceiling")
        if receipt["new_artifact_bytes"] > cfg.max_artifact_bytes:
            failures.append("new-byte ceiling including receipt")
        receipt["resource_failures"] = failures
        if failures:
            receipt["decision"] = "stop-resource-failure"
        expected = before + len(canonical_json(receipt)) + 1
        if expected == receipt["new_artifact_bytes"]:
            break
        receipt["new_artifact_bytes"] = expected
    write_once(result_dir / "finalization.json", receipt)
    try:
        budget(cfg)
    except InformationResourceError:
        write_once(
            result_dir / "resource-stop.json",
            {
                "decision": "stop-resource-failure",
                "runtime_cpu_seconds": cpu_seconds(),
                "new_artifact_bytes": output_bytes(cfg),
            },
        )
        raise
    return receipt


def run(config_path: Path, *, started: float) -> dict[str, Any]:
    """Execute one reviewed cache-only profile, with immutable attempt/fit/freeze records."""
    cfg = load_information_config(config_path)
    frozen = admit(cfg, config_path)
    directory = REPO_ROOT / cfg.artifact_dir / "attempt"
    directory.mkdir(parents=True, exist_ok=False)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    report = {
        "id": cfg.id,
        "commit": commit,
        "decision": "stop-engineering-failure",
        "adapter_seed": 0,
        "training_seeds": 1,
        "source_version": "nested-elicitation-v1",
    }
    write_once(
        directory / "started.json", {"commit": commit, "config_sha256": digest_file(config_path)}
    )
    try:
        budget(cfg)
        rows, features, reproduced = reproduce_cache(cfg)
        reproduced.update(id=cfg.id, config_sha256=digest_file(config_path))
        if reproduced != frozen:
            raise ValueError("frozen source/split admission no longer reproduces")
        fit, test = split_indices(rows, cfg)
        y = np.array([rows[i].y for i in fit])
        groups = np.array([rows[i].parent for i in fit])
        probes, details = fit_procedures(features[fit], y, groups, cfg, directory)
        write_once(
            directory / "fitted.json",
            {
                "probes": details,
                "source_preparation_sha256": digest_file(
                    experiment_dir(cfg.experiment) / "results/preparation.json"
                ),
                "config_sha256": digest_file(config_path),
            },
        )
        budget(cfg)
        # Both immutable probe weights/config digests now exist; only now touch test scores.
        scores = {target: probe.scores(features[test]) for target, probe in probes.items()}
        for target, vector in scores.items():
            with (directory / f"{target}-scores.npz").open("xb") as stream:
                np.savez(stream, scores=vector)
        profile = information_profile(
            [rows[i] for i in test],
            scores,
            parents=cfg.test_parents,
            seed=cfg.seed,
            draws=cfg.bootstrap_draws,
            alpha=cfg.alpha,
        )
        budget(cfg)
        report.update(
            decision=profile["decision"],
            profile=profile,
            probes=details,
            bootstrap_seed=cfg.seed,
            data_seed=290026,
            score_sha256={k: digest_bytes(v.tobytes()) for k, v in scores.items()},
            source_preparation_sha256=digest_file(
                experiment_dir(cfg.experiment) / "results/preparation.json"
            ),
        )
    except Exception as error:
        report.update(
            decision="stop-resource-failure"
            if isinstance(error, InformationResourceError)
            else "stop-engineering-failure",
            error_type=type(error).__name__,
        )
        finish(cfg, report, started=started)
        raise
    return finish(cfg, report, started=started)
