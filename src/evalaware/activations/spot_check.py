"""Seeded spot re-extraction of a reused activation cache (ADR-0012 R5; docs/methods/probes.md §1).

A legacy cache (written before R-C, read through a post-hoc binding) that a new pre-registration
reuses is checked by re-extracting a seeded sample of its extraction batches with the current
code, the pinned model revision and the settings its identity records, and comparing the new
arrays with the stored ones within a tolerance the pre-registration states.

Whole batches are re-extracted, in their original order. extract_residual batches consecutive
items (no sorting) and left-pads each batch to its longest item, so re-extracting the items of
batches b1 < b2 < ... concatenated with the recorded batch size reproduces every batch's
composition and padding exactly: every batch is full except possibly the last one of the set,
which sorts last. The comparison therefore measures numerical reproducibility, not the effect
of a different padding.

Per array key (layer/position) and re-extracted item the comparison computes, in float64 over the
finite entries: the relative L2 error ||fresh - cached|| / ||cached|| and the cosine; the
pattern of non-finite entries (float16 overflow) must be identical. A cache passes when every
key's largest relative error is <= rel_l2_max and its smallest cosine >= cosine_min, with no
non-finite mismatch. Nothing here reads a label or a probe score.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.activations.cache import ActivationStore, recorded_identity, validate_store
from evalaware.activations.extract import extract_residual
from evalaware.data.schema import Item
from evalaware.utils.config import ModelConfig


def spot_batches(n_items: int, batch_size: int, n_batches: int, seed: int) -> np.ndarray:
    """Indices of n_batches distinct extraction batches drawn uniformly without replacement with
    numpy's default_rng(seed); sorted ascending. Raises if the set has fewer batches."""
    if n_items < 1 or batch_size < 1 or n_batches < 1:
        raise ValueError("n_items, batch_size and n_batches must be positive")
    total = -(-n_items // batch_size)
    if n_batches > total:
        raise ValueError(f"asked for {n_batches} batches, the set has {total}")
    rng = np.random.default_rng(seed)
    return np.sort(rng.choice(total, size=n_batches, replace=False))


def batch_rows(batches: Sequence[int], n_items: int, batch_size: int) -> np.ndarray:
    """Item indices of the given batches, in batch order (ascending batch index required, so that
    re-extracting them with batch_size keeps each batch's composition; module docstring)."""
    b = np.asarray(batches, dtype=int)
    if np.any(np.diff(b) <= 0):
        raise ValueError("batches must be strictly ascending")
    rows = [np.arange(i * batch_size, min((i + 1) * batch_size, n_items)) for i in b]
    return np.concatenate(rows) if rows else np.empty(0, dtype=int)


def compare_arrays(
    cached: Mapping[str, np.ndarray], fresh: Mapping[str, np.ndarray]
) -> dict[str, dict[str, float | int]]:
    """Per key of `fresh` (arrays [n, d] of the same re-extracted items, in the same order as the
    rows of `cached[key]`): max and median relative L2 error, min cosine, max absolute difference,
    the fraction of bit-identical rows and the number of entries whose finiteness differs.
    Returns {key: {rel_l2_max, rel_l2_median, cosine_min, max_abs, identical_rows,
    nonfinite_mismatch}}."""
    out: dict[str, dict[str, float | int]] = {}
    for k, f16 in fresh.items():
        if k not in cached:
            raise KeyError(f"{k} is not in the cache")
        c = np.asarray(cached[k], dtype=np.float64)
        f = np.asarray(f16, dtype=np.float64)
        if c.shape != f.shape:
            raise ValueError(f"{k}: cached shape {c.shape} != fresh shape {f.shape}")
        fin_c, fin_f = np.isfinite(c), np.isfinite(f)
        mismatch = int(np.sum(fin_c != fin_f))
        same_inf = ~fin_c & ~fin_f & (c == f)
        both = fin_c & fin_f
        cz, fz = np.where(both, c, 0.0), np.where(both, f, 0.0)
        diff = np.linalg.norm(fz - cz, axis=1)
        norm_c = np.linalg.norm(cz, axis=1)
        norm_f = np.linalg.norm(fz, axis=1)
        rel = np.where(norm_c > 0, diff / np.where(norm_c > 0, norm_c, 1.0), diff)
        denom = norm_c * norm_f
        cos = np.where(denom > 0, (cz * fz).sum(axis=1) / np.where(denom > 0, denom, 1.0), 1.0)
        identical = np.all((both & (c == f)) | same_inf, axis=1)
        out[k] = {
            "rel_l2_max": float(rel.max()),
            "rel_l2_median": float(np.median(rel)),
            "cosine_min": float(cos.min()),
            "max_abs": float(np.abs(fz - cz).max()),
            "identical_rows": float(identical.mean()),
            "nonfinite_mismatch": mismatch,
        }
    return out


def verdict(
    per_key: Mapping[str, Mapping[str, float | int]], *, rel_l2_max: float, cosine_min: float
) -> dict[str, Any]:
    """Pass/fail of a compare_arrays report against the tolerance (module docstring). Returns
    {passes, tolerance, worst_rel_l2: {key, value}, worst_cosine: {key, value},
    nonfinite_mismatch, failing}."""
    worst_rel = max(per_key.items(), key=lambda kv: kv[1]["rel_l2_max"])
    worst_cos = min(per_key.items(), key=lambda kv: kv[1]["cosine_min"])
    failing = sorted(
        k
        for k, r in per_key.items()
        if r["rel_l2_max"] > rel_l2_max or r["cosine_min"] < cosine_min or r["nonfinite_mismatch"]
    )
    return {
        "passes": not failing,
        "tolerance": {"rel_l2_max": rel_l2_max, "cosine_min": cosine_min},
        "worst_rel_l2": {"key": worst_rel[0], "value": float(worst_rel[1]["rel_l2_max"])},
        "worst_cosine": {"key": worst_cos[0], "value": float(worst_cos[1]["cosine_min"])},
        "nonfinite_mismatch": int(sum(int(r["nonfinite_mismatch"]) for r in per_key.values())),
        "failing": failing,
    }


def spot_check_cache(
    path: Path,
    *,
    items: Sequence[Item],
    model_cfg: ModelConfig,
    template: str,
    max_length: int,
    positions: Sequence[str],
    n_batches: int,
    seed: int,
    rel_l2_max: float,
    cosine_min: float,
    device: str | None = None,
    extract: Callable[..., dict[str, np.ndarray]] = extract_residual,
) -> dict[str, Any]:
    """Validate the cache at `path` against its inputs (cache.validate_store), re-extract the items
    of spot_batches(len(items), recorded batch size, n_batches, seed) with `extract` (default
    extract_residual) at the recorded layers and the given settings, and compare every stored
    key. Returns {cache, identity_origin, batch_size, batches, n_rows, per_key, verdict}."""
    store = ActivationStore.load(path)
    origin = validate_store(
        store,
        path,
        items=items,
        model_cfg=model_cfg,
        template=template,
        max_length=max_length,
        positions=positions,
    )
    identity, _ = recorded_identity(path, store)
    batch_size = identity.get("batch_size")
    if not batch_size:
        raise ValueError(f"{path}: no batch size recorded; the batches cannot be reproduced")
    layers = identity["readout"]["layers"]
    batches = spot_batches(len(items), int(batch_size), n_batches, seed)
    rows = batch_rows(batches, len(items), int(batch_size))
    fresh = extract(
        model_cfg,
        [items[i].text for i in rows],
        layers=None if layers == "all" else layers,
        positions=list(positions),
        template=template,
        max_length=max_length,
        batch_size=int(batch_size),
        device=device,
    )
    stored_keys = {k for k in store.arrays if k.split("/", 1)[1] in positions}
    if set(fresh) != stored_keys:
        raise ValueError(f"{path}: re-extracted keys differ from the stored ones")
    per_key = compare_arrays({k: store.arrays[k][rows] for k in fresh}, fresh)
    return {
        "cache": str(path),
        "identity_origin": origin,
        "batch_size": int(batch_size),
        "seed": seed,
        "batches": [int(b) for b in batches],
        "n_rows": int(len(rows)),
        "per_key": per_key,
        "verdict": verdict(per_key, rel_l2_max=rel_l2_max, cosine_min=cosine_min),
    }
