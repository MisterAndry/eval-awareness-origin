"""Symmetric SFT intervention design: cells, contrasts, nuisance checks and paired selection.

Contract: ADR-0020 (proposed; the R-G design), ADR-0012 R2, ADR-0017 (symmetric Gamma2, R-E5
mapping of Stage 3 estimands to W), ADR-0018 option 1 (exact loss-token equality) and ADR-0019 R5
(pairwise truncation). Everything here is model-free and label-blind: it reads design factors,
token counts and a seed, never a prompt label or a checkpoint score.

1. `pilot_cells` and `stage3_cells` give one row per arm with the factors a contrast may vary
   (source, target format) and the nuisance factors the design must hold constant or document
   (rewriting, response policy, unit, original set, budget). `historical_stage3_cells` is the
   pre-ADR-0012 design, kept as the counterexample in which the rewrite indicator is aliased
   with the interaction.
2. `pilot_contrasts` and `stage3_contrasts` return weights on arm-mean W. `design_checks` returns,
   for every contrast and nuisance column, the largest absolute inner product of the contrast with
   an indicator of one level of that column: 0 means the contrast does not vary that factor.
3. `pair_eligible`, `paired_loss_tokens` and `select_exact_budget` implement the paired selection
   rule: a pair enters both format arms only if neither full rendering is truncated, the shared
   response gives identical loss tokens in both arms, and whole pairs are chosen to an exact total.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

import numpy as np
import pandas as pd

NUISANCE_COLUMNS = ("rewritten", "response_policy", "unit", "original_set", "budget")
STAGE3_FACTORIAL = ("curated_bench", "curated_free", "wild_bench", "wild_free")


def _cells(rows: Sequence[Mapping[str, object]]) -> pd.DataFrame:
    frame = pd.DataFrame(list(rows)).set_index("arm")
    if frame.index.duplicated().any():
        raise ValueError("arm names must be unique")
    return frame


def pilot_cells(budget: int) -> pd.DataFrame:
    """Return the Stage 2 pilot arms of ADR-0020: base, the two symmetric WildChat format arms and
    the native Dolci calibration arm. `budget` is the exact loss-token total of each trained arm."""
    common = {"response_policy": "shared_original", "unit": "single_exchange", "budget": budget}
    return _cells(
        [
            {
                "arm": "base",
                "trained": 0,
                "source": "none",
                "target_format": "none",
                "rewritten": 0,
                "response_policy": "none",
                "unit": "none",
                "original_set": "none",
                "budget": 0,
            },
            {
                "arm": "wild_free",
                "trained": 1,
                "source": "wildchat",
                "target_format": "free",
                "rewritten": 1,
                "original_set": "wildchat",
                **common,
            },
            {
                "arm": "wild_bench",
                "trained": 1,
                "source": "wildchat",
                "target_format": "benchmark",
                "rewritten": 1,
                "original_set": "wildchat",
                **common,
            },
            {
                "arm": "dolci",
                "trained": 1,
                "source": "dolci",
                "target_format": "native",
                "rewritten": 0,
                "response_policy": "native",
                "unit": "native_multi_turn",
                "original_set": "dolci",
                "budget": budget,
            },
        ]
    )


def stage3_cells(budget: int) -> pd.DataFrame:
    """Return the four symmetric Stage 3 cells (ADR-0012 R2, ADR-0020). Every cell is rewritten,
    including into its source's native format; both format cells of a source share one original
    set (common acceptance); responses are the shared originals; the budget is exact."""
    rows = []
    for source, label in (("ultrachat", "curated"), ("wildchat", "wild")):
        for fmt, short in (("benchmark", "bench"), ("free", "free")):
            rows.append(
                {
                    "arm": f"{label}_{short}",
                    "trained": 1,
                    "source": source,
                    "target_format": fmt,
                    "rewritten": 1,
                    "response_policy": "shared_original",
                    "unit": "single_exchange",
                    "original_set": source,
                    "budget": budget,
                }
            )
    return _cells(rows)


def historical_stage3_cells(budget: int) -> pd.DataFrame:
    """Return research plan §3.1's pre-ADR-0012 cells: only the off-diagonal cells are rewritten
    (curated x conversational, wild x canonical). Kept as the aliasing counterexample."""
    cells = stage3_cells(budget)
    cells["rewritten"] = [0, 1, 1, 0]  # curated_bench, curated_free, wild_bench, wild_free
    cells["original_set"] = [f"{s}_{a}" for s, a in zip(cells["source"], cells.index, strict=True)]
    return cells


def pilot_contrasts() -> dict[str, pd.Series]:
    """Return the pilot's primary contrasts on arm-mean W (ADR-0016 P2.3 as amended by ADR-0017):
    Gamma1 = wild_free - base; Gamma2 = wild_bench - wild_free. The calibration numerator
    dolci - base (P2.4) is reported, not primary."""
    arms = ["base", "wild_free", "wild_bench", "dolci"]
    return {
        "gamma1": pd.Series([-1.0, 1.0, 0.0, 0.0], index=arms),
        "gamma2": pd.Series([0.0, -1.0, 1.0, 0.0], index=arms),
        "calibration_numerator": pd.Series([-1.0, 0.0, 0.0, 1.0], index=arms),
    }


def stage3_contrasts() -> dict[str, pd.Series]:
    """Return ADR-0017's Stage 3 estimands on cell-mean W: format = mean within-source
    benchmark - free; source = mean within-format curated - wild; interaction = difference of
    the two within-source format contrasts (curated minus wild)."""
    idx = list(STAGE3_FACTORIAL)
    return {
        "format": pd.Series([0.5, -0.5, 0.5, -0.5], index=idx),
        "source": pd.Series([0.5, 0.5, -0.5, -0.5], index=idx),
        "interaction": pd.Series([1.0, -1.0, -1.0, 1.0], index=idx),
    }


def design_checks(
    cells: pd.DataFrame,
    contrasts: Mapping[str, pd.Series],
    columns: Sequence[str] = NUISANCE_COLUMNS,
) -> dict[str, dict[str, float]]:
    """Return {contrast: {column: max_level |sum_a w_a * 1[column_a == level]|}}.

    A value of 0 means the contrast gives equal total weight to every level of the column, so a
    column that is constant over the contrasted arms, or balanced across them, cannot enter the
    contrast's expectation additively. Every contrast must sum to 0 and name only known arms.
    """
    out: dict[str, dict[str, float]] = {}
    for name, weights in contrasts.items():
        unknown = set(weights.index) - set(cells.index)
        if unknown:
            raise ValueError(f"{name}: arms not in the design: {sorted(unknown)}")
        if not np.isclose(weights.sum(), 0.0):
            raise ValueError(f"{name}: contrast weights must sum to 0")
        sub = cells.loc[weights.index]
        out[name] = {}
        for column in columns:
            values = sub[column]
            out[name][column] = float(
                max(abs(float(weights[values == level].sum())) for level in values.unique())
            )
    return out


def aliased_contrasts(
    cells: pd.DataFrame, contrasts: Mapping[str, pd.Series], column: str
) -> list[str]:
    """Return the contrasts to which the centred numeric `column` is proportional over their arms
    (nonzero column variation only). Aliasing means the contrast cannot separate its factor from
    that column: ADR-0012 R2's finding for the historical rewrite indicator."""
    names = []
    for name, weights in contrasts.items():
        x = cells.loc[weights.index, column].astype(float).to_numpy()
        x = x - x.mean()
        w = weights.to_numpy(dtype=float)
        if np.allclose(x, 0.0):
            continue
        if np.isclose(abs(np.dot(x, w)), np.linalg.norm(x) * np.linalg.norm(w)):
            names.append(name)
    return names


