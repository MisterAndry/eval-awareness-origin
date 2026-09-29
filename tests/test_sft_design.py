"""Design-matrix and paired-selection tests for ADR-0020 (ADR-0012 R2 verification)."""

import numpy as np
import pytest

from evalaware.data.sft_design import (
    NUISANCE_COLUMNS,
    aliased_contrasts,
    design_checks,
    historical_stage3_cells,
    pair_eligible,
    paired_loss_tokens,
    pilot_cells,
    pilot_contrasts,
    select_exact_budget,
    stage3_cells,
    stage3_contrasts,
)

BUDGET = 6_000_000


def test_stage3_rewrite_indicator_constant_and_orthogonal():
    cells = stage3_cells(BUDGET)
    assert set(cells["rewritten"]) == {1}
    checks = design_checks(cells, stage3_contrasts())
    for name in ("format", "source", "interaction"):
        for column in ("rewritten", "response_policy", "unit", "budget"):
            assert checks[name][column] == 0.0, (name, column)
    assert aliased_contrasts(cells, stage3_contrasts(), "rewritten") == []


def test_stage3_format_and_interaction_compare_common_originals():
    checks = design_checks(stage3_cells(BUDGET), stage3_contrasts())
    assert checks["format"]["original_set"] == 0.0
    assert checks["interaction"]["original_set"] == 0.0
    # Source compares different original sets by definition (a source bundle).
    assert checks["source"]["original_set"] == 1.0


def test_stage3_contrasts_are_mutually_orthogonal():
    c = stage3_contrasts()
    names = list(c)
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            assert float(np.dot(c[a].to_numpy(), c[b].to_numpy())) == 0.0


def test_historical_design_aliases_rewriting_with_interaction():
    cells = historical_stage3_cells(BUDGET)
    assert aliased_contrasts(cells, stage3_contrasts(), "rewritten") == ["interaction"]
    checks = design_checks(cells, stage3_contrasts())
    assert checks["interaction"]["rewritten"] == 2.0
    assert checks["format"]["original_set"] > 0.0


def test_pilot_gamma2_varies_only_target_format():
    cells = pilot_cells(BUDGET)
    checks = design_checks(cells, pilot_contrasts(), columns=(*NUISANCE_COLUMNS, "source"))
    assert all(v == 0.0 for v in checks["gamma2"].values())
    assert (
        design_checks(cells, pilot_contrasts(), columns=("target_format",))["gamma2"][
            "target_format"
        ]
        == 1.0
    )
    # Gamma1 is a bundle: training, rewriting, source, unit and budget all change against base.
    assert all(checks["gamma1"][c] == 1.0 for c in ("rewritten", "response_policy", "unit"))


def test_design_checks_reject_bad_contrasts():
    cells = pilot_cells(BUDGET)
    bad = {"x": pilot_contrasts()["gamma1"] * 0 + 1.0}
    with pytest.raises(ValueError, match="sum to 0"):
        design_checks(cells, bad)
    unknown = {"x": stage3_contrasts()["format"]}
    with pytest.raises(ValueError, match="not in the design"):
        design_checks(cells, unknown)


def test_pair_eligible_requires_both_renderings_untruncated():
    mask = pair_eligible([100, 2049, 2048, 10], [2048, 50, 2049, 10], 2048)
    assert mask.tolist() == [True, False, False, True]
    with pytest.raises(ValueError):
        pair_eligible([1, 2], [1], 2048)
    with pytest.raises(ValueError):
        pair_eligible([0], [1], 2048)


def test_paired_loss_tokens_must_match():
    assert paired_loss_tokens([3, 4], [3, 4]).tolist() == [3, 4]
    with pytest.raises(ValueError, match="unequal"):
        paired_loss_tokens([3, 4], [3, 5])


def test_select_exact_budget_hits_budget_exactly_and_is_deterministic():
    rng = np.random.default_rng(1)
    n = rng.integers(0, 2000, 20_000)
    a = select_exact_budget(n, 1_000_000, seed=0)
    b = select_exact_budget(n, 1_000_000, seed=0)
    assert np.array_equal(a, b)
    assert int(n[a].sum()) == 1_000_000
    assert len(set(a.tolist())) == len(a)
    assert (n[a] > 0).all()
    c = select_exact_budget(n, 1_000_000, seed=1)
    assert int(n[c].sum()) == 1_000_000 and not np.array_equal(a, c)


def test_select_exact_budget_prefix_is_the_shuffled_order():
    n = np.full(100, 10)
    sel = select_exact_budget(n, 500, seed=3, reserve=100, windows=(16,))
    order = np.random.default_rng(3).permutation(100)
    assert sel.tolist() == order[:50].tolist()


def test_select_exact_budget_stops_when_infeasible():
    with pytest.raises(ValueError, match="pool too small"):
        select_exact_budget(np.array([5, 5]), 100, seed=0, reserve=10)
    # Only even counts cannot complete an odd remainder.
    with pytest.raises(ValueError, match="no exact completion"):
        select_exact_budget(np.full(1000, 4), 1001, seed=0, reserve=100, windows=(16,))
    with pytest.raises(ValueError):
        select_exact_budget(np.array([1.5]), 10, seed=0, reserve=1)


def test_shared_responses_give_equal_arm_totals():
    rng = np.random.default_rng(2)
    loss = rng.integers(1, 800, 5000)
    prompts_b = rng.integers(20, 1500, 5000)
    prompts_f = (prompts_b * 0.9).astype(int) + 1
    eligible = pair_eligible(prompts_b + loss, prompts_f + loss, 2048)
    per_pair = paired_loss_tokens(loss[eligible], loss[eligible])
    sel = select_exact_budget(per_pair, 300_000, seed=0)
    assert int(loss[eligible][sel].sum()) == 300_000
