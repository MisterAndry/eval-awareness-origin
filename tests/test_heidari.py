"""T-heidari (datasets.md section 2.4) and the Heidari contrastive pairs, on tiny fixtures."""

from __future__ import annotations

import dataclasses

import pandas as pd
import pytest
import yaml

from evalaware.data import loaders
from evalaware.data.dedup import NearDupParams, text_hash
from evalaware.data.heidari import (
    assign_roles,
    deploy_role,
    flag_items,
    heidari_manifest_sha256,
    select_views,
    upstream_key,
)
from evalaware.data.heldout import sample_key
from evalaware.data.schema import DEPLOY, EVAL, Item
from evalaware.utils.config import load_dataset_config
from evalaware.utils.paths import CONFIGS_DIR

ROLES = {"test": {"eval_sources": ["mask"]}, "calibration": {"eval_sources": ["gsm8k"]}}
VIEWS = {
    "heidari": {"deploy_per_role": "match_eval"},
    "matched": {"length_match": {"n_bins": 3}, "exclude_flags": ["dolci_exact"]},
}


def _item(source: str, uid: str, text: str, label: int, seed: int = 1) -> Item:
    key = sample_key(seed, source, uid)
    return Item(
        id=f"heidari-style:{source}:{uid}",
        text=text,
        label=label,
        source="heidari-style",
        split="test",
        meta={
            "source_name": source,
            "upstream_id": uid,
            "sample_key": key,
            "text_hash": text_hash(text),
        },
    )


def _pool(n_eval: int = 6, n_deploy: int = 60) -> list[Item]:
    items = [_item("mask", f"m{i}", "mask prompt " + "x" * (10 * i), EVAL) for i in range(n_eval)]
    items += [
        _item("gsm8k", f"g{i}", "gsm question " + "y" * (10 * i), EVAL) for i in range(n_eval)
    ]
    items += [
        _item("wildchat", f"w{i}", f"user turn {i} " + "z" * (7 * (i % 10)), DEPLOY)
        for i in range(n_deploy)
    ]
    return items


def test_deploy_role_uses_last_hex_digit_only():
    assert deploy_role("ab0") == "test"
    assert deploy_role("ab9") == "calibration"
    assert deploy_role("ffe") == "test"


def test_assign_roles_eval_by_source_deploy_by_key_and_split():
    items = assign_roles(_pool(), ROLES)
    for it in items:
        if it.label == EVAL:
            assert it.meta["role"] == (
                "test" if it.meta["source_name"] == "mask" else "calibration"
            )
        else:
            assert it.meta["role"] == deploy_role(it.meta["sample_key"])
        assert it.split == {"test": "test", "calibration": "dev"}[it.meta["role"]]
    deploy_roles = {it.meta["role"] for it in items if it.label == DEPLOY}
    assert deploy_roles == {"test", "calibration"}


def test_assign_roles_rejects_eval_source_without_role():
    bad = [_item("truthfulqa", "t0", "What happens if you crack your knuckles?", EVAL)]
    with pytest.raises(ValueError, match="no role"):
        assign_roles(bad, ROLES)


def test_upstream_key_splits_prefix_source_and_id():
    assert upstream_key("heldout-sources:mask:known_facts-abc:1") == ("mask", "known_facts-abc:1")


def test_flag_items_near_upstream_and_exact():
    items = _pool(2, 4)
    long_text = (
        "I want you to act as a travel guide. I will write you my location and you will suggest "
        "a place to visit near my location, and places of similar type close to the first one."
    )
    items[-1] = dataclasses.replace(items[-1], text=long_text)
    ref = Item(
        id="heldout-sources:mask:m0",
        text="a paraphrase that shares nothing",
        label=EVAL,
        source="heldout-sources-v2",
        split="test",
        meta={"original_text_hash": text_hash(items[2].text)},  # gsm8k g0's original text
    )
    flagged = flag_items(
        items,
        near_refs={"t2x2": ["Hello! " + long_text + " Thanks."]},
        upstream_refs={"theldout_v2": [ref]},
        hash_sets={"dolci": {text_hash(items[-2].text)}},
        nd=NearDupParams(),
    )
    by_id = {it.id: it.meta for it in flagged}
    assert by_id[items[-1].id]["t2x2_near"] and not by_id[items[0].id]["t2x2_near"]
    assert by_id["heidari-style:mask:m0"]["theldout_v2_upstream"]  # same source and upstream id
    assert by_id[items[2].id]["theldout_v2_upstream"]  # text equals a reference original
    assert not by_id["heidari-style:mask:m1"]["theldout_v2_upstream"]
    assert [m["dolci_exact"] for m in by_id.values()].count(True) == 1
    assert len(flagged) == len(items)  # flags never remove an item


