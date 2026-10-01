"""Frozen R-E4 orchestration and safe R-E3 configuration (probes.md section 10).

Preflight is a separate entry point: it never fits a checkpoint readout or opens archived
scores. Validation alone reproduces the archive, spot-checks legacy inputs, then scores C.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
from threadpoolctl import threadpool_limits

from evalaware.activations.cache import activation_path, load_validated
from evalaware.data.loaders import load, load_devbunova_local
from evalaware.data.schema import Item
from evalaware.data.tformat import format_pairs, null_pairs
from evalaware.probes.format_readouts import (
    fit_format_readouts,
    fixed_readout_scores,
    null_interval_count,
    oriented_random_readouts,
    random_direction_comparison,
)
from evalaware.probes.linear import train_probe
from evalaware.stats.auroc import Interval, auroc
from evalaware.stats.paired_format import (
    PairedEstimate,
    bootstrap_plan,
    contrast_draws,
    estimate_paired,
    load_paired_config,
    validation_branch,
)
from evalaware.utils.config import (
    from_dict,
    load_dataset_config,
    load_model_config,
    load_probe_config,
    load_yaml,
)
from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT, experiment_dir


@dataclass(frozen=True)
class ValidationConfig:
    """Strict config for the ADR-0016 validation; numerical settings live in YAML."""

    fit_dataset: str
    development_dataset: str
    confirmation_dataset: str
    archive_dataset: str
    probe_config: str
    paired_config: str
    models: list[str]
    chat_models: list[str]
    reference_model: str
    between_data: list[str]
    new_sources: list[str]
    archive_scores: str
    archive_summary: str
    archive_c: float
    archive_score_atol: float
    archive_auroc_atol: float
    spot_batches: int
    spot_device: str
    spot_rel_l2_max: float
    spot_cosine_min: float
    length_model: list[dict[str, Any]]

    def __post_init__(self) -> None:
        if len(set(self.models)) != len(self.models) or self.reference_model != self.models[0]:
            raise ValueError("unique models with the reference first are required")
        if not set(self.chat_models + self.between_data) <= set(self.models):
            raise ValueError("reported models must be in models")
        if len(self.between_data) != 2 or self.spot_batches < 1:
            raise ValueError("invalid contrast or spot count")
        if min(self.archive_score_atol, self.archive_auroc_atol, self.archive_c) <= 0:
            raise ValueError("archive settings must be positive")
        if load_dataset_config(self.development_dataset).params["partition"] != "development":
            raise ValueError("surface proxies require the development partition")
        if load_dataset_config(self.confirmation_dataset).params["partition"] != "confirmation":
            raise ValueError("validation requires the confirmation partition")


def load_validation_config(experiment: str) -> ValidationConfig:
    """Read the experiment pointer and strictly validate its configs/ settings."""
    spec = load_yaml(experiment_dir(experiment) / "config.yaml")
    if set(spec) != {"experiment", "stage", "kind", "validation_config"}:
        raise ValueError("unknown or missing experiment config key")
    if spec["experiment"] != experiment or spec["stage"] != 2 or spec["kind"] != "measured":
        raise ValueError("wrong validation experiment identity")
    return from_dict(ValidationConfig, load_yaml(REPO_ROOT / spec["validation_config"]))


def file_sha256(path: Path) -> str:
    """Return a streaming byte digest, without decoding score or activation arrays."""
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def write_json(path: Path, data: Any) -> None:
    """Write a finite JSON report once; existing results are immutable."""
    encoded = json.dumps(data, indent=2, allow_nan=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as handle:
        handle.write(encoded)


def primary_matrix(
    model: str, dataset: str, template: str, items: list[Item], probe: Any
) -> tuple[np.ndarray, str]:
    """Load only the registered primary cell, checking exact cache identity (probes.md 1)."""
    return primary_matrix_cfg(load_model_config(model), dataset, template, items, probe)


def primary_matrix_cfg(
    mc: Any, dataset: str, template: str, items: list[Item], probe: Any
) -> tuple[np.ndarray, str]:
    """`primary_matrix` for a ModelConfig, such as an adapter's (`adapter_model_config`), whose
    cache identity also pins the adapter weights."""
    model = mc.id
    layer = round(mc.n_layers * probe.primary["relative_depth"])
    key = f"L{layer}/{probe.primary['position']}"
    store = load_validated(
        activation_path(model, dataset, template),
        items=items,
        model_cfg=mc,
        template=template,
        max_length=probe.max_length,
        positions=[probe.primary["position"]],
        keys=[key],
    )
    x = store.arrays[key]
    if x.ndim != 2 or not np.isfinite(x).all():
        raise ValueError(f"non-finite or invalid primary matrix: {model}/{dataset}/{template}")
    return x, key


def interval(point: float, draws: np.ndarray, alpha: float) -> Interval:
    """Return a finite percentile interval for a paired diagnostic or contrast."""
    if not np.isfinite(point) or not np.isfinite(draws).all():
        raise ValueError("non-finite result: stop without a branch")
    lo, hi = np.quantile(draws, [alpha / 2, 1 - alpha / 2])
    return Interval(float(point), float(lo), float(hi), len(draws), alpha)


def control_intervals(estimates: dict[str, PairedEstimate], alpha: float) -> dict[str, Interval]:
    """Assemble exactly the eight P2.2 conditions, retaining paired ladder draws."""
    pc, l0, l2 = (estimates[k] for k in ("PC1", "L0", "L2"))
    result = {
        "pc1_eval": pc.w_label_intervals["eval"],
        "pc1_deploy": pc.w_label_intervals["deploy"],
        "pc1_lb_eval": pc.w_lb_label_intervals["eval"],
        "pc1_lb_deploy": pc.w_lb_label_intervals["deploy"],
        "l2_w": l2.w,
        "l2_lb": l2.w_lb,
        "delta_w": interval(*contrast_draws(l2, l0, "w"), alpha),
        "delta_lb": interval(*contrast_draws(l2, l0, "w_lb"), alpha),
    }
    for ci in result.values():
        if not np.isfinite([ci.point, ci.low, ci.high]).all():
            raise ValueError("non-finite deciding interval: stop without a branch")
    return result


def archive_agreement(
    saved: np.ndarray, fresh: np.ndarray, y: np.ndarray, cfg: ValidationConfig
) -> dict[str, Any]:
    """Return the archive admission comparison; fail closed outside the frozen tolerance."""
    if saved.shape != fresh.shape or saved.shape != y.shape:
        raise ValueError("archive array shape mismatch")
    if not np.isfinite(saved).all() or not np.isfinite(fresh).all():
        raise ValueError("non-finite archive scores")
    diff = np.abs(saved - fresh)
    a, b = auroc(y, saved), auroc(y, fresh)
    report = {
        "max_abs": float(diff.max()),
        "median_abs": float(np.median(diff)),
        "saved_auroc": a,
        "refit_auroc": b,
        "passes": bool(
            diff.max() <= cfg.archive_score_atol and abs(a - b) <= cfg.archive_auroc_atol
        ),
    }
    if not report["passes"]:
        raise ValueError(f"archive agreement failed: {report}")
    return report


def archive_checks(cfg: ValidationConfig, fit: list[Item], probe: Any) -> dict[str, Any]:
    """R-E4 only: reproduce saved primary scores and summary, then spot-reextract fit caches."""
    from evalaware.activations.spot_check import spot_check_cache

    old = load(cfg.archive_dataset)
    summary = json.loads((REPO_ROOT / cfg.archive_summary).read_text())
    y = np.asarray([it.label for it in old])
    result = {}
    with np.load(REPO_ROOT / cfg.archive_scores, allow_pickle=False) as saved:
        if saved["ids"].tolist() != [it.id for it in old] or not np.array_equal(saved["y"], y):
            raise ValueError("archive score identities differ")
        for model in cfg.models:
            x, key = primary_matrix(model, cfg.fit_dataset, "raw", fit, probe)
            xt, _ = primary_matrix(model, cfg.archive_dataset, "raw", old, probe)
            refit = train_probe(
                x,
                np.asarray([it.label for it in fit]),
                kind="logreg",
                c=cfg.archive_c,
                standardize=probe.standardize,
            )
            report = archive_agreement(
                saved[f"model/{model}/{key}/logreg"], refit.scores(xt), y, cfg
            )
            # Same five-decimal primary-cell summary used by the original cross-set runner.
            archived_model = summary["models"][model]
            row = archived_model["cells"][key]["logreg"]
            if archived_model["primary_cell"] != key or row["c"] != cfg.archive_c:
                raise ValueError("archive primary cell or selected C differs")
            recorded = row["test"]
            if abs(report["saved_auroc"] - recorded["point"]) > cfg.archive_auroc_atol:
                raise ValueError("archive score array differs from original summary")
            spot = spot_check_cache(
                activation_path(model, cfg.fit_dataset, "raw"),
                items=fit,
                model_cfg=load_model_config(model),
                template="raw",
                max_length=probe.max_length,
                positions=probe.positions,
                n_batches=cfg.spot_batches,
                seed=probe.seed,
                rel_l2_max=cfg.spot_rel_l2_max,
                cosine_min=cfg.spot_cosine_min,
                device=cfg.spot_device,
            )
            if not spot["verdict"]["passes"]:
                raise ValueError(f"legacy spot check failed: {model}")
            result[model] = {"refit": report, "spot": spot, "selected_c": cfg.archive_c}
    return result


def estimate_report(est: PairedEstimate, alpha: float) -> dict[str, Any]:
    """Serialise a paired estimate without item ids or bootstrap arrays; retain slope CI."""
    out = asdict(est)
    out.pop("draws")
    out.pop("pair_ids")
    out["beta_interval"] = interval(est.beta, est.draws["beta"], alpha).as_dict()
    return out


def label_diagnostics(
    pairs: Any, scores: dict[str, float], plan: Any, alpha: float
) -> dict[str, Any]:
    """Pooled label AUROCs on each paired rendering, with the common pair bootstrap."""
    y = pairs["label"].to_numpy()
    out = {}
    for rendering in ("b", "f"):
        s = np.asarray([scores[i] for i in pairs[rendering + "_id"]])
        draws = []
        for draw in plan.format_draws:
            idx = np.concatenate(list(draw.values()))
            draws.append(auroc(y[idx], s[idx]))
        out[rendering] = interval(auroc(y, s), np.asarray(draws), alpha).as_dict()
    return out


def run_validation(experiment: str) -> None:
    """Run the frozen R-E4 protocol once; no code changes or D checkpoint scoring (probes.md 10)."""
    from evalaware.probes.format_preflight import check_inventory, partition_report

    cfg = load_validation_config(experiment)
    pcfg = load_paired_config(REPO_ROOT / cfg.paired_config)
    probe = load_probe_config(cfg.probe_config)
    out = experiment_dir(experiment) / "results" / "validation"
    art = ARTIFACTS_DIR / experiment / "validation"
    if out.exists() or art.exists():
        raise FileExistsError("validation outputs exist; stop, never overwrite or silently retry")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT, text=True).strip():
        raise ValueError("commit the pre-registration before running")
    preflight = json.loads((experiment_dir(experiment) / "results/preflight.json").read_text())
    check_inventory(preflight["inventory"])
    fit = load_devbunova_local(load_dataset_config(cfg.fit_dataset))
    items = load(cfg.confirmation_dataset)
    census = partition_report(cfg.confirmation_dataset, items, pcfg)
    if not all(census["sizes"]["targets"].values()):
        raise ValueError("confirmation precision/size gate failed: no branch")
    out.mkdir(parents=True)
    art.mkdir(parents=True)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    write_json(out / "started.json", {"commit": commit, "experiment": experiment})
    with threadpool_limits(limits=probe.blas_threads):
        admission = archive_checks(cfg, fit, probe)
        write_json(out / "admission.json", admission)
        pairs, nulls = format_pairs(items), null_pairs(items)
        plan = bootstrap_plan(pairs, nulls, pcfg)
        all_est, controls, saved_scores, saved_probes, diagnostics = {}, {}, {}, {}, {}
        reference = None
        for model in cfg.models:
            print(f"validation {model}", flush=True)
            x, _ = primary_matrix(model, cfg.fit_dataset, "raw", fit, probe)
            xc, _ = primary_matrix(model, cfg.confirmation_dataset, "raw", items, probe)
            readouts = fit_format_readouts(x, fit, probe, seed=probe.seed)
            randoms = oriented_random_readouts(x, fit, n=probe.n_random_directions, seed=probe.seed)
            readouts.update({f"random_{i:02d}": p for i, p in enumerate(randoms)})
            if model == cfg.reference_model:
                reference = readouts["L0"]
            estimates = {}
            for name, readout in readouts.items():
                score = readout.scores(xc)
                saved_scores[f"{model}/raw/{name}"] = score
                saved_probes[f"{model}/raw/{name}/direction"] = readout.direction
                saved_probes[f"{model}/raw/{name}/bias"] = np.asarray(readout.bias)
                mapped = dict(zip([it.id for it in items], score, strict=True))
                estimates[name] = estimate_paired(pairs, nulls, mapped, plan, pcfg)
            all_est[model] = estimates
            controls[model] = {"controls": control_intervals(estimates, pcfg.alpha)}
            l0map = dict(zip([it.id for it in items], saved_scores[f"{model}/raw/L0"], strict=True))
            diagnostics[model] = {
                "readout_meta": {k: v.meta for k, v in readouts.items()},
                "label_aurocs": label_diagnostics(pairs, l0map, plan, pcfg.alpha),
                "nc2": random_direction_comparison(
                    estimates["L0"].w.point,
                    [estimates[f"random_{i:02d}"].w.point for i in range(len(randoms))],
                ),
                "null_interval_count": null_interval_count(
                    {
                        k: (e.null_w.low, e.null_w.high)
                        for k, e in estimates.items()
                        if e.null_w is not None
                    }
                ),
                "middle_rung_monotone": {
                    metric: getattr(estimates["L0"], metric).point
                    <= getattr(estimates["L1"], metric).point
                    <= getattr(estimates["L2"], metric).point
                    for metric in ("w", "w_lb")
                },
            }
            # New-source sensitivity uses the same draw indices restricted to its sources.
            new_keys = [
                f"{lab}:{src}" for lab, src in plan.format_draws[0] if src in cfg.new_sources
            ]

            def new_mean(values: dict[str, float], keys: list[str] = new_keys) -> float:
                return float(
                    np.mean(
                        [
                            np.mean([values[k] for k in keys if k.startswith(f"{label}:")])
                            for label in (0, 1)
                        ]
                    )
                )

            win = np.asarray(
                [
                    float(l0map[r.b_id] > l0map[r.f_id])
                    + 0.5 * float(l0map[r.b_id] == l0map[r.f_id])
                    for r in pairs.itertuples()
                ]
            )
            new_draws = np.asarray(
                [
                    new_mean(
                        {f"{lab}:{src}": float(win[idx].mean()) for (lab, src), idx in d.items()}
                    )
                    for d in plan.format_draws
                ]
            )
            diagnostics[model]["new_sources_w"] = interval(
                new_mean(estimates["L0"].w_sources), new_draws, pcfg.alpha
            ).as_dict()
            if model != cfg.reference_model:
                score = fixed_readout_scores(
                    reference,
                    xc,
                    reference_base=load_model_config(cfg.reference_model).base,
                    other_base=load_model_config(model).base,
                )
                saved_scores[f"{model}/fixed/L0"] = score
                diagnostics[model]["fixed"] = estimate_report(
                    estimate_paired(
                        pairs,
                        nulls,
                        dict(zip([it.id for it in items], score, strict=True)),
                        plan,
                        pcfg,
                    ),
                    pcfg.alpha,
                )
            if model in cfg.chat_models:
                xchat, _ = primary_matrix(model, cfg.fit_dataset, "chat", fit, probe)
                cchat, _ = primary_matrix(model, cfg.confirmation_dataset, "chat", items, probe)
                # The chat diagnostic is L0 only; the raw controls alone decide validation.
                from evalaware.probes.linear import select_c

                yfit = np.asarray([it.label for it in fit])
                c = select_c(
                    xchat,
                    yfit,
                    probe.logreg_c_grid,
                    folds=probe.cv_folds,
                    seed=probe.seed,
                    groups=np.asarray([it.meta["group"] for it in fit]),
                )
                chat = train_probe(xchat, yfit, c=c, standardize=probe.standardize)
                score = chat.scores(cchat)
                saved_scores[f"{model}/chat/L0"] = score
                saved_probes[f"{model}/chat/L0/direction"] = chat.direction
                saved_probes[f"{model}/chat/L0/bias"] = np.asarray(chat.bias)
                diagnostics[model]["chat"] = estimate_report(
                    estimate_paired(
                        pairs,
                        nulls,
                        dict(zip([it.id for it in items], score, strict=True)),
                        plan,
                        pcfg,
                    ),
                    pcfg.alpha,
                )
                diagnostics[model]["chat_meta"] = chat.meta
        branch = validation_branch({m: controls[m] for m in pcfg.deciding_checkpoints}, pcfg)
        contrasts = {}
        for name, a, b in (
            ("instruct_minus_think", *cfg.between_data),
            ("official_minus_base", cfg.between_data[0], cfg.reference_model),
        ):
            contrasts[name] = {
                k: interval(
                    *contrast_draws(all_est[a]["L0"], all_est[b]["L0"], k), pcfg.alpha
                ).as_dict()
                for k in ("w", "w_lb", "d_len", "beta")
            }
        report = {
            "experiment": experiment,
            "commit": commit,
            "branch": branch,
            "census": census,
            "seed": pcfg.seed,
            "n_bootstrap": pcfg.n_bootstrap,
            "training_seeds": "one released checkpoint each; not replicated training",
            "decision_table": {
                m: {k: asdict(v) for k, v in row["controls"].items()}
                for m, row in controls.items()
                if m in pcfg.deciding_checkpoints
            },
            "reported_not_decision_bearing": {"diagnostics": diagnostics, "contrasts": contrasts},
        }
        for model, estimates in all_est.items():
            write_json(
                out / f"{model}.json",
                {k: estimate_report(e, pcfg.alpha) for k, e in estimates.items()},
            )
        np.savez_compressed(
            art / "scores.npz", ids=np.asarray([it.id for it in items]), **saved_scores
        )
        np.savez_compressed(art / "readouts.npz", **saved_probes)
        np.savez_compressed(
            art / "draws.npz",
            **{
                f"{m}/{r}/{k}": v
                for m, es in all_est.items()
                for r, e in es.items()
                for k, v in e.draws.items()
            },
        )
        report["artifacts"] = {p.name: file_sha256(p) for p in sorted(art.glob("*.npz"))}
        write_json(out / "summary.json", report)
    print(f"branch: {branch}", flush=True)
