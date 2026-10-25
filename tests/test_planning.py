"""Planning simulations of a Γ1-type contrast (evalaware.stats.planning; ADR-0016 P2.5)."""

from __future__ import annotations

import numpy as np
import pytest

from evalaware.stats.paired_format import load_paired_config, stage2_decision
from evalaware.stats.planning import simulate_gamma1, simulate_reused_contrast, two_point_draws

V_REF = 0.010206614893846045  # EXP-014's measured official-contrast item SE (R-E5 planning note)


@pytest.mark.parametrize(
    ("tau", "moves", "bounded"),
    [(0.005, 0.971, 0.995), (0.02, 0.862, 0.865), (0.03, 0.632, 0.542)],
)
def test_reproduces_the_exp014_planning_note_at_m2(tau, moves, bounded):
    """EXP-014 R-E5 planning note, row "Γ1, 5", m = 2: P(moves | .05) / P(bounded | 0)."""
    cfg = load_paired_config()
    a = simulate_gamma1(0.05, tau, V_REF, 5, m=2, cfg=cfg)
    b = simulate_gamma1(0.0, tau, V_REF, 5, m=2, cfg=cfg)
    assert round(a["rates"]["moves"], 3) == moves
    assert round(b["rates"]["bounded"], 3) == bounded


@pytest.mark.parametrize("m", [1, 2])
@pytest.mark.parametrize("true", [0.0, 0.03, -0.05])
def test_vectorised_outcomes_equal_stage2_decision(m, true):
    cfg = load_paired_config()
    sim = simulate_gamma1(true, 0.02, V_REF, 5, m=m, cfg=cfg, reps=2000)
    for k in (0, 1, 100, 1000, 1999):
        want = stage2_decision(
            float(sim["point"][k]),
            two_point_draws(V_REF),
            (sim["seeds"][k],),
            primary_contrasts=m,
            cfg=cfg,
        )
        assert want["outcome"] == sim["outcome"][k]
    rates = sim["rates"]
    assert rates["moves"] + rates["bounded"] + rates["inconclusive"] == pytest.approx(1.0)
    assert rates["moves"] == pytest.approx(rates["moves_positive"] + rates["moves_negative"])


def test_inputs_are_checked():
    cfg = load_paired_config()
    with pytest.raises(ValueError):
        simulate_gamma1(0.0, 0.0, V_REF, 5, m=1, cfg=cfg)
    with pytest.raises(ValueError):
        simulate_gamma1(0.0, 0.01, V_REF, 1, m=1, cfg=cfg)
    with pytest.raises(ValueError):
        simulate_gamma1(0.0, 0.01, V_REF, 5, m=3, cfg=cfg)


REF = np.asarray([0.684, 0.672, 0.689, 0.671, 0.677])  # a known reused arm (illustrative values)


@pytest.mark.parametrize("m", [1, 2])
@pytest.mark.parametrize("true", [0.0, 0.03, -0.07])
def test_reused_contrast_outcomes_equal_stage2_decision(m, true):
    """The conditional simulation's outcome is stage2_decision's on (new seeds, known seeds)."""
    cfg = load_paired_config()
    sim = simulate_reused_contrast(true, 0.015, V_REF, 5, reference=REF, m=m, cfg=cfg, reps=2000)
    for k in (0, 1, 100, 1000, 1999):
        want = stage2_decision(
            float(sim["point"][k]),
            two_point_draws(V_REF),
            (sim["seeds"][k], REF),
            primary_contrasts=m,
            cfg=cfg,
        )
        assert want["outcome"] == sim["outcome"][k]
    rates = sim["rates"]
    assert rates["moves"] + rates["bounded"] + rates["inconclusive"] == pytest.approx(1.0)
    # the true contrast is measured from the reference's mean
    assert np.mean(sim["point"]) == pytest.approx(true, abs=0.002)


def test_reused_contrast_inputs_are_checked():
    cfg = load_paired_config()
    with pytest.raises(ValueError, match="two reference seeds"):
        simulate_reused_contrast(0.0, 0.01, V_REF, 5, reference=REF[:1], m=1, cfg=cfg)
    with pytest.raises(ValueError, match="tau > 0"):
        simulate_reused_contrast(0.0, 0.0, V_REF, 5, reference=REF, m=1, cfg=cfg)