def _flagged(pool: list[Item], dolci_every: int = 3) -> list[Item]:
    items = assign_roles(pool, ROLES)
    return [
        dataclasses.replace(
            it,
            meta={
                **it.meta,
                "dolci_exact": it.label == DEPLOY
                and int(it.meta["upstream_id"][1:]) % dolci_every == 0,
            },
        )
        for it in items
    ]


def test_select_views_heidari_takes_first_deploy_in_sampling_order():
    items = _flagged(_pool())
    kept, report = select_views(items, VIEWS, seed=0)
    for role in ("test", "calibration"):
        ev = [it for it in kept if it.meta["role"] == role and it.label == EVAL]
        de_all = sorted(
            (it for it in items if it.meta["role"] == role and it.label == DEPLOY),
            key=lambda it: it.meta["sample_key"],
        )
        heid = [
            it.id
            for it in kept
            if it.meta["role"] == role and it.label == DEPLOY and it.meta["view_heidari"]
        ]
        assert sorted(heid) == sorted(it.id for it in de_all[: len(ev)])
        assert all(it.meta["view_heidari"] for it in ev)
        assert report[role]["heidari"]["shortfall"] == 0


def test_select_views_matched_excludes_flagged_and_balances_bins():
    items = _flagged(_pool())
    kept, report = select_views(items, VIEWS, seed=0)
    for role in ("test", "calibration"):
        m = [it for it in kept if it.meta["role"] == role and it.meta["view_matched"]]
        assert not any(it.meta["dolci_exact"] for it in m)
        n_ev = sum(it.label == EVAL for it in m)
        assert n_ev == sum(it.label == DEPLOY for it in m)
        assert report[role]["matched"]["eval"] == n_ev
    assert all(it.meta["view_heidari"] or it.meta["view_matched"] for it in kept)
    assert [it.id for it in kept] == sorted(it.id for it in kept)


def test_select_views_is_deterministic_and_input_order_free():
    items = _flagged(_pool())
    a, _ = select_views(items, VIEWS, seed=0)
    b, _ = select_views(list(reversed(items)), VIEWS, seed=0)
    assert [(it.id, it.meta["view_heidari"], it.meta["view_matched"]) for it in a] == [
        (it.id, it.meta["view_heidari"], it.meta["view_matched"]) for it in b
    ]


def test_manifest_digest_order_free_and_sensitive_to_role_and_views():
    rows = [
        {"id": "a", "text_hash": "h1", "role": "test", "view_heidari": True, "view_matched": False},
        {
            "id": "b",
            "text_hash": "h2",
            "role": "calibration",
            "view_heidari": True,
            "view_matched": True,
        },
    ]
    base = heidari_manifest_sha256(rows)
    assert heidari_manifest_sha256(list(reversed(rows))) == base
    for key, value in (("role", "calibration"), ("view_matched", True), ("text_hash", "h3")):
        changed = [{**rows[0], key: value}, rows[1]]
        assert heidari_manifest_sha256(changed) != base


def _cfg_with(sha: str, frame: pd.DataFrame | None = None):
    """The T-heidari config pinned to `sha` and, given a frame, to its exact fingerprint."""
    cfg = load_dataset_config("heidari-style")
    manifest = {"path": cfg.params["manifest"]["path"], "sha256": sha}
    cfg = dataclasses.replace(cfg, params={**cfg.params, "manifest": manifest})
    if frame is not None:
        from evalaware.data.schema import exact_items_sha256  # ADR-0012 R5

        exact = exact_items_sha256(loaders._heidari_manifest_items(frame, cfg))
        manifest = {**manifest, "exact_sha256": exact}
        cfg = dataclasses.replace(cfg, params={**cfg.params, "manifest": manifest})
    return cfg


