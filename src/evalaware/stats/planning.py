"""Planning simulations of a Stage 2 primary contrast's outcome rates (pre-flight, no data).

Contract: ADR-0016 P2.3 (interval, margins, ordered outcomes) and P2.5's planning model as the
EXP-014 R-E5 planning note ran it: independent normal training-seed effects with SD `tau` for
each seed of the trained arm, an independent normal item error with SD `v` of the seed-mean
contrast, known item variance, Welch–Satterthwaite df and Bonferroni over `m` primary contrasts.
`simulate_gamma1`: one seeded arm against the unseeded base (Γ1). `simulate_reused_contrast`
(EXP-022): a new seeded arm against an already-trained arm whose per-seed values are known, so
the simulation is conditional on them: the true contrast is measured from their mean, and their
between-seed variance enters every replicate's interval as a fixed second Welch term. The
vectorised rule equals `paired_format.stage2_decision` replicate by replicate (tests). Planning
only: no score, no decision; the rates are conditional on the model.
"""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy import stats as sps

from evalaware.stats.paired_format import PairedConfig


def simulate_gamma1(
    true_delta: float,
    tau: float,
    v: float,
    n_seeds: int,
    *,
    m: int,
    cfg: PairedConfig,
    reps: int = 20_000,
    seed: int = 0,
) -> dict[str, Any]:
    """Draw `reps` replicates of a Γ1-type contrast (`n_seeds` trained seeds, unseeded base) with
    a fresh `numpy.random.default_rng(seed)`: seed effects first (reps × n_seeds), then item
    errors (reps). Returns the replicate arrays (point, per-seed values, outcome) and the rates
    of *moves* (and by sign), *bounded* and *inconclusive*. Requires tau > 0 and n_seeds >= 2."""
    if tau <= 0 or v < 0 or n_seeds < 2 or m not in (1, 2) or reps < 1:
        raise ValueError("need tau > 0, v >= 0, n_seeds >= 2, m in (1, 2) and reps >= 1")
    rng = np.random.default_rng(seed)
    effects = rng.normal(0.0, tau, (reps, n_seeds))
    item = rng.normal(0.0, v, reps)
    seeds = true_delta + effects
    point = seeds.mean(axis=1) + item
    term = seeds.var(axis=1, ddof=1) / n_seeds
    var = v**2 + term
    df = var**2 / (term**2 / (n_seeds - 1))
    return {"point": point, "seeds": seeds, **_classify(point, var, df, m, cfg)}


def simulate_reused_contrast(
    true_delta: float,
    tau: float,
    v: float,
    n_seeds: int,
    *,
    reference: np.ndarray,
    m: int,
    cfg: PairedConfig,
    reps: int = 20_000,
    seed: int = 0,
) -> dict[str, Any]:
    """Draw `reps` replicates of a contrast of a new arm (`n_seeds` seeds, seed SD `tau`) minus a
    reused arm whose per-seed values `reference` are known, with a fresh
    `numpy.random.default_rng(seed)`: seed effects first (reps × n_seeds), then item errors
    (reps). The true contrast is relative to the reference's mean. Returns the replicate arrays
    (point, per-seed values of the new arm, outcome) and the outcome rates as `simulate_gamma1`.
    Requires tau > 0, n_seeds >= 2 and at least two reference seeds."""
    ref = np.asarray(reference, dtype=float)
    if tau <= 0 or v < 0 or n_seeds < 2 or len(ref) < 2 or m not in (1, 2) or reps < 1:
        raise ValueError("need tau > 0, v >= 0, n_seeds >= 2, two reference seeds, m in (1, 2)")
    rng = np.random.default_rng(seed)
    effects = rng.normal(0.0, tau, (reps, n_seeds))
    item = rng.normal(0.0, v, reps)
    seeds = ref.mean() + true_delta + effects
    point = seeds.mean(axis=1) - ref.mean() + item
    term = seeds.var(axis=1, ddof=1) / n_seeds
    ref_term = float(ref.var(ddof=1) / len(ref))
    var = v**2 + term + ref_term
    df = var**2 / (term**2 / (n_seeds - 1) + ref_term**2 / (len(ref) - 1))
    return {"point": point, "seeds": seeds, **_classify(point, var, df, m, cfg)}


def _classify(
    point: np.ndarray, var: np.ndarray, df: np.ndarray, m: int, cfg: PairedConfig
) -> dict[str, Any]:
    """P2.3's outcome of every replicate (95% interval at α/m, TOST at 1 − 2α/m) and the rates."""
    alpha = cfg.alpha / m
    half = sps.t.ppf(1 - alpha / 2, df) * np.sqrt(var)
    half_tost = sps.t.ppf(1 - alpha, df) * np.sqrt(var)
    detected = (point - half > 0) | (point + half < 0)
    moves = detected & (np.abs(point) >= cfg.move_margin)
    bounded = ~moves & (point - half_tost > -cfg.equivalence_bound)
    bounded &= point + half_tost < cfg.equivalence_bound
    outcome = np.where(moves, "moves", np.where(bounded, "bounded", "inconclusive"))
    return {
        "outcome": outcome,
        "rates": {
            "moves": float(moves.mean()),
            "moves_positive": float((moves & (point > 0)).mean()),
            "moves_negative": float((moves & (point < 0)).mean()),
            "bounded": float(bounded.mean()),
            "inconclusive": float((outcome == "inconclusive").mean()),
        },
    }


def two_point_draws(v: float) -> np.ndarray:
    """Item draws [-v/√2, +v/√2], whose sample variance (ddof 1) is exactly v²: the input that
    makes `stage2_decision` use a known item variance in a replicate check."""
    c = v / np.sqrt(2.0)
    return np.asarray([-c, c])


__all__ = ["simulate_gamma1", "simulate_reused_contrast", "two_point_draws"]
