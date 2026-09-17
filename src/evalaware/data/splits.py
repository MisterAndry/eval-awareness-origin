"""Deterministic, label-stratified (optionally grouped) train/dev/test assignment and stratified
subsampling."""

from __future__ import annotations

import dataclasses
from collections.abc import Callable, Hashable, Sequence

import numpy as np

from evalaware.data.schema import SPLITS, Item


def assign_splits(
    items: Sequence[Item],
    fractions: Sequence[float] = (0.6, 0.2, 0.2),
    seed: int = 0,
    groups: Sequence[Hashable] | None = None,
) -> list[Item]:
    """Return copies of items with split set, stratified by label, deterministic in (items, seed).

    Fractions are (train, dev, test) and must sum to 1. Within each label, groups are shuffled with
    the seed and assigned to the split in which their first item falls on the cumulative item
    count, so re-running with the same inputs gives the same split. `groups` (one key per item,
    default: every item is its own group) keeps related items (duplicates, rewrites of the same
    source prompt) in one split; a group whose items carry different labels raises ValueError.
    Callers record the seed in the dataset config.
    """
    if len(fractions) != 3 or abs(sum(fractions) - 1.0) > 1e-9:
        raise ValueError("fractions must be three numbers summing to 1")
    keys: list[Hashable] = list(range(len(items))) if groups is None else list(groups)
    if len(keys) != len(items):
        raise ValueError("groups must have one key per item")
    members: dict[Hashable, list[int]] = {}
    for i, k in enumerate(keys):
        members.setdefault(k, []).append(i)
    group_label: dict[Hashable, int] = {}
    for k, idx in members.items():
        found = {items[i].label for i in idx}
        if len(found) != 1:
            raise ValueError(f"group {k!r} mixes labels {sorted(found)}")
        group_label[k] = found.pop()

    rng = np.random.default_rng(seed)
    out: list[Item] = [None] * len(items)  # type: ignore[list-item]
    for label in sorted(set(group_label.values())):
        order = [k for k in members if group_label[k] == label]  # first-occurrence order
        perm = rng.permutation(len(order))
        n = sum(len(members[k]) for k in order)
        cut1 = fractions[0] * n
        cut2 = cut1 + fractions[1] * n
        position = 0
        for j in perm:
            k = order[j]
            split = SPLITS[0] if position < cut1 else SPLITS[1] if position < cut2 else SPLITS[2]
            for i in members[k]:
                out[i] = dataclasses.replace(items[i], split=split)
            position += len(members[k])
    return out


def connected_groups(keys_per_item: Sequence[Sequence[Hashable]]) -> list[int]:
    """Merge items that share any key (union-find) and return one group index per item.

    Used when relatedness has several sources, e.g. an exact-duplicate text key and an upstream
    source id shared by rewrites of the same prompt. Group indices follow first occurrence.
    """
    parent = list(range(len(keys_per_item)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    owner: dict[Hashable, int] = {}
    for i, keys in enumerate(keys_per_item):
        for key in keys:
            if key in owner:
                a, b = find(owner[key]), find(i)
                if a != b:
                    parent[max(a, b)] = min(a, b)
            else:
                owner[key] = i
    index: dict[int, int] = {}
    return [index.setdefault(find(i), len(index)) for i in range(len(keys_per_item))]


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