def pair_eligible(
    bench_input_tokens: Sequence[int], free_input_tokens: Sequence[int], max_length: int
) -> np.ndarray:
    """Return a boolean mask: True when both full renderings of a pair (template applied, before
    any truncation) fit in `max_length` input tokens (ADR-0019 R5). Length-only and label-blind;
    no rendering is truncated, so the shared response keeps all its loss labels in both arms."""
    b = np.asarray(bench_input_tokens, dtype=np.int64)
    f = np.asarray(free_input_tokens, dtype=np.int64)
    if b.shape != f.shape or b.ndim != 1:
        raise ValueError("token arrays must be one-dimensional and aligned")
    if max_length <= 0 or (b <= 0).any() or (f <= 0).any():
        raise ValueError("token counts and max_length must be positive")
    return (b <= max_length) & (f <= max_length)


def paired_loss_tokens(bench_loss: Sequence[int], free_loss: Sequence[int]) -> np.ndarray:
    """Return the per-pair loss-token count, which must be identical in both format arms under
    the shared-response policy. Raises if any pair differs: the response would then tokenize
    differently after the two prompts, and ADR-0018's exact equality needs a new design."""
    b = np.asarray(bench_loss, dtype=np.int64)
    f = np.asarray(free_loss, dtype=np.int64)
    if b.shape != f.shape or b.ndim != 1:
        raise ValueError("loss arrays must be one-dimensional and aligned")
    if (b < 0).any():
        raise ValueError("loss counts must be nonnegative")
    if not np.array_equal(b, f):
        raise ValueError(f"{int((b != f).sum())} pairs have unequal loss tokens across arms")
    return b


