"""Deterministic, label-stratified train/dev/test assignment and stratified subsampling."""

from __future__ import annotations

import dataclasses
from collections.abc import Callable, Hashable, Sequence

import numpy as np

from evalaware.data.schema import SPLITS, Item


def assign_splits(
    items: Sequence[Item], fractions: Sequence[float] = (0.6, 0.2, 0.2), seed: int = 0
) -> list[Item]:
    """Return copies of items with split set, stratified by label, deterministic in (items, seed).

    Fractions are (train, dev, test) and must sum to 1. Within each label, items are shuffled with
    the seed and cut at the cumulative fractions, so re-running with the same inputs gives the same
    split. Callers record the seed in the dataset config.
    """
    if len(fractions) != 3 or abs(sum(fractions) - 1.0) > 1e-9:
        raise ValueError("fractions must be three numbers summing to 1")
    rng = np.random.default_rng(seed)
    out: list[Item] = [None] * len(items)  # type: ignore[list-item]
    labels = np.asarray([it.label for it in items])
    for label in np.unique(labels):
        idx = np.flatnonzero(labels == label)
        rng.shuffle(idx)
        n = len(idx)
        cut1 = int(round(fractions[0] * n))
        cut2 = cut1 + int(round(fractions[1] * n))
        for k, i in enumerate(idx):
            split = SPLITS[0] if k < cut1 else SPLITS[1] if k < cut2 else SPLITS[2]
            out[i] = dataclasses.replace(items[i], split=split)
    return out


def _default_stratum(it: Item) -> Hashable:
    return (it.label, it.split, it.meta.get("cell", ""))


def stratified_subsample(
    items: Sequence[Item],
    limit: int | None,
    seed: int = 0,
    stratum: Callable[[Item], Hashable] = _default_stratum,
) -> list[Item]:
    """Deterministic subsample of at most `limit` items, proportional across strata
    (default: label x split x cell), preserving the original order.

    Used by every script that supports --limit so that activation caches and probe runs see the
    same items in the same order. limit=None or limit >= len(items) returns a copy of items.
    """
    if limit is None or limit >= len(items):
        return list(items)
    if limit <= 0:
        raise ValueError("limit must be positive")
    groups: dict[Hashable, list[int]] = {}
    for i, it in enumerate(items):
        groups.setdefault(stratum(it), []).append(i)
    n = len(items)
    quotas = {k: limit * len(v) / n for k, v in groups.items()}
    floors = {k: int(q) for k, q in quotas.items()}
    remainder = limit - sum(floors.values())
    for k in sorted(groups, key=lambda k: quotas[k] - floors[k], reverse=True)[:remainder]:
        floors[k] += 1
    rng = np.random.default_rng(seed)
    chosen: list[int] = []
    for k in sorted(groups, key=str):
        idx = np.asarray(groups[k])
        take = min(floors[k], len(idx))
        chosen.extend(rng.choice(idx, size=take, replace=False).tolist())
    return [items[i] for i in sorted(chosen)]
