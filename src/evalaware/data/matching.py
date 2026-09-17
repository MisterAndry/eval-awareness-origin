"""Length histogram matching (Devbunova 2026 recipe; docs/methods/datasets.md section 3)."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import TypeVar

import numpy as np

T = TypeVar("T")


@dataclass
class MatchReport:
    n_bins: int
    bin_edges: list[float]
    requested_per_bin: list[int]
    obtained_per_bin: list[int]
    shortfall: int = 0
    notes: list[str] = field(default_factory=list)

    @property
    def n_matched(self) -> int:
        return int(sum(self.obtained_per_bin))


def histogram_length_match(
    reference: Sequence[T],
    candidates: Sequence[T],
    *,
    n_bins: int = 30,
    seed: int = 0,
    length_fn: Callable[[T], int] = len,  # type: ignore[assignment]
) -> tuple[list[T], MatchReport]:
    """Sample candidates so their length histogram matches the reference.

    Bins are percentile-based on the reference lengths (n_bins bins of ~equal reference count).
    For each bin, the same number of candidates falling into that bin is drawn without replacement.
    Candidates outside the reference length range are never used. If a bin has too few
    candidates, all of them are taken and the shortfall is reported; callers decide whether the
    shortfall is acceptable (record it in the experiment README).

    Returns (matched_candidates, report). Order of the returned list is by bin then random.
    """
    if n_bins < 1:
        raise ValueError("n_bins must be >= 1")
    if not reference:
        return [], MatchReport(n_bins, [], [], [], notes=["empty reference"])
    ref_len = np.asarray([length_fn(x) for x in reference], dtype=float)
    cand_len = np.asarray([length_fn(x) for x in candidates], dtype=float)
    edges = np.quantile(ref_len, np.linspace(0, 1, n_bins + 1))
    ref_bins = np.clip(np.searchsorted(edges, ref_len, side="right") - 1, 0, n_bins - 1)
    cand_bins = np.searchsorted(edges, cand_len, side="right") - 1
    in_range = (cand_len >= edges[0]) & (cand_len <= edges[-1])
    cand_bins = np.where(in_range, np.clip(cand_bins, 0, n_bins - 1), -1)  # -1 = outside range
    rng = np.random.default_rng(seed)
    matched: list[T] = []
    requested, obtained = [], []
    for b in range(n_bins):
        want = int((ref_bins == b).sum())
        pool = np.flatnonzero(cand_bins == b)
        take = min(want, len(pool))
        chosen = rng.choice(pool, size=take, replace=False) if take else np.array([], dtype=int)
        matched.extend(candidates[i] for i in chosen)
        requested.append(want)
        obtained.append(take)
    report = MatchReport(
        n_bins=n_bins,
        bin_edges=[float(e) for e in edges],
        requested_per_bin=requested,
        obtained_per_bin=obtained,
        shortfall=int(sum(requested) - sum(obtained)),
    )
    if report.shortfall:
        report.notes.append(f"{report.shortfall} items short across bins; see obtained_per_bin")
    return matched, report
