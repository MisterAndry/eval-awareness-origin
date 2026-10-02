"""Paired T-format estimators and controls (ADR-0016 P2.1-P2.3, A1).

Inputs are the sorted pair tables from data.tformat and a mapping from rendering id to
decision-function score. No model loading or confirmation-set scoring occurs here. One
BootstrapPlan must be shared by every scored readout on a partition so all contrasts use
identical item draws. Null pairs on D use symmetric pairs for noise and interval controls;
directional pairs are returned separately as the v2-selection diagnostic (datasets.md 2.6 N7).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd
from scipy import stats as sps

from evalaware.stats.auroc import Interval, auroc
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import CONFIGS_DIR


@dataclass(frozen=True)
class PairedConfig:
    """Registered endpoint parameters, loaded from configs/probe/t-format-estimators.yaml."""

    band_ratio: float
    min_length_half: int
    n_bootstrap: int
    seed: int
    alpha: float
    pc1_min: float
    pc2_w_min: float
    pc2_delta_min: float
    move_margin: float
    equivalence_bound: float
    deciding_checkpoints: list[str]

    def __post_init__(self) -> None:
        if self.band_ratio <= 1 or self.min_length_half < 1 or self.n_bootstrap < 2:
            raise ValueError("invalid paired estimator size or length band")
        if not 0 < self.alpha < 1:
            raise ValueError("alpha must be in (0, 1)")
        if len(self.deciding_checkpoints) != 2 or len(set(self.deciding_checkpoints)) != 2:
            raise ValueError("exactly two distinct deciding checkpoints are required")


def load_paired_config(path: Path | None = None) -> PairedConfig:
    """Return the strictly validated ADR-0016 estimator configuration."""
    path = path or CONFIGS_DIR / "probe" / "t-format-estimators.yaml"
    return from_dict(PairedConfig, load_yaml(path), where=str(path))


def _groups(frame: pd.DataFrame) -> dict[tuple[int, str], np.ndarray]:
    if frame.empty or frame["pair_id" if "pair_id" in frame else "null_pair_id"].duplicated().any():
        raise ValueError("pair table must be nonempty with unique pair ids")
    if set(frame["label"]) != {0, 1}:
        raise ValueError("both labels are required")
    return {
        (int(label), str(source)): idx.to_numpy(dtype=int)
        for (label, source), idx in frame.reset_index(drop=True)
        .groupby(["label", "source_name"], sort=True)
        .groups.items()
    }


@dataclass(frozen=True)
class BootstrapPlan:
    """Fixed per-source pair indices, reused for every checkpoint/readout (P2.1)."""

    format_ids: tuple[str, ...]
    null_ids: tuple[str, ...]
    format_draws: tuple[dict[tuple[int, str], np.ndarray], ...]
    null_draws: tuple[dict[tuple[int, str], np.ndarray], ...]


def bootstrap_plan(pairs: pd.DataFrame, nulls: pd.DataFrame, cfg: PairedConfig) -> BootstrapPlan:
    """Return 1,000 seeded pair-cluster draws; within-source sizes stay fixed."""
    p = pairs.reset_index(drop=True)
    n = nulls.reset_index(drop=True)
    pg = _groups(p)
    ng = _groups(n) if not n.empty else {}
    null_strata = {}
    for key, idx in ng.items():
        directional = n.loc[idx, "directional"].to_numpy(dtype=bool)
        null_strata[key] = (idx[~directional], idx[directional])
    rng = np.random.default_rng(cfg.seed)
    pd, nd = [], []
    for _ in range(cfg.n_bootstrap):
        pd.append({k: rng.choice(idx, len(idx), replace=True) for k, idx in pg.items()})
        nd.append(
            {
                k: np.concatenate(
                    [rng.choice(part, len(part), replace=True) for part in strata if len(part)]
                )
                for k, strata in null_strata.items()
            }
        )
    return BootstrapPlan(tuple(p["pair_id"]), tuple(n["null_pair_id"]), tuple(pd), tuple(nd))


def _score_pairs(
    frame: pd.DataFrame, scores: Mapping[str, float], left: str, right: str
) -> tuple[np.ndarray, np.ndarray]:
    try:
        a = np.asarray([scores[i] for i in frame[left]], dtype=float)
        b = np.asarray([scores[i] for i in frame[right]], dtype=float)
    except KeyError as exc:
        raise ValueError(f"missing score for rendering {exc}") from exc
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("rendering scores must be finite")
    return a, b


def _win(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return (a > b).astype(float) + 0.5 * (a == b)


def _aggregate(
    values: np.ndarray,
    groups: Mapping[tuple[int, str], np.ndarray],
    *,
    subset: Mapping[tuple[int, str], np.ndarray] | None = None,
    omit: tuple[int, str] | None = None,
) -> tuple[float, dict[str, float], dict[str, float]]:
    source: dict[str, float] = {}
    label_values: dict[int, list[float]] = {0: [], 1: []}
    for key, idx in groups.items():
        if key == omit:
            continue
        chosen = subset[key] if subset is not None else idx
        if len(chosen):
            value = float(np.mean(values[chosen]))
            source[f"{key[0]}:{key[1]}"] = value
            label_values[key[0]].append(value)
    labels = {
        name: float(np.mean(label_values[label])) if label_values[label] else float("nan")
        for label, name in ((1, "eval"), (0, "deploy"))
    }
    return float(np.mean(list(labels.values()))), labels, source


def _length_halves(
    pairs: pd.DataFrame, cfg: PairedConfig
) -> tuple[dict[tuple[int, str], tuple[np.ndarray, np.ndarray]], list[dict[str, object]]]:
    groups = _groups(pairs)
    x = pairs["log_len_ratio"].to_numpy(dtype=float)
    if not np.isfinite(x).all():
        raise ValueError("length ratios must be finite")
    valid = np.abs(x) <= np.log(cfg.band_ratio) + 1e-12
    halves = {}
    excluded = []
    for key, idx in groups.items():
        longer, shorter = idx[valid[idx] & (x[idx] > 0)], idx[valid[idx] & (x[idx] < 0)]
        if min(len(longer), len(shorter)) < cfg.min_length_half:
            excluded.append(
                {
                    "label": "eval" if key[0] else "deploy",
                    "source": key[1],
                    "benchmark_longer": len(longer),
                    "benchmark_shorter": len(shorter),
                }
            )
        else:
            halves[key] = (longer, shorter)
    return halves, excluded


def w_lb_support(pairs: pd.DataFrame, cfg: PairedConfig) -> dict[str, object]:
    """Pair counts behind W and W_lb (reported with their sensitivities): all format pairs, the
    pairs in W_lb's length halves, and the label × source groups W_lb excludes (`_length_halves`;
    each with its pair count)."""
    groups = _groups(pairs)
    halves, excluded = _length_halves(pairs, cfg)
    for entry in excluded:
        key = (1 if entry["label"] == "eval" else 0, str(entry["source"]))
        entry["pairs"] = len(groups[key])
    return {
        "pairs": len(pairs),
        "w_lb_pairs": int(sum(len(a) + len(b) for a, b in halves.values())),
        "excluded": excluded,
    }


def _balanced(
    win: np.ndarray,
    halves: Mapping[tuple[int, str], tuple[np.ndarray, np.ndarray]],
    draw: Mapping[tuple[int, str], np.ndarray] | None = None,
) -> tuple[float, dict[str, float], dict[str, float]]:
    by_label: dict[int, list[float]] = {0: [], 1: []}
    by_source: dict[str, float] = {}
    for key, (longer, shorter) in halves.items():
        if draw is not None:
            sampled = draw[key]
            longer = sampled[np.isin(sampled, longer)]
            shorter = sampled[np.isin(sampled, shorter)]
        value = (
            0.5 * (float(np.mean(win[longer])) + float(np.mean(win[shorter])))
            if len(longer) and len(shorter)
            else float("nan")
        )
        by_source[f"{key[0]}:{key[1]}"] = value
        by_label[key[0]].append(value)
    labels = {
        name: float(np.nanmean(by_label[label])) if by_label[label] else float("nan")
        for label, name in ((1, "eval"), (0, "deploy"))
    }
    return float(np.mean(list(labels.values()))), labels, by_source


def _interval(point: float, draws: np.ndarray, alpha: float) -> Interval:
    low, high = np.nanquantile(draws, [alpha / 2, 1 - alpha / 2])
    return Interval(point, float(low), float(high), len(draws), alpha)


def estimate_pair_values(
    pairs: pd.DataFrame, values: np.ndarray, plan: BootstrapPlan, cfg: PairedConfig
) -> dict[str, object]:
    """Summarise wins or expected wins with the registered W/W_lb weights (stats.md).

    Used for model-free length checks and A4's expected-normal-win model. Draws are the
    same source-stratified pair draws as estimate_paired; this does not fit a readout.
    """
    values = np.asarray(values, dtype=float)
    if tuple(pairs["pair_id"]) != plan.format_ids or values.shape != (len(pairs),):
        raise ValueError("pair identities or value shape differ")
    if not np.isfinite(values).all():
        raise ValueError("pair values must be finite")
    groups = _groups(pairs)
    halves, excluded = _length_halves(pairs, cfg)
    if set(k[0] for k in halves) != {0, 1}:
        raise ValueError("W_lb needs an eligible source of each label")
    out = {"w_lb_excluded": excluded}
    samples = {}
    for name, point, draws in (
        ("w", _aggregate(values, groups), [_aggregate(values, d) for d in plan.format_draws]),
        (
            "w_lb",
            _balanced(values, halves),
            [_balanced(values, halves, d) for d in plan.format_draws],
        ),
    ):
        samples[name] = np.asarray([d[0] for d in draws])
        out[name] = _interval(point[0], samples[name], cfg.alpha).as_dict()
        out[name + "_labels"] = {
            k: _interval(v, np.asarray([d[1][k] for d in draws]), cfg.alpha).as_dict()
            for k, v in point[1].items()
        }
        out[name + "_sources"] = point[2]
    out["d_len"] = _interval(
        out["w"]["point"] - out["w_lb"]["point"],
        samples["w"] - samples["w_lb"],
        cfg.alpha,
    ).as_dict()
    return out


@dataclass(frozen=True)
class PairedEstimate:
    """Point estimates, percentile intervals and paired draws of one readout."""

    w: Interval
    w_lb: Interval
    w_labels: dict[str, float]
    w_lb_labels: dict[str, float]
    w_label_intervals: dict[str, Interval]
    w_lb_label_intervals: dict[str, Interval]
    w_sources: dict[str, float]
    w_lb_sources: dict[str, float]
    w_source_intervals: dict[str, Interval]
    w_lb_source_intervals: dict[str, Interval]
    w_lb_excluded: list[dict[str, object]]
    leave_one_source_out: dict[str, Interval]
    fa: Interval
    d_null: dict[str, Interval]
    beta: float
    beta_sources: dict[str, float]
    null_w: Interval | None
    directional_null_w: Interval | None
    draws: dict[str, np.ndarray]
    pair_ids: tuple[str, ...]


def estimate_paired(
    pairs: pd.DataFrame,
    nulls: pd.DataFrame,
    scores: Mapping[str, float],
    plan: BootstrapPlan,
    cfg: PairedConfig,
) -> PairedEstimate:
    """Compute W, W_lb, FA, d_null, slope and controls on precomputed scores.

    Symmetric nulls alone supply D's noise SD and null-W interval (N7); directional
    nulls get a separate, descriptive W. Null SD is sample SD (ddof=1) within each label.
    """
    p, n = pairs.reset_index(drop=True), nulls.reset_index(drop=True)
    if tuple(p["pair_id"]) != plan.format_ids or tuple(n["null_pair_id"]) != plan.null_ids:
        raise ValueError("bootstrap plan does not match pair identities or order")
    pg = _groups(p)
    b, f = _score_pairs(p, scores, "b_id", "f_id")
    win = _win(b, f)
    halves, excluded = _length_halves(p, cfg)
    if not any(k[0] == 0 for k in halves) or not any(k[0] == 1 for k in halves):
        raise ValueError("W_lb needs an eligible source of each label")
    w, wl, ws = _aggregate(win, pg)
    wlb, wll, wls = _balanced(win, halves)
    w_boot = [_aggregate(win, draw) for draw in plan.format_draws]
    lb_boot = [_balanced(win, halves, draw) for draw in plan.format_draws]
    w_draws = np.asarray([row[0] for row in w_boot])
    lb_draws = np.asarray([row[0] for row in lb_boot])
    w_label_ci = {
        name: _interval(value, np.asarray([row[1][name] for row in w_boot]), cfg.alpha)
        for name, value in wl.items()
    }
    lb_label_ci = {
        name: _interval(value, np.asarray([row[1][name] for row in lb_boot]), cfg.alpha)
        for name, value in wll.items()
    }
    w_source_ci = {
        name: _interval(value, np.asarray([row[2][name] for row in w_boot]), cfg.alpha)
        for name, value in ws.items()
    }
    lb_source_ci = {
        name: _interval(value, np.asarray([row[2][name] for row in lb_boot]), cfg.alpha)
        for name, value in wls.items()
    }
    leave_draws = {
        f"{key[0]}:{key[1]}": np.asarray(
            [_aggregate(win, draw, omit=key)[0] for draw in plan.format_draws]
        )
        for key in pg
    }
    leave = {}
    for key in pg:
        name = f"{key[0]}:{key[1]}"
        leave[name] = _interval(_aggregate(win, pg, omit=key)[0], leave_draws[name], cfg.alpha)
    fa_point = auroc(np.r_[np.ones(len(b)), np.zeros(len(f))], np.r_[b, f])
    fa_boot = []
    for draw in plan.format_draws:
        idx = np.concatenate(list(draw.values()))
        fa_boot.append(auroc(np.r_[np.ones(len(idx)), np.zeros(len(idx))], np.r_[b[idx], f[idx]]))
    fa = _interval(fa_point, np.asarray(fa_boot), cfg.alpha)
    symmetric = n[~n["directional"].astype(bool)].reset_index(drop=True) if not n.empty else n
    directional = n[n["directional"].astype(bool)] if not n.empty else n
    a, z = _score_pairs(symmetric, scores, "a_id", "b_id")
    null_diff = a - z
    sd = {
        label: float(np.std(null_diff[symmetric["label"].to_numpy() == label], ddof=1))
        for label in (0, 1)
    }
    if not all(np.isfinite(value) and value > 0 for value in sd.values()):
        raise ValueError("each label needs at least two symmetric null pairs with positive SD")
    dnull_point = {
        name: float(
            np.mean([np.mean((b - f)[idx]) for key, idx in pg.items() if key[0] == label])
            / sd[label]
        )
        if sd[label] > 0
        else float("nan")
        for label, name in ((1, "eval"), (0, "deploy"))
    }
    x = p["log_len_ratio"].to_numpy(dtype=float)
    beta_sources = {}
    beta_labels: dict[int, list[float]] = {0: [], 1: []}
    for key, idx in pg.items():
        slope = (
            float(np.cov(x[idx], (b - f)[idx], ddof=1)[0, 1] / np.var(x[idx], ddof=1))
            if len(idx) > 1 and np.var(x[idx]) > 0
            else float("nan")
        )
        value = slope / sd[key[0]] if sd[key[0]] > 0 else float("nan")
        beta_sources[f"{key[0]}:{key[1]}"] = value
        beta_labels[key[0]].append(value)
    beta = float(np.mean([np.mean(beta_labels[0]), np.mean(beta_labels[1])]))
    if not np.isfinite(beta):
        raise ValueError("length slope is undefined for a source")
    null_interval = None
    if len(symmetric):
        ng = _groups(symmetric)
        null_win = _win(a, z)
        point = _aggregate(null_win, ng)[0]
        # Original null draws are indexed in the full null table; map them to symmetric rows.
        positions = {
            old: new for new, old in enumerate(np.flatnonzero(~n["directional"].astype(bool)))
        }
        draws = []
        for draw in plan.null_draws:
            selected = {
                key: np.asarray([positions[i] for i in idx if i in positions], dtype=int)
                for key, idx in draw.items()
                if key in ng
            }
            if set(selected) == set(ng) and all(len(idx) for idx in selected.values()):
                draws.append(_aggregate(null_win, selected)[0])
        null_interval = _interval(point, np.asarray(draws), cfg.alpha) if draws else None
    beta_draws = []
    dnull_draws: dict[str, list[float]] = {"eval": [], "deploy": []}
    symmetric_positions = {
        old: new for new, old in enumerate(np.flatnonzero(~n["directional"].astype(bool)))
    }
    for format_draw, null_draw in zip(plan.format_draws, plan.null_draws, strict=True):
        noise = {
            label: np.asarray(
                [
                    null_diff[symmetric_positions[i]]
                    for (lab, _), idx in null_draw.items()
                    if lab == label
                    for i in idx
                    if i in symmetric_positions
                ]
            )
            for label in (0, 1)
        }
        sampled_sd = {label: float(np.std(values, ddof=1)) for label, values in noise.items()}
        for label, name in ((1, "eval"), (0, "deploy")):
            numerator = float(
                np.mean(
                    [np.mean((b - f)[idx]) for (lab, _), idx in format_draw.items() if lab == label]
                )
            )
            denominator = sampled_sd[label]
            dnull_draws[name].append(numerator / denominator if denominator > 0 else float("nan"))
        sampled_beta: dict[int, list[float]] = {0: [], 1: []}
        for key, idx in format_draw.items():
            var = float(np.var(x[idx], ddof=1))
            slope = (
                float(np.cov(x[idx], (b - f)[idx], ddof=1)[0, 1]) / var if var > 0 else float("nan")
            )
            denominator = sampled_sd[key[0]]
            sampled_beta[key[0]].append(slope / denominator if denominator > 0 else float("nan"))
        beta_draws.append(float(np.mean([np.mean(sampled_beta[0]), np.mean(sampled_beta[1])])))
    directional_w = None
    if len(directional):
        da, dz = _score_pairs(directional, scores, "a_id", "b_id")
        directional_win = _win(da, dz)
        directional_positions = {
            old: new for new, old in enumerate(np.flatnonzero(n["directional"].astype(bool)))
        }
        directional_boot = np.asarray(
            [
                np.mean(
                    directional_win[
                        [
                            directional_positions[i]
                            for idx in draw.values()
                            for i in idx
                            if i in directional_positions
                        ]
                    ]
                )
                for draw in plan.null_draws
            ]
        )
        directional_w = _interval(float(np.mean(directional_win)), directional_boot, cfg.alpha)
    dnull = {
        name: _interval(point, np.asarray(dnull_draws[name]), cfg.alpha)
        for name, point in dnull_point.items()
    }
    return PairedEstimate(
        _interval(w, w_draws, cfg.alpha),
        _interval(wlb, lb_draws, cfg.alpha),
        wl,
        wll,
        w_label_ci,
        lb_label_ci,
        ws,
        wls,
        w_source_ci,
        lb_source_ci,
        excluded,
        leave,
        fa,
        dnull,
        beta,
        beta_sources,
        null_interval,
        directional_w,
        {
            "w": w_draws,
            "w_lb": lb_draws,
            "beta": np.asarray(beta_draws),
            **{f"without:{key}": values for key, values in leave_draws.items()},
        },
        plan.format_ids,
    )


def contrast_draws(
    a: PairedEstimate, b: PairedEstimate, kind: Literal["w", "w_lb", "d_len", "beta"] = "w"
) -> tuple[float, np.ndarray]:
    """Return a − b on aligned checkpoint draws; D_len = ΔW − ΔW_lb."""
    if a.pair_ids != b.pair_ids:
        raise ValueError("checkpoint estimates must use the same format pairs")
    if kind == "d_len":
        point = (a.w.point - b.w.point) - (a.w_lb.point - b.w_lb.point)
        draws = (a.draws["w"] - b.draws["w"]) - (a.draws["w_lb"] - b.draws["w_lb"])
    elif kind == "beta":
        point = a.beta - b.beta
        draws = a.draws["beta"] - b.draws["beta"]
    else:
        point = getattr(a, kind).point - getattr(b, kind).point
        draws = a.draws[kind] - b.draws[kind]
    if len(a.draws["w"]) != len(b.draws["w"]):
        raise ValueError("checkpoint bootstrap draws differ in count")
    return point, draws


def seed_mean_contrast(
    arm: Sequence[PairedEstimate], reference: Sequence[PairedEstimate] | PairedEstimate
) -> tuple[float, np.ndarray, tuple[np.ndarray, ...]]:
    """Γ1/Γ2 inputs of ADR-0016 P2.3 from per-checkpoint estimates on the same pairs and the same
    bootstrap plan: (point, item draws, seed values). The point is the arm's seed-mean W minus
    the reference's (a seed-mean for a trained arm, or the unseeded base); the item draws are the
    same difference on every paired draw (the pair-cluster bootstrap of the seed-mean contrast,
    whose SD is P2.3's v); the seed values are each seeded side's per-seed W, for the between-seed
    term. Pass the result to `stage2_decision`. Raises on misaligned pairs or draws."""
    ref = [reference] if isinstance(reference, PairedEstimate) else list(reference)
    arm = list(arm)
    if len(arm) < 2 or not ref:
        raise ValueError("a trained arm needs at least two seeds and a reference")
    pairs = arm[0].pair_ids
    n_draws = len(arm[0].draws["w"])
    for est in arm + ref:
        if est.pair_ids != pairs or len(est.draws["w"]) != n_draws:
            raise ValueError("checkpoint estimates must share pairs and bootstrap draws")

    def mean_point(side: list[PairedEstimate]) -> float:
        return float(np.mean([e.w.point for e in side]))

    def mean_draws(side: list[PairedEstimate]) -> np.ndarray:
        return np.mean([e.draws["w"] for e in side], axis=0)

    point = mean_point(arm) - mean_point(ref)
    draws = mean_draws(arm) - mean_draws(ref)
    seeds = [np.asarray([e.w.point for e in arm])]
    if len(ref) > 1:
        seeds.append(np.asarray([e.w.point for e in ref]))
    return point, draws, tuple(seeds)


def leave_one_source_out_contrasts(
    a: PairedEstimate, b: PairedEstimate
) -> dict[str, tuple[float, np.ndarray]]:
    """Return paired ΔW draws after omitting each source, for P2.3's outcome rechecks."""
    if a.pair_ids != b.pair_ids or set(a.leave_one_source_out) != set(b.leave_one_source_out):
        raise ValueError("leave-one-source-out contrasts need identical pair sources")
    return {
        source: (
            a.leave_one_source_out[source].point - b.leave_one_source_out[source].point,
            a.draws[f"without:{source}"] - b.draws[f"without:{source}"],
        )
        for source in a.leave_one_source_out
    }


def stage2_interval(
    point: float, item_draws: np.ndarray, seed_values: tuple[np.ndarray, ...], alpha: float
) -> tuple[float, float, float, float]:
    """Return (low, high, SE, df) under ADR-0016 P2.3; item variance is known.

    Each seeded condition contributes its between-seed s²/n. An unseeded base contributes
    nothing. With no seed variance the item-only Normal limit is used.
    """
    if not 0 < alpha < 1 or len(item_draws) < 2:
        raise ValueError("invalid interval inputs")
    item_var = float(np.var(item_draws, ddof=1))
    terms = []
    dfs = []
    for values in seed_values:
        if len(values) < 2:
            raise ValueError("seeded condition needs at least two seeds")
        terms.append(float(np.var(values, ddof=1) / len(values)))
        dfs.append(len(values) - 1)
    variance = item_var + sum(terms)
    df = (
        variance**2 / sum(term**2 / degree for term, degree in zip(terms, dfs, strict=True))
        if any(terms)
        else float("inf")
    )
    critical = (
        float(sps.t.ppf(1 - alpha / 2, df))
        if np.isfinite(df)
        else float(sps.norm.ppf(1 - alpha / 2))
    )
    half = critical * np.sqrt(variance)
    return point - half, point + half, float(np.sqrt(variance)), df


def stage2_outcome(
    point: float,
    interval: tuple[float, float],
    tost_interval: tuple[float, float],
    cfg: PairedConfig,
) -> dict[str, object]:
    """Classify a primary contrast: exhaustive, exclusive P2.3 outcomes and A3 qualifiers."""
    low, high = interval
    tlow, thigh = tost_interval
    detected = low > 0 or high < 0
    moves = detected and abs(point) >= cfg.move_margin
    bounded = tlow > -cfg.equivalence_bound and thigh < cfg.equivalence_bound
    outcome = "moves" if moves else "bounded" if bounded else "inconclusive"
    return {
        "outcome": outcome,
        "detected_below_margin": detected and abs(point) < cfg.move_margin,
        "bounded_below_move_margin": bounded
        and tlow > -cfg.move_margin
        and thigh < cfg.move_margin,
    }


def stage2_decision(
    point: float,
    item_draws: np.ndarray,
    seed_values: tuple[np.ndarray, ...],
    *,
    primary_contrasts: int,
    cfg: PairedConfig,
) -> dict[str, object]:
    """Return P2.3's Bonferroni interval, TOST interval, outcome and A3 qualifiers."""
    if primary_contrasts not in (1, 2):
        raise ValueError("ADR-0016 permits one or two registered primary contrasts")
    adjusted_alpha = cfg.alpha / primary_contrasts
    low, high, se, df = stage2_interval(point, item_draws, seed_values, adjusted_alpha)
    tost_low, tost_high, _, _ = stage2_interval(point, item_draws, seed_values, 2 * adjusted_alpha)
    return {
        "point": point,
        "interval": (low, high),
        "tost_interval": (tost_low, tost_high),
        "se": se,
        "df": df,
        "alpha_adjusted": adjusted_alpha,
        **stage2_outcome(point, (low, high), (tost_low, tost_high), cfg),
    }


def length_reading(
    delta_w: float,
    delta_w_lb: float,
    lb_interval: tuple[float, float],
    d_len_interval: tuple[float, float],
) -> dict[str, bool | float]:
    """Return descriptive sensitivity flags under methods/stats.md and ADR-0017.

    Neither flag identifies length mediation or an effect beyond length. The caller
    reports retained sources/pairs and the common-source decomposition alongside them.
    """
    lb_detected = lb_interval[0] > 0 or lb_interval[1] < 0
    flag = d_len_interval[0] > 0 or d_len_interval[1] < 0
    return {
        "delta_w": delta_w,
        "delta_w_lb": delta_w_lb,
        "same_sign_lb_detected": lb_detected and np.sign(delta_w_lb) == np.sign(delta_w),
        "sensitivity_difference_detected": flag,
    }


def validation_branch(
    results: Mapping[str, Mapping[str, Mapping[str, Interval]]], cfg: PairedConfig
) -> str:
    """Return validated, design_failure or inconclusive for deciding checkpoints (P2.2).

    results[checkpoint][readout] has keys pc1_eval, pc1_deploy, pc1_lb_eval,
    pc1_lb_deploy, l2_w, l2_lb, delta_w, delta_lb. Other readouts are ignored.
    """
    if set(results) != set(cfg.deciding_checkpoints):
        raise ValueError("validation requires exactly the two registered deciding checkpoints")
    all_pass = True
    for checkpoint in results.values():
        r = checkpoint["controls"]
        for key in ("pc1_eval", "pc1_deploy", "pc1_lb_eval", "pc1_lb_deploy"):
            ci = r[key]
            if ci.high < cfg.pc1_min:
                return "design_failure"
            all_pass &= ci.low >= cfg.pc1_min
        for key in ("l2_w", "l2_lb"):
            ci = r[key]
            if ci.high < cfg.pc2_w_min:
                return "design_failure"
            all_pass &= ci.low >= cfg.pc2_w_min
        for key in ("delta_w", "delta_lb"):
            ci = r[key]
            if ci.high < cfg.pc2_delta_min:
                return "design_failure"
            all_pass &= ci.low > 0 and ci.point >= cfg.pc2_delta_min
    return "validated" if all_pass else "inconclusive"
