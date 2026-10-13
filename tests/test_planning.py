"""Planning simulations of a Γ1-type contrast (evalaware.stats.planning; ADR-0016 P2.5)."""

from __future__ import annotations

import pytest

from evalaware.stats.paired_format import load_paired_config, stage2_decision
from evalaware.stats.planning import simulate_gamma1, two_point_draws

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
