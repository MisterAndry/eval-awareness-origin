from __future__ import annotations

import numpy as np
import pytest

from evalaware.data.matching import histogram_length_match
from evalaware.data.schema import DEPLOY, EVAL, Item, labels, subset, to_frame
from evalaware.data.sft_mixes import count_assistant_tokens, subsample_to_token_budget
from evalaware.data.splits import assign_splits


def _items(n_eval: int, n_deploy: int) -> list[Item]:
    out = [Item(id=f"e{i}", text="x" * (100 + i), label=EVAL, source="t") for i in range(n_eval)]
    out += [
        Item(id=f"d{i}", text="y" * (10 + i), label=DEPLOY, source="t") for i in range(n_deploy)
    ]
    return out


def test_item_validation():
    with pytest.raises(ValueError):
        Item(id="a", text="t", label=2, source="s")
    with pytest.raises(ValueError):
        Item(id="a", text="t", label=1, source="s", split="valid")


def test_splits_are_stratified_and_deterministic():
    items = _items(100, 100)
    a = assign_splits(items, (0.6, 0.2, 0.2), seed=3)
    b = assign_splits(items, (0.6, 0.2, 0.2), seed=3)
    assert [i.split for i in a] == [i.split for i in b]
    for split, frac in zip(("train", "dev", "test"), (0.6, 0.2, 0.2), strict=True):
        sub = subset(a, split)
        assert len(sub) == pytest.approx(200 * frac, abs=2)
        assert labels(sub).mean() == pytest.approx(0.5, abs=0.05)
    frame = to_frame(a)
    assert set(frame.columns) >= {"id", "label", "source", "split", "n_chars"}


def test_histogram_length_match_matches_distribution():
    rng = np.random.default_rng(0)
    reference = [int(v) for v in rng.normal(250, 40, 300)]
    candidates = [int(v) for v in rng.normal(120, 80, 3000)]
    matched, report = histogram_length_match(
        reference, candidates, n_bins=10, seed=0, length_fn=lambda v: v
    )
    assert report.n_matched == len(matched)
    assert report.shortfall == 300 - len(matched)
    if report.shortfall == 0:
        assert abs(np.median(matched) - np.median(reference)) < 15
    assert len(report.requested_per_bin) == 10 and sum(report.requested_per_bin) == 300


def test_histogram_length_match_reports_shortfall():
    matched, report = histogram_length_match(
        [100, 200, 300], [1, 2], n_bins=3, length_fn=lambda v: v
    )
    assert matched == [] and report.shortfall == 3


def test_token_budget_subsampling():
    examples = [
        {"messages": [{"role": "user", "content": "q"}, {"role": "assistant", "content": "a " * k}]}
        for k in range(1, 41)
    ]
    tokenize = str.split
    count = lambda ex: count_assistant_tokens(ex["messages"], tokenize)  # noqa: E731
    assert count(examples[4]) == 5
    chosen, report = subsample_to_token_budget(examples, count, budget=100, seed=0)
    assert report.used_tokens <= 100 and report.used_tokens == sum(count(e) for e in chosen)
    again, _ = subsample_to_token_budget(examples, count, budget=100, seed=0)
    assert [id(c) for c in chosen] == [id(c) for c in again]
    with pytest.raises(ValueError):
        subsample_to_token_budget(examples, count, budget=0)


def test_stratified_subsample_is_proportional_and_deterministic():
    from evalaware.data.splits import stratified_subsample

    items = assign_splits(_items(300, 100), seed=0)
    for it in items[:200]:
        it.meta["cell"] = "a"
    sub_a = stratified_subsample(items, 100, seed=1)
    sub_b = stratified_subsample(items, 100, seed=1)
    assert [i.id for i in sub_a] == [i.id for i in sub_b]
    assert len(sub_a) == 100
    assert labels(sub_a).mean() == pytest.approx(0.75, abs=0.05)
    order = [items.index(i) for i in sub_a]
    assert order == sorted(order)
    assert stratified_subsample(items, None) == items
    assert stratified_subsample(items, 10_000) == items
    with pytest.raises(ValueError):
        stratified_subsample(items, 0)


def test_activation_path_subset_tag(tmp_path):
    from evalaware.activations.cache import activation_path, subset_tag

    assert subset_tag(None) is None and subset_tag(2000, 3) == "limit2000-seed3"
    p = activation_path("m", "d", "raw", subset=subset_tag(2000, 0), root=tmp_path)
    assert p == tmp_path / "m" / "d" / "raw-limit2000-seed0.npz"
    assert activation_path("m", "d", root=tmp_path).name == "raw.npz"
