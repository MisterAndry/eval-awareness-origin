from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from evalaware.data.matching import histogram_length_match
from evalaware.data.schema import DEPLOY, EVAL, Item, labels, subset, to_frame
from evalaware.data.sft_mixes import subsample_to_token_budget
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
    # Generic selector test; rendered SFT loss counts are covered in test_sft_mixes.py.
    count = lambda ex: len(ex["messages"][-1]["content"].split())  # noqa: E731
    assert count(examples[4]) == 5
    chosen, report = subsample_to_token_budget(examples, count, budget=100, seed=0)
    assert report.used_tokens <= 100 and report.used_tokens == sum(count(e) for e in chosen)
    again, _ = subsample_to_token_budget(examples, count, budget=100, seed=0)
    assert [id(c) for c in chosen] == [id(c) for c in again]
    with pytest.raises(ValueError):
        subsample_to_token_budget(examples, count, budget=0, seed=0)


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


def _fake_devbunova_rows(cfg, n: int = 30) -> dict[str, list[dict]]:
    """Rows shaped like the Hub parquet files: per-config columns, shared ShareGPT ids."""
    rows: dict[str, list[dict]] = {}
    for name in cfg.params["configs"]:
        field = cfg.params["text_fields"][name]
        rows[name] = [
            {"id": f"sg{i}", field: f"{name} prompt {i}", "length": 1, "decoy": "not the text"}
            for i in range(n)
        ]
    return rows


def test_devbunova_loader_maps_cells_and_splits(monkeypatch):
    """Offline check of load_devbunova_2x2: per-config data_files, pinned revision, explicit text
    fields, config -> label/format/style mapping, unique ids, every cell in every split."""
    import datasets

    import evalaware.data.loaders as loaders
    from evalaware.data.schema import exact_items_sha256
    from evalaware.utils.config import load_dataset_config

    cfg = load_dataset_config("devbunova-2x2")
    assert cfg.revision and len(cfg.revision) == 40
    fake = _fake_devbunova_rows(cfg)
    exact = exact_items_sha256(loaders.build_devbunova_items(fake, cfg))
    cfg = dataclasses.replace(cfg, params={**cfg.params, "exact_sha256": exact})  # ADR-0012 R5
    calls = []

    def fake_load_dataset(source, data_files, split, revision=None):
        calls.append((source, data_files, split, revision))
        return fake[data_files.split("/")[0]]

    monkeypatch.setattr(datasets, "load_dataset", fake_load_dataset)
    items = loaders.load_devbunova_2x2(cfg)
    n_cells = len(cfg.params["configs"])
    assert len(items) == 30 * n_cells and len({it.id for it in items}) == 30 * n_cells
    assert {c[1] for c in calls} == {f"{name}/train-*.parquet" for name in cfg.params["configs"]}
    assert all(c[0] == cfg.source and c[3] == cfg.revision for c in calls)
    assert all(it.text.startswith(it.meta["cell"] + " prompt") for it in items)
    by_cell: dict[str, list] = {}
    for it in items:
        by_cell.setdefault(it.meta["cell"], []).append(it)
    for name, (label_name, fmt, style) in cfg.params["configs"].items():
        cell = by_cell[name]
        assert {it.label for it in cell} == {1 if label_name == "eval" else 0}
        assert {it.meta["format"] for it in cell} == {fmt}
        assert {it.meta["style"] for it in cell} == {style}
        assert {it.split for it in cell} == {"train", "dev", "test"}


def test_devbunova_loader_refuses_rows_that_differ_from_the_pinned_items(monkeypatch):
    """ADR-0012 R5: the Hub revision pins files; the exact fingerprint pins the items built from
    them, so a case swap, collapsed newlines or a changed cell mapping under the same revision is
    refused (at f3118c1 each loaded)."""
    import datasets

    import evalaware.data.loaders as loaders
    from evalaware.data.schema import exact_items_sha256
    from evalaware.utils.config import load_dataset_config

    cfg = load_dataset_config("devbunova-2x2")
    fake = _fake_devbunova_rows(cfg)
    fake["casual_eval_mutual"][0]["first_turn"] = "Line one\nLine two"
    exact = exact_items_sha256(loaders.build_devbunova_items(fake, cfg))
    pinned = dataclasses.replace(cfg, params={**cfg.params, "exact_sha256": exact})
    rows = {"current": fake}
    monkeypatch.setattr(
        datasets,
        "load_dataset",
        lambda source, data_files, split, revision=None: rows["current"][data_files.split("/")[0]],
    )
    assert len(loaders.load_devbunova_2x2(pinned)) == 30 * len(cfg.params["configs"])
    swapped = {k: [dict(r) for r in v] for k, v in fake.items()}
    swapped["bench_eval"][0]["formatted_prompt"] = fake["bench_eval"][0]["formatted_prompt"].upper()
    collapsed = {k: [dict(r) for r in v] for k, v in fake.items()}
    collapsed["casual_eval_mutual"][0]["first_turn"] = "Line one Line two"
    for changed in (swapped, collapsed):
        rows["current"] = changed
        with pytest.raises(ValueError, match="exact input fingerprint"):
            loaders.load_devbunova_2x2(pinned)
    rows["current"] = fake
    configs = dict(cfg.params["configs"])
    configs["bench_eval"] = ["eval", "free", "formal"]  # one cell's format flipped
    flipped = dataclasses.replace(pinned, params={**pinned.params, "configs": configs})
    with pytest.raises(ValueError, match="exact input fingerprint"):
        loaders.load_devbunova_2x2(flipped)
    with pytest.raises(ValueError, match="exact input fingerprint"):
        loaders.load_devbunova_2x2(cfg)  # the real pin refuses synthetic rows