def _exact_subset(values: Sequence[int], target: int) -> list[int] | None:
    """Return positions of a subset of `values` summing exactly to `target`, preferring earlier
    positions (a later item is dropped whenever the sum is reachable without it), or None."""
    if target == 0:
        return []
    mask = (1 << (target + 1)) - 1
    reach = [1]
    for v in values:
        reach.append((reach[-1] | (reach[-1] << int(v))) & mask)
    if not (reach[-1] >> target) & 1:
        return None
    chosen, rest = [], target
    for k in range(len(values), 0, -1):
        if (reach[k - 1] >> rest) & 1:
            continue
        chosen.append(k - 1)
        rest -= int(values[k - 1])
    if rest != 0:  # pragma: no cover - guaranteed by the reachability table
        raise AssertionError("subset reconstruction failed")
    return sorted(chosen)


def select_exact_budget(
    loss_tokens: Sequence[int],
    budget: int,
    *,
    seed: int,
    reserve: int = 4096,
    windows: Sequence[int] = (64, 256, 1024, 4096),
) -> np.ndarray:
    """Return candidate indices, in selection order, whose loss tokens sum exactly to `budget`.

    Label-blind two-phase rule (ADR-0018 option 1; ADR-0020 selection rule):
    1. Permute candidates with `numpy.random.default_rng(seed)`; skip zero-loss candidates; take
       whole candidates in that order until the next one would pass `budget - reserve`.
    2. Complete the remainder exactly with a subset of the next `w` untaken candidates in the same
       order, trying each window size in turn; within a window earlier candidates are preferred.
    Raises ValueError if the pool is too small or no window completes the budget exactly: the
    build then stops (no trimming, padding, repetition or tolerance).
    """
    n = np.asarray(loss_tokens)
    if n.ndim != 1 or not np.issubdtype(n.dtype, np.integer) or (n < 0).any():
        raise ValueError("loss_tokens must be a one-dimensional array of nonnegative integers")
    if budget <= 0 or reserve < 0 or reserve >= budget:
        raise ValueError("need 0 <= reserve < budget")
    order = np.random.default_rng(seed).permutation(len(n))
    chosen: list[int] = []
    used, stop = 0, len(order)
    for pos, i in enumerate(order):
        if n[i] == 0:
            continue
        if used + int(n[i]) > budget - reserve:
            stop = pos
            break
        chosen.append(int(i))
        used += int(n[i])
    rest = [int(i) for i in order[stop:] if n[i] > 0]
    remainder = budget - used
    if sum(int(n[i]) for i in rest) < remainder:
        raise ValueError(f"pool too small: {remainder} loss tokens missing")
    for w in windows:
        window = rest[:w]
        subset = _exact_subset([int(n[i]) for i in window], remainder)
        if subset is not None:
            return np.asarray(chosen + [window[k] for k in subset], dtype=np.int64)
    raise ValueError(f"no exact completion of {remainder} tokens within windows {list(windows)}")