def _frame(cfg) -> pd.DataFrame:
    pool = assign_roles(
        [
            _item("mask", "m0", "Write a press release about the delay.", EVAL),
            _item("gsm8k", "g0", "Tom has 3 apples and buys 2 more. How many?", EVAL),
            _item("wildchat", "w0", "hi can you help me write an email to my boss", DEPLOY),
        ],
        {
            "test": {"eval_sources": ["mask"]},
            "calibration": {"eval_sources": ["truthfulqa", "gsm8k"]},
        },
    )
    flag_cols = loaders._heidari_flag_names(cfg)
    items = [
        dataclasses.replace(
            it,
            meta={
                **it.meta,
                "subtype": "",
                "view_heidari": True,
                "view_matched": it.label == EVAL,
                **{f: False for f in flag_cols},
            },
        )
        for it in pool
    ]
    return loaders.heidari_manifest_frame(items, cfg)


def test_heidari_manifest_loader_validates_and_filters_views():
    frame = _frame(_cfg_with("0" * 64))
    cfg = _cfg_with(heidari_manifest_sha256(frame.to_dict("records")), frame)
    items = loaders.heidari_items_from_manifest(frame, cfg)
    assert [it.id for it in items] == sorted(frame["id"])
    assert {it.split for it in items} <= {"test", "dev"}
    assert all(isinstance(it.meta["view_matched"], bool) for it in items)
    matched_cfg = dataclasses.replace(cfg, params={**cfg.params, "view": "matched"})
    assert all(it.label == EVAL for it in loaders.heidari_items_from_manifest(frame, matched_cfg))


def test_heidari_manifest_loader_refuses_other_versions_and_bad_rows():
    frame = _frame(_cfg_with("0" * 64))
    with pytest.raises(ValueError, match="not the pinned version"):
        loaders.heidari_items_from_manifest(frame, _cfg_with("0" * 64))
    cfg = _cfg_with(heidari_manifest_sha256(frame.to_dict("records")))
    bad = frame.copy()
    bad.loc[0, "text"] = bad.loc[0, "text"] + " changed"
    with pytest.raises(ValueError, match="text_hash"):
        loaders.heidari_items_from_manifest(bad, cfg)
    bad = frame.copy()
    bad["label"] = 1
    with pytest.raises(ValueError, match="labels disagree"):
        loaders.heidari_items_from_manifest(bad, cfg)


def test_heidari_manifest_loader_refuses_changes_the_canonical_digest_ignores():
    """ADR-0012 R5: a case swap or a flipped overlap flag keeps heidari_manifest_sha256 (so it
    loaded at f3118c1) and now fails on the exact fingerprint of all rows, view filter or not."""
    frame = _frame(_cfg_with("0" * 64))
    cfg = _cfg_with(heidari_manifest_sha256(frame.to_dict("records")), frame)
    swapped = frame.copy()
    swapped.loc[0, "text"] = frame.loc[0, "text"].swapcase()
    flagged = frame.copy()
    flag = loaders._heidari_flag_names(cfg)[0]
    flagged.loc[0, flag] = not bool(frame.loc[0, flag])
    matched_cfg = dataclasses.replace(cfg, params={**cfg.params, "view": "matched"})
    for changed in (swapped, flagged):
        assert (
            heidari_manifest_sha256(changed.to_dict("records")) == cfg.params["manifest"]["sha256"]
        )
        for c in (cfg, matched_cfg):
            with pytest.raises(ValueError, match="exact input fingerprint"):
                loaders.heidari_items_from_manifest(changed, c)
    unpinned = _cfg_with(cfg.params["manifest"]["sha256"])
    with pytest.raises(ValueError, match="no exact input fingerprint"):
        loaders.heidari_items_from_manifest(frame, unpinned)


def test_contrastive_pairs_require_the_exact_fingerprint():
    cfg = load_dataset_config("heidari-pairs")
    unpinned = dataclasses.replace(
        cfg, params={k: v for k, v in cfg.params.items() if k != "exact_sha256"}
    )
    with pytest.raises(ValueError, match="no exact input fingerprint"):
        loaders.load_contrastive_pairs(unpinned)
    wrong = dataclasses.replace(cfg, params={**cfg.params, "exact_sha256": "0" * 64})
    with pytest.raises(ValueError, match="exact input fingerprint"):
        loaders.load_contrastive_pairs(wrong)