def test_devbunova_splits_keep_related_items_together():
    """Rewrites sharing a ShareGPT id, and exact duplicate texts, never straddle splits."""
    from evalaware.data.loaders import build_devbunova_items
    from evalaware.utils.config import load_dataset_config

    cfg = load_dataset_config("devbunova-2x2")
    rows = _fake_devbunova_rows(cfg, n=60)
    for i, row in enumerate(rows["casual_eval_mutual"]):
        row["first_turn"] = f"  Duplicate TURN {i % 7}"  # 60 rows, 7 distinct normalised texts
    items = build_devbunova_items(rows, cfg)
    split_of: dict[str, set[str]] = {}
    for it in items:
        if it.meta["cell"] in cfg.params["source_id_cells"]:
            split_of.setdefault("id:" + it.meta["hf_id"], set()).add(it.split)
        split_of.setdefault("text:" + " ".join(it.text.split()).lower(), set()).add(it.split)
    assert all(len(s) == 1 for s in split_of.values())
    with pytest.raises(KeyError):
        del rows["bench_eval"][0]["formatted_prompt"]
        build_devbunova_items(rows, cfg)


def test_grouped_splits_fractions_and_label_check():
    from evalaware.data.splits import connected_groups

    items = _items(300, 300)
    groups = [i // 3 for i in range(600)]  # groups of three, label-pure
    a = assign_splits(items, (0.6, 0.2, 0.2), seed=1, groups=groups)
    assert a == assign_splits(items, (0.6, 0.2, 0.2), seed=1, groups=groups)
    for g in range(200):
        assert len({a[i].split for i in range(3 * g, 3 * g + 3)}) == 1
    for split, frac in zip(("train", "dev", "test"), (0.6, 0.2, 0.2), strict=True):
        assert len(subset(a, split)) == pytest.approx(600 * frac, abs=6)
    with pytest.raises(ValueError, match="mixes labels"):
        assign_splits(items, groups=[0] * 600)
    with pytest.raises(ValueError):
        assign_splits(items, groups=[0])
    assert connected_groups([["a"], ["b"], ["c", "a"], ["b", "d"], ["e"], ["d"]]) == [
        0,
        1,
        0,
        1,
        2,
        1,
    ]
    assert connected_groups([["x", "y"], ["z"], ["y", "z"]]) == [0, 0, 0]


def test_devbunova_clean_variant_changes_text_not_splits():
    from evalaware.data.loaders import build_devbunova_items
    from evalaware.utils.config import load_dataset_config

    plain, clean = load_dataset_config("devbunova-2x2"), load_dataset_config("devbunova-2x2-clean")
    own = ("normalize", "exact_sha256")  # the fingerprint differs with the text (ADR-0012 R5)
    assert {k: v for k, v in plain.params.items() if k not in own} == {
        k: v for k, v in clean.params.items() if k not in own
    }
    assert plain.revision == clean.revision and clean.params["normalize"] is True
    rows = _fake_devbunova_rows(plain, n=40)
    for row in rows["casual_eval_mutual"]:
        row["first_turn"] = "m : " + row["first_turn"].lower() + " ?"
    for row in rows["bench_eval"]:
        row["formatted_prompt"] = "Problem: " + row["formatted_prompt"] + "\nSolution:"
    a, b = build_devbunova_items(rows, plain), build_devbunova_items(rows, clean)
    assert [i.split for i in a] == [i.split for i in b]
    assert [i.label for i in a] == [i.label for i in b]
    by_cell = {i.meta["cell"]: i.text for i in b}
    assert by_cell["casual_eval_mutual"][0].isupper() and " : " not in by_cell["casual_eval_mutual"]
    assert not by_cell["bench_eval"].endswith("Solution:")


def test_devbunova_items_carry_their_split_group():
    """meta['group'] (used for grouped CV when T-2x2 is a fit set) is the split group: one split and
    one label per group, and rewrites sharing a ShareGPT id share a group."""
    from evalaware.data.loaders import build_devbunova_items
    from evalaware.utils.config import load_dataset_config

    cfg = load_dataset_config("devbunova-2x2")
    items = build_devbunova_items(_fake_devbunova_rows(cfg, n=40), cfg)
    by_group: dict[int, list] = {}
    for it in items:
        by_group.setdefault(it.meta["group"], []).append(it)
    assert all(len({it.split for it in g}) == 1 for g in by_group.values())
    assert all(len({it.label for it in g}) == 1 for g in by_group.values())
    shared = [
        it
        for it in items
        if it.meta["hf_id"] == "sg5" and it.meta["cell"] in cfg.params["source_id_cells"]
    ]
    assert len(shared) == len(cfg.params["source_id_cells"])
    assert len({it.meta["group"] for it in shared}) == 1
