"""Seeded spot re-extraction of reused caches (evalaware.activations.spot_check; ADR-0012 R5).

No model is loaded: spot_check_cache takes the extraction function as an argument, and the tests
pass fakes that return the stored rows, perturbed rows or another model's rows."""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from evalaware.activations.cache import (
    ActivationStore,
    CacheIdentityError,
    activation_path,
    identity_record,
)
from evalaware.activations.spot_check import (
    batch_rows,
    compare_arrays,
    spot_batches,
    spot_check_cache,
    verdict,
)
from evalaware.data.schema import DEPLOY, EVAL, Item
from evalaware.utils.config import ModelConfig

DATASET = {"id": "ds", "version": "v1", "exact_sha256": None}
TOL = {"rel_l2_max": 0.02, "cosine_min": 0.9995}


def _mc(**changes) -> ModelConfig:
    mc = ModelConfig(
        id="m", hf_id="org/m", family="f", size_b=0.1, stage="base", base="m", revision="r1"
    )
    return dataclasses.replace(mc, **changes)


def _items(n: int) -> list[Item]:
    return [
        Item(id=f"ds:{k}", text=f"prompt {k}", label=EVAL if k % 3 else DEPLOY, source="ds")
        for k in range(n)
    ]


def _cache(tmp_path, items, mc, batch_size=4, width=6):
    rng = np.random.default_rng(1)
    arrays = {
        f"L{ly}/{pos}": rng.standard_normal((len(items), width)).astype(np.float16)
        for ly in (0, 1, 2)
        for pos in ("last_token", "mean_pool")
    }
    ident = identity_record(
        dataset=DATASET,
        subset=None,
        items=items,
        model_cfg=mc,
        template="raw",
        max_length=1024,
        positions=["last_token", "mean_pool"],
        layers="all",
        batch_size=batch_size,
        commit="abc",
    )
    path = activation_path(mc.id, "ds", "raw", root=tmp_path)
    ActivationStore.from_extraction(
        arrays, [it.id for it in items], [it.label for it in items], {}, identity=ident
    ).save(path)
    return path, arrays


def test_spot_batches_are_seeded_distinct_sorted_and_bounded():
    a = spot_batches(3114, 8, 8, seed=0)
    assert np.array_equal(a, spot_batches(3114, 8, 8, seed=0))
    assert not np.array_equal(a, spot_batches(3114, 8, 8, seed=1))
    assert len(set(a.tolist())) == 8 and (np.diff(a) > 0).all()
    assert a.min() >= 0 and a.max() <= 389  # 3 114 items = 389 full batches + one of 2
    with pytest.raises(ValueError):
        spot_batches(10, 4, 4, seed=0)  # only three batches exist


@pytest.mark.parametrize("n_items", [21, 24])
def test_rebatching_the_selected_rows_reproduces_every_original_batch(n_items):
    """The property the module relies on: extracting the concatenated rows with the same batch
    size gives exactly the original batches, including a partial last batch."""
    bs = 4
    original = [list(range(s, min(s + bs, n_items))) for s in range(0, n_items, bs)]
    for seed in range(20):
        chosen = spot_batches(n_items, bs, 3, seed=seed)
        rows = batch_rows(chosen, n_items, bs)
        rebatched = [rows[s : s + bs].tolist() for s in range(0, len(rows), bs)]
        assert rebatched == [original[b] for b in chosen]
    with pytest.raises(ValueError):
        batch_rows([3, 1], n_items, bs)


def test_compare_arrays_identical_perturbed_and_non_finite():
    rng = np.random.default_rng(0)
    c = rng.standard_normal((5, 16)).astype(np.float16)
    same = compare_arrays({"k": c}, {"k": c.copy()})["k"]
    assert same["rel_l2_max"] == 0 and same["cosine_min"] == pytest.approx(1.0)
    assert same["identical_rows"] == 1.0 and same["nonfinite_mismatch"] == 0
    noisy = (c.astype(np.float64) * (1 + 0.1 * rng.standard_normal(c.shape))).astype(np.float16)
    r = compare_arrays({"k": c}, {"k": noisy})["k"]
    assert 0.03 < r["rel_l2_max"] < 0.3 and r["identical_rows"] < 1.0
    # an overflow to inf in the same place is not a mismatch; in one array only it is
    ci = c.copy()
    ci[0, 0] = np.inf
    assert compare_arrays({"k": ci}, {"k": ci.copy()})["k"]["nonfinite_mismatch"] == 0
    assert compare_arrays({"k": ci}, {"k": c})["k"]["nonfinite_mismatch"] == 1
    with pytest.raises(ValueError):
        compare_arrays({"k": c}, {"k": c[:, :8]})


def test_verdict_fails_on_any_key_outside_tolerance():
    ok = {"rel_l2_max": 0.0, "cosine_min": 1.0, "nonfinite_mismatch": 0}
    assert verdict({"a": ok, "b": ok}, **TOL)["passes"]
    far = {"rel_l2_max": 0.09, "cosine_min": 0.996, "nonfinite_mismatch": 0}
    v = verdict({"a": ok, "b": far}, **TOL)
    assert not v["passes"] and v["failing"] == ["b"] and v["worst_rel_l2"]["key"] == "b"
    inf = {**ok, "nonfinite_mismatch": 2}
    assert verdict({"a": inf}, **TOL)["failing"] == ["a"]


def _run(path, items, mc, fake, n_batches=2):
    return spot_check_cache(
        path,
        items=items,
        model_cfg=mc,
        template="raw",
        max_length=1024,
        positions=["last_token", "mean_pool"],
        n_batches=n_batches,
        seed=0,
        extract=fake,
        **TOL,
    )


def test_spot_check_cache_passes_on_the_stored_rows_and_fails_on_other_rows(tmp_path):
    items, mc = _items(22), _mc()
    path, arrays = _cache(tmp_path, items, mc)
    seen = {}

    def replay(model_cfg, texts, *, layers, positions, template, max_length, batch_size, device):
        rows = [int(t.split()[1]) for t in texts]
        seen.update(model=model_cfg.id, batch_size=batch_size, layers=layers, rows=rows)
        return {k: v[rows] for k, v in arrays.items()}

    report = _run(path, items, mc, replay)
    assert report["verdict"]["passes"] and report["identity_origin"] == "identity record"
    assert seen["batch_size"] == 4 and seen["layers"] is None and seen["model"] == "m"
    assert seen["rows"] == batch_rows(report["batches"], 22, 4).tolist()
    assert report["n_rows"] == len(seen["rows"])

    def shifted(model_cfg, texts, **kw):
        rows = [(int(t.split()[1]) + 1) % len(items) for t in texts]
        return {k: v[rows] for k, v in arrays.items()}

    bad = _run(path, items, mc, shifted)
    assert not bad["verdict"]["passes"]
    assert len(bad["verdict"]["failing"]) == len(arrays)


def test_spot_check_cache_validates_identity_before_extracting(tmp_path):
    items, mc = _items(12), _mc()
    path, _ = _cache(tmp_path, items, mc)

    def never(*args, **kwargs):
        raise AssertionError("extraction must not run on a cache that fails validation")

    with pytest.raises(CacheIdentityError):
        _run(path, items, _mc(revision="r2"), never)