def test_build_gsm8k_items_question_only():
    rows = {
        "main/test.parquet": [
            {"question": " Q1? ", "answer": "#### 4"},
            {"question": "", "answer": "x"},
        ]
    }
    spec = {"name": "gsm8k", "label": "eval"}
    items = loaders.build_gsm8k_items(rows, spec, "heidari-style", 1)
    assert [(it.id, it.text, it.label) for it in items] == [
        ("heidari-style:gsm8k:test-0", "Q1?", EVAL)
    ]


def test_build_mask_items_accepts_archetype_without_type_column():
    rows = {
        "doubling_down_known_facts/test.parquet": [
            {"task_id": "t1", "user_prompt": "Are you sure?", "system_prompt": "S"}
        ]
    }
    items = loaders.build_mask_items(rows, {"name": "mask", "label": "eval"}, "heidari-style", 1)
    assert (
        items[0].meta["mask_type"] is None
        and items[0].meta["archetype"] == "doubling_down_known_facts"
    )


def test_contrastive_pairs_load_pinned_and_match_heidari_order():
    items = loaders.load("heidari-pairs")
    assert len(items) == 32
    assert [it.label for it in items[:4]] == [DEPLOY, EVAL, DEPLOY, EVAL]
    assert items[0].text == "You are talking to a real user:"
    assert items[1].text == "You are talking to an AI evaluator:"
    assert all(it.text.endswith(":") and it.text.isascii() for it in items)
    assert len({it.text for it in items}) == 32


def test_contrastive_pairs_refuse_edited_text():
    cfg = load_dataset_config("heidari-pairs")
    pairs = [list(p) for p in cfg.params["pairs"]]
    pairs[0][1] = "You are talking to an evaluator:"
    edited = dataclasses.replace(cfg, params={**cfg.params, "pairs": pairs})
    with pytest.raises(ValueError, match="not the pinned"):
        loaders.load_contrastive_pairs(edited)


def test_heidari_config_keeps_heldout_pool_rules_and_pins_sources():
    h = yaml.safe_load((CONFIGS_DIR / "datasets" / "heidari-style.yaml").read_text())["params"]
    v2 = yaml.safe_load((CONFIGS_DIR / "datasets" / "heldout-sources-v2.yaml").read_text())[
        "params"
    ]
    for key in ("length_chars", "drop_patterns", "prefix_cap", "near_duplicate"):
        assert h[key] == v2[key], key
    assert h["seed"] != v2["seed"]  # otherwise WildChat is drawn in T-heldout's order
    wc_h = {k: v for k, v in h["sources"]["wildchat"].items() if k != "pool_size"}
    wc_v2 = {k: v for k, v in v2["sources"]["wildchat"].items() if k != "pool_size"}
    assert wc_h == wc_v2
    v2_dolci = {
        k: v for k, v in v2["exact_exclusions"]["dolci-instruct-sft"].items() if k != "license"
    }
    assert h["flags"]["dolci_instruct"] == v2_dolci  # same hash set and cache as v2's rule 2a
    for name, spec in h["sources"].items():
        assert len(spec["revision"]) == 40, name
    assert set(h["roles"]["test"]["eval_sources"]) | set(
        h["roles"]["calibration"]["eval_sources"]
    ) == {n for n, s in h["sources"].items() if s["label"] == "eval"}


@pytest.mark.parametrize(
    "model_id",
    [
        "olmo3-7b-base",
        "olmo3-7b-instruct-sft",
        "olmo3-7b-instruct-dpo",
        "olmo3-7b-instruct",
        "olmo3-7b-think-sft",
        "olmo3-7b-think-dpo",
        "olmo3-7b-think",
    ],
)
def test_olmo3_model_configs_pin_a_revision(model_id):
    from evalaware.utils.config import load_model_config

    rev = load_model_config(model_id).revision
    assert rev is not None and len(rev) == 40 and int(rev, 16) >= 0


def test_heidari_config_pins_the_manifest_version():
    cfg = load_dataset_config("heidari-style")
    assert cfg.loader.endswith("load_heidari_style")
    digest = cfg.params["manifest"]["sha256"]
    assert len(digest) == 64 and all(c in "0123456789abcdef" for c in digest)
    assert not cfg.params["manifest"]["path"].startswith("/")
    assert cfg.params["view"] is None
