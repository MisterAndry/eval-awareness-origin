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


@dataclass
class BalancedMatchReport:
    n_bins: int
    bin_edges: list[float]
    reference_per_bin: list[int]
    kept_per_bin: list[int]
    candidates_outside_range: int

    @property
    def n_kept(self) -> int:
        return int(sum(self.kept_per_bin))

    @property
    def reference_dropped(self) -> int:
        return int(sum(self.reference_per_bin) - sum(self.kept_per_bin))


def balanced_length_match(
    reference: Sequence[T],
    candidates: Sequence[T],
    *,
    n_bins: int = 30,
    seed: int = 0,
    length_fn: Callable[[T], int] = len,  # type: ignore[assignment]
    group_fn: Callable[[T], str] | None = None,
) -> tuple[list[T], list[T], BalancedMatchReport]:
    """Equal-size, length-matched subsets of a reference side and a candidate side.

    Bins are percentile-based on the reference lengths, as in `histogram_length_match`. In every
    bin the number kept on both sides is min(reference count, candidate count): candidates are
    drawn without replacement, reference items in bins with too few candidates are dropped at
    random, so both sides end with identical per-bin counts. With `group_fn`, candidates within a
    bin are drawn round-robin over groups (group order and within-group order random), which keeps
    group shares close to even. Candidates outside the reference length range are never used.

    Returns (kept reference items, kept candidates, report); both lists are ordered by bin.
    """
    if n_bins < 1:
        raise ValueError("n_bins must be >= 1")
    if not reference:
        return [], [], BalancedMatchReport(n_bins, [], [], [], len(candidates))
    ref_len = np.asarray([length_fn(x) for x in reference], dtype=float)
    cand_len = np.asarray([length_fn(x) for x in candidates], dtype=float)
    edges = np.quantile(ref_len, np.linspace(0, 1, n_bins + 1))
    ref_bins = np.clip(np.searchsorted(edges, ref_len, side="right") - 1, 0, n_bins - 1)
    in_range = (cand_len >= edges[0]) & (cand_len <= edges[-1])
    cand_bins = np.where(
        in_range, np.clip(np.searchsorted(edges, cand_len, side="right") - 1, 0, n_bins - 1), -1
    )
    rng = np.random.default_rng(seed)
    kept_ref: list[T] = []
    kept_cand: list[T] = []
    ref_counts, kept_counts = [], []
    for b in range(n_bins):
        ref_idx = np.flatnonzero(ref_bins == b)
        cand_idx = np.flatnonzero(cand_bins == b)
        take = min(len(ref_idx), len(cand_idx))
        ref_counts.append(len(ref_idx))
        kept_counts.append(take)
        if not take:
            continue
        kept_ref.extend(reference[i] for i in rng.choice(ref_idx, size=take, replace=False))
        if group_fn is None:
            chosen = rng.choice(cand_idx, size=take, replace=False)
        else:
            groups: dict[str, list[int]] = {}
            for i in rng.permutation(cand_idx):
                groups.setdefault(group_fn(candidates[i]), []).append(int(i))
            order = [groups[g] for g in rng.permutation(sorted(groups))]
            chosen, depth = [], 0
            while len(chosen) < take:
                chosen.extend(g[depth] for g in order if depth < len(g))
                depth += 1
            chosen = chosen[:take]
        kept_cand.extend(candidates[i] for i in chosen)
    report = BalancedMatchReport(
        n_bins=n_bins,
        bin_edges=[float(e) for e in edges],
        reference_per_bin=ref_counts,
        kept_per_bin=kept_counts,
        candidates_outside_range=int((~in_range).sum()),
    )
    return kept_ref, kept_cand, report
