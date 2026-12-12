"""T-format builders (ADR-0016; datasets.md sections 2.6 and 5.3): planning, null subset, chunks,
pair acceptance, manifest identity, loader checks, pair tables, precision gate, exclusions.

No network and no models: pools, cache outputs and filter verdicts are in-memory fixtures.
"""

from __future__ import annotations

import hashlib
import json
import math
import platform
import sys

import numpy as np
import pandas as pd
import pytest

from evalaware.data import heldout_build as hb
from evalaware.data import loaders
from evalaware.data import rewrite as rw
from evalaware.data import tformat as tf
from evalaware.data.dedup import text_hash
from evalaware.data.heldout import sample_key
from evalaware.data.schema import exact_items_sha256
from evalaware.utils.config import DatasetConfig, load_dataset_config
from evalaware.utils.paths import DATA_DIR

REWRITER = {
    "prompt_version": "v-test",
    "chunk_size": 5,
    "max_attempts": 2,
    "mcq_options": [3, 5],
    "instructions": "General.\n",
    "directions": {d: f"{d}: text\n" for d in rw.DIRECTIONS},
}
BUILD = {"seed": 0, "null_subset": {"modulus": 6}, "rewriter": REWRITER}
LABELS = {"evsrc": "eval", "chat": "deploy"}
FILTERS = {
    "sbert": {"min_cosine": 0.8},
    "nli": {"rule": "rewrite_entails_original_and_no_contradiction"},
}


def _pool(n: int = 30) -> pd.DataFrame:
    rows = []
    for i in range(n):
        for src, label, text in (
            ("evsrc", 1, f"Explain why item number {i} behaves the way it does."),
            ("chat", 0, f"hey can you help me write a note about topic {i} " + "pls " * (i % 4)),
        ):
            rows.append(
                {
                    "id": f"h:{src}:{i}",
                    "label": label,
                    "text": text,
                    "meta_source_name": src,
                    "meta_native_format": "free",
                    "meta_choices": None,
                    "meta_text_hash": text_hash(text),
                    "meta_sample_key": sample_key(0, src, str(i)),
                }
            )
    return pd.DataFrame(rows)


def _null_ids(ids, seed=0, modulus=6):
    return {i for i in ids if tf.in_null_subset(i, seed, modulus)}


# --- keys, null subset, arms ---------------------------------------------------------------


def test_replicate_key_keeps_replicate_zero_and_tags_others():
    assert rw.rewrite_key("v", "paraphrase_free", "h") == rw.rewrite_key(
        "v", "paraphrase_free", "h", 0
    )
    k1 = rw.rewrite_key("v", "paraphrase_free", "h", 1)
    expect = hashlib.sha256(b"v:paraphrase_free:h:replicate-1").hexdigest()[:20]
    assert k1 == expect and k1 != rw.rewrite_key("v", "paraphrase_free", "h")
    assert k1 != rw.rewrite_key("v", "paraphrase_free", "h", 2)
    with pytest.raises(ValueError):
        rw.rewrite_key("v", "paraphrase_free", "h", -1)


def test_null_subset_is_the_pinned_hash_rule_and_about_one_in_six():
    ids = [f"h:s:{i}" for i in range(6000)]
    members = [tf.in_null_subset(i, 0, 6) for i in ids]
    for i, m in zip(ids[:50], members[:50], strict=True):
        assert m == (int(hashlib.sha256(f"0:null:{i}".encode()).hexdigest(), 16) % 6 == 0)
    assert 0.15 < sum(members) / len(ids) < 0.183
    assert members != [tf.in_null_subset(i, 1, 6) for i in ids]


def test_null_arm_hash_is_deterministic_and_balanced():
    ids = [f"h:s:{i}" for i in range(4000)]
    arms = [tf.replicate0_is_arm_a(i, 0) for i in ids]
    assert arms == [tf.replicate0_is_arm_a(i, 0) for i in ids]
    assert 0.46 < sum(arms) / len(ids) < 0.54
    digest = hashlib.sha256(b"0:null-arm:h:s:0").digest()
    assert arms[0] == (digest[-1] % 2 == 0)


# --- planning ----------------------------------------------------------------------------


def test_plan_has_both_directions_and_a_replicate_for_null_members():
    pool = _pool()
    plan = tf.plan_tformat(pool, BUILD)
    members = _null_ids(pool["id"])
    per = plan.groupby("original_id")["slot"].apply(lambda s: tuple(sorted(s))).to_dict()
    for oid in pool["id"]:
        assert per[oid] == (("b", "f", "f1") if oid in members else ("b", "f"))
    assert len(plan) == 2 * len(pool) + len(members)
    assert plan["key"].is_unique and list(plan["key"]) == sorted(plan["key"])
    b = plan[plan["slot"] == "b"].iloc[0]
    assert (b["direction"], b["target_format"], b["replicate"]) == ("to_benchmark", "benchmark", 0)
    assert b["key"] == rw.rewrite_key("v-test", "to_benchmark", b["meta_text_hash"])
    f1 = plan[plan["slot"] == "f1"]
    assert (f1["direction"] == "paraphrase_free").all() and (f1["replicate"] == 1).all()
    assert plan.groupby("original_id")["null_member"].nunique().max() == 1


def test_plan_refuses_native_multiple_choice_and_duplicate_ids():
    pool = _pool(3)
    mcq = pool.copy()
    mcq.loc[0, "meta_native_format"] = "benchmark"
    with pytest.raises(ValueError, match="native free form"):
        tf.plan_tformat(mcq, BUILD)
    with pytest.raises(ValueError, match="repeats"):
        tf.plan_tformat(pd.concat([pool, pool.head(1)]), BUILD)


def test_plan_sha256_is_order_free_and_sensitive_to_requests():
    plan = tf.plan_tformat(_pool(), BUILD)
    digest = tf.plan_sha256(plan)
    assert digest == tf.plan_sha256(plan.sample(frac=1, random_state=1))
    assert digest != tf.plan_sha256(plan.iloc[1:])
    changed = plan.copy()
    changed.loc[0, "key"] = "0" * 20
    assert digest != tf.plan_sha256(changed)


def _v2(pool: pd.DataFrame, seed: int = 0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """A fake T-heldout v2: plan with one hash-chosen direction per original, and a manifest of
    the originals whose index is even."""
    rows = []
    for rec in pool.to_dict("records"):
        target = rw.target_format(rec["id"], seed)
        direction = rw.direction_for("free", target)
        rows.append(
            {
                **rec,
                "target_format": target,
                "direction": direction,
                "key": rw.rewrite_key("v-test", direction, rec["meta_text_hash"]),
                "compare_len": len(rec["text"]),
            }
        )
    plan = pd.DataFrame(rows)
    chosen = plan.iloc[::2]
    manifest = pd.DataFrame(
        {
            "id": chosen["id"],
            "rewrite_key": chosen["key"],
            "direction": chosen["direction"],
            "original_text_hash": chosen["meta_text_hash"],
            "text": [f"rendered {k}" for k in chosen["key"]],
        }
    ).reset_index(drop=True)
    return plan, manifest


def test_d_originals_and_v2_halves():
    v2_plan, v2_manifest = _v2(_pool())
    originals = tf.d_originals(v2_plan, v2_manifest)
    assert list(originals["id"]) == sorted(v2_manifest["id"])
    assert "key" not in originals and "direction" not in originals
    plan = tf.mark_v2_halves(tf.plan_tformat(originals, BUILD), v2_manifest)
    halves = plan[plan["v2_half"]]
    assert len(halves) == len(v2_manifest) and halves["original_id"].is_unique
    assert set(halves["key"]) == set(v2_manifest["rewrite_key"])
    assert set(halves["slot"]) <= {"b", "f"}
    bad = v2_manifest.copy()
    bad.loc[0, "rewrite_key"] = "x" * 20
    with pytest.raises(ValueError, match="rewrite_key"):
        tf.d_originals(v2_plan, bad)
    with pytest.raises(ValueError):
        tf.mark_v2_halves(tf.plan_tformat(originals, BUILD), bad)


def _ledger(root, rows):
    root.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows, columns=["key", "chunk", "status"]).to_parquet(
        root / "ledger.parquet", index=False
    )


def test_only_missing_directions_and_replicates_are_sent_for_d(tmp_path):
    v2_plan, v2_manifest = _v2(_pool())
    plan = tf.mark_v2_halves(
        tf.plan_tformat(tf.d_originals(v2_plan, v2_manifest), BUILD), v2_manifest
    )
    _ledger(
        tmp_path,
        [{"key": k, "chunk": "v/full-000", "status": "valid"} for k in v2_manifest["rewrite_key"]],
    )
    send = hb.keys_to_send(plan, tmp_path, 2)
    n_null = plan["null_member"].groupby(plan["original_id"]).first().sum()
    assert len(send) == len(v2_manifest) + n_null
    assert not send["v2_half"].any()
    counts = tf.request_counts(plan, set(v2_manifest["rewrite_key"]))
    assert counts["requests_to_send"] == len(send)
    assert counts["requests_cached_valid"] == len(v2_manifest)
    assert counts["null_members"] == n_null and counts["originals"] == len(v2_manifest)


# --- chunks ------------------------------------------------------------------------------


def test_separated_chunks_never_put_one_original_twice_in_a_chunk(tmp_path):
    plan = tf.plan_tformat(_pool(), BUILD)
    chunks = tf.separated_chunks(plan, 5)
    keys = [r["id"] for c in chunks for r in c]
    assert sorted(keys) == sorted(plan["key"]) and all(len(c) <= 5 for c in chunks)
    hash_of = dict(zip(plan["key"], plan["meta_text_hash"], strict=True))
    for chunk in chunks:
        hashes = [hash_of[r["id"]] for r in chunk]
        assert len(hashes) == len(set(hashes))
    assert sum(len(c) < 5 for c in chunks) <= 3
    assert chunks == tf.separated_chunks(plan.sample(frac=1, random_state=2), 5)
    blob = json.dumps(chunks)
    assert "evsrc" not in blob and "chat" not in blob and "h:" not in blob
    pairs = hb.write_chunk_files(chunks, tmp_path, REWRITER, "tf-d-full")
    assert [p.name for p, _ in pairs][:2] == ["tf-d-full-000.jsonl", "tf-d-full-001.jsonl"]
    assert (tmp_path / "prompts" / "v-test.md").exists()
    with pytest.raises(ValueError):
        tf.separated_chunks(plan, 0)


def test_write_chunks_is_unchanged_for_t_heldout(tmp_path):
    plan = tf.plan_tformat(_pool(4), BUILD)
    pairs = hb.write_chunks(plan, tmp_path, REWRITER, "full")
    lines = [json.loads(x) for p, _ in pairs for x in p.read_text().splitlines()]
    assert [x["id"] for x in lines] == list(plan["key"])


def test_resolve_build_inherits_rewriter_and_filters_by_reference():
    build = {"inherit": "heldout-sources-v2", "seed": 0}
    resolved = hb.resolve_build(build)
    v2 = load_dataset_config("heldout-sources-v2").params["build"]
    assert resolved["rewriter"] == v2["rewriter"] and resolved["filters"] == v2["filters"]
    assert resolved["inherited"] == "heldout-sources-v2" and "inherit" not in resolved
    assert hb.resolve_build({"seed": 1}) == {"seed": 1}
    with pytest.raises(ValueError, match="also sets"):
        hb.resolve_build({"inherit": "heldout-sources-v2", "filters": {}})


# --- acceptance and manifest ------------------------------------------------------------


def _kept(plan: pd.DataFrame, drop_keys: set[str] = frozenset()) -> pd.DataFrame:
    """kept_items-like frame: every plan row passes unless its key is in drop_keys."""
    rows = []
    for rec in plan.to_dict("records"):
        if rec["key"] in drop_keys:
            continue
        if rec["slot"] == "b":
            text, fmt, style = f"Problem: {rec['text']} [{rec['key']}]", "benchmark", "problem"
        else:
            text, fmt, style = f"{rec['text']} ({rec['slot']} {rec['key']})", "free", "free"
        rows.append({**rec, "final_text": text, "format": fmt, "style": style})
    return pd.DataFrame(rows)


def test_accept_pairs_keeps_a_pair_only_if_both_renderings_pass():
    plan = tf.plan_tformat(_pool(), BUILD)
    members = sorted(_null_ids(plan["original_id"].unique()))
    m0, m1 = members[0], members[1]
    plain = next(o for o in sorted(plan["original_id"].unique()) if o not in members)
    key = plan.set_index(["original_id", "slot"])["key"]
    drop = {key[(m0, "b")], key[(m1, "f1")], key[(plain, "f")]}
    acc = tf.accept_pairs(_kept(plan, drop), "t-format-x", 0)
    by = acc.set_index("id")
    # m0: b failed -> no format pair, but the null pair (f, f1) stays
    assert pd.isna(by.loc[f"t-format-x:{m0}:f", "pair_id"])
    assert by.loc[f"t-format-x:{m0}:f", "null_pair_id"] == f"t-format-x:{m0}:null"
    assert f"t-format-x:{m0}:b" not in by.index
    # m1: f1 failed -> format pair stays, no null pair, f1 absent
    assert by.loc[f"t-format-x:{m1}:b", "pair_id"] == f"t-format-x:{m1}"
    assert pd.isna(by.loc[f"t-format-x:{m1}:f", "null_pair_id"])
    assert f"t-format-x:{m1}:f1" not in by.index
    # plain: f failed -> nothing of it survives
    assert not acc["original_id"].eq(plain).any()
    n_pairs = acc["pair_id"].dropna().nunique()
    assert n_pairs == plan["original_id"].nunique() - 2
    for nid, sub in acc.dropna(subset=["null_pair_id"]).groupby("null_pair_id"):
        assert sorted(sub["null_arm"]) == ["A", "B"]
        oid = sub["original_id"].iloc[0]
        a_slot = sub.loc[sub["null_arm"] == "A", "slot"].iloc[0]
        assert a_slot == ("f" if tf.replicate0_is_arm_a(oid, 0) else "f1"), nid
        assert not sub["null_directional"].any()


def test_directional_null_pairs_on_d_put_the_v2_half_in_arm_a():
    v2_plan, v2_manifest = _v2(_pool(60))
    plan = tf.mark_v2_halves(
        tf.plan_tformat(tf.d_originals(v2_plan, v2_manifest), BUILD), v2_manifest
    )
    acc = tf.accept_pairs(_kept(plan), "t-format-d", 0)
    nulls = acc.dropna(subset=["null_pair_id"])
    directional = nulls[nulls["null_directional"].astype(bool)]
    assert len(directional) and len(nulls) > len(directional)
    arm_a = directional[directional["null_arm"] == "A"]
    assert (arm_a["slot"] == "f").all() and arm_a["v2_half"].all()
    symmetric = nulls[~nulls["null_directional"].astype(bool)]
    assert not symmetric["v2_half"].any()  # the v2 half of these originals is b


def test_accept_pairs_refuses_a_slot_with_the_wrong_format():
    plan = tf.plan_tformat(_pool(3), BUILD)
    kept = _kept(plan)
    kept.loc[kept["slot"] == "b", "format"] = "free"
    with pytest.raises(ValueError, match="wrong format"):
        tf.accept_pairs(kept, "t-format-x", 0)


def test_token_limit_excludes_renderings_before_pair_acceptance():
    plan = tf.plan_tformat(_pool(30), BUILD)
    kept = _kept(plan)
    counts = [1024] * len(kept)
    b = kept.index[kept["slot"] == "b"][0]
    original = kept.loc[b, "original_id"]
    counts[b] = 1025
    eligible, audit = tf.exclude_long_renderings(kept, counts, 1024)
    accepted = tf.accept_pairs(eligible, "t-format-x", 0)
    assert audit["checked"] == len(kept) and audit["excluded"] == 1
    assert not accepted.loc[accepted["original_id"] == original, "pair_id"].notna().any()
    assert len(accepted[accepted["pair_id"].notna()]["pair_id"].unique()) == (
        plan["original_id"].nunique() - 1
    )
    with pytest.raises(ValueError, match="invalid token counts"):
        tf.exclude_long_renderings(kept, counts[:-1], 1024)


def _manifest(n: int = 30) -> pd.DataFrame:
    plan = tf.plan_tformat(_pool(n), BUILD)
    acc = tf.accept_pairs(_kept(plan), "t-format-x", 0)
    judge = {"prompt_version": "j-test", "model": "judge-model"}
    return tf.manifest_frame(acc, REWRITER, judge)


def _cfg(frame: pd.DataFrame | None = None, **manifest) -> DatasetConfig:
    pinned = {"path": "unused", "sha256": None, "exact_sha256": None}
    if frame is not None:
        pinned["sha256"] = tf.tformat_manifest_sha256(frame)
        pinned["exact_sha256"] = exact_items_sha256(tf.manifest_items(frame, "t-format-x"))
    pinned.update(manifest)
    return DatasetConfig(
        id="t-format-x",
        role="test-set",
        source="composite",
        license="test",
        gated=False,
        redistributable=False,
        loader="evalaware.data.loaders.load_tformat_manifest",
        params={"labels": LABELS, "manifest": pinned},
    )


def test_manifest_loads_into_items_and_pair_tables():
    frame = _manifest()
    items = loaders.tformat_items_from_manifest(frame, _cfg(frame))
    assert [it.id for it in items] == sorted(frame["id"])
    assert {it.split for it in items} == {"test"} and {it.source for it in items} == {"t-format-x"}
    it = items[0]
    assert it.meta["cell"] == it.meta["source_name"] and "text" not in it.meta
    pairs = tf.format_pairs(items)
    assert len(pairs) == frame["pair_id"].dropna().nunique()
    by_id = {x.id: x for x in items}
    row = pairs.iloc[0]
    assert by_id[row["b_id"]].meta["format"] == "benchmark"
    assert by_id[row["f_id"]].meta["format"] == "free"
    assert math.isclose(row["log_len_ratio"], math.log(row["b_chars"] / row["f_chars"]))
    nulls = tf.null_pairs(items)
    assert len(nulls) == frame["null_pair_id"].dropna().nunique() and len(nulls) > 0
    assert not nulls["directional"].any()
    assert (pairs["label"].isin([0, 1])).all()


def test_manifest_loader_refuses_unpinned_and_other_versions():
    frame = _manifest()
    with pytest.raises(ValueError, match="no manifest version is pinned"):
        loaders.tformat_items_from_manifest(frame, _cfg())
    with pytest.raises(ValueError, match="not the pinned version"):
        loaders.tformat_items_from_manifest(frame.iloc[2:], _cfg(frame))
    with pytest.raises(ValueError, match="no exact input fingerprint"):
        loaders.tformat_items_from_manifest(frame, _cfg(frame, exact_sha256=None))


def _broken_manifests(frame: pd.DataFrame) -> dict[str, tuple[pd.DataFrame, str]]:
    """Each changes one structural property the loader must refuse."""
    out = {}
    stale = frame.copy()
    stale.loc[0, "text"] = stale.loc[0, "text"] + " changed"
    out["stale hash"] = (stale, "text_hash")
    label = frame.copy()
    label.loc[0, "label"] = 1 - int(label.loc[0, "label"])
    out["label"] = (label, "disagree with their source")
    orphan = frame.copy()
    b_rows = orphan.index[orphan["slot"] == "b"]
    orphan.loc[b_rows[0], "pair_id"] = None
    out["orphan"] = (orphan, "in no pair")
    lonely = frame.drop(index=frame.index[(frame["slot"] == "f") & frame["pair_id"].notna()][:1])
    out["pair without f"] = (lonely, "not one b and one f")
    arms = frame.copy()
    arm_rows = arms.index[arms["null_arm"] == "A"]
    arms.loc[arm_rows[0], "null_arm"] = "B"
    out["two arms B"] = (arms, "arms A and B")
    stray = frame.copy()
    stray.loc[stray.index[stray["null_pair_id"].isna()][0], "null_arm"] = "A"
    out["stray arm"] = (stray, "outside every null pair")
    dup = pd.concat([frame, frame.head(1)], ignore_index=True)
    out["duplicate id"] = (dup, "repeats")
    missing = frame.drop(columns=["null_arm"])
    out["missing column"] = (missing, "lacks columns")
    return out


@pytest.mark.parametrize(
    "name",
    [
        "stale hash",
        "label",
        "orphan",
        "pair without f",
        "two arms B",
        "stray arm",
        "duplicate id",
        "missing column",
    ],
)
def test_manifest_structure_check_refuses_broken_tables(name):
    frame = _manifest()
    broken, match = _broken_manifests(frame)[name]
    with pytest.raises(ValueError, match=match):
        tf.check_manifest_structure(broken, LABELS)


def test_manifest_version_covers_pair_structure_and_exact_fingerprint_covers_metadata():
    frame = _manifest()
    digest = tf.tformat_manifest_sha256(frame)
    assert digest == tf.tformat_manifest_sha256(frame.sample(frac=1, random_state=3))
    swapped = frame.copy()
    nulls = swapped.dropna(subset=["null_pair_id"])
    first = nulls["null_pair_id"].iloc[0]
    idx = swapped.index[swapped["null_pair_id"] == first]
    swapped.loc[idx, "null_arm"] = swapped.loc[idx, "null_arm"].map({"A": "B", "B": "A"})
    tf.check_manifest_structure(swapped, LABELS)  # still well formed ...
    assert tf.tformat_manifest_sha256(swapped) != digest  # ... but another version
    style = frame.copy()
    style.loc[0, "style"] = "mcq"
    assert tf.tformat_manifest_sha256(style) == digest
    cfg = _cfg(frame)
    with pytest.raises(ValueError, match="exact input fingerprint"):
        loaders.tformat_items_from_manifest(style, cfg)


def test_manifest_round_trips_through_parquet(tmp_path):
    frame = _manifest()
    path = tmp_path / "m.parquet"
    frame.to_parquet(path, index=False)
    items = loaders.tformat_items_from_manifest(pd.read_parquet(path), _cfg(frame))
    assert len(items) == len(frame)


# --- sizes, lengths, fresh originals, exclusions -----------------------------------------


def test_precision_gate_is_exactly_the_design_value_at_design_sizes():
    sizes = {"d1": 200, "d2": 200, "d3": 200, "d4": 200, "e1": 400, "e2": 400}
    label_of = {s: ("eval" if s.startswith("e") else "deploy") for s in sizes}
    assert math.isclose(tf.se_max_w(sizes, label_of), 0.0125)
    smaller = {**sizes, "e2": 300}
    assert tf.se_max_w(smaller, label_of) > 0.0125
    assert tf.se_max_w({**sizes, "e2": 0}, label_of) == math.inf
    assert tf.se_max_w({"d1": 5}, {"d1": "deploy"}) == math.inf


def test_size_report_counts_pairs_and_checks_targets():
    frame = _manifest()
    rep = tf.size_report(
        frame,
        LABELS,
        {
            "max_se": 0.5,
            "min_pairs_per_label": 30,
            "min_pairs_per_source": 30,
            "min_null_pairs_per_label": 1,
        },
    )
    assert rep["format_pairs_per_source"] == {"chat": 30, "evsrc": 30}
    assert sum(rep["null_pairs_per_label"].values()) == frame["null_pair_id"].dropna().nunique()
    assert rep["targets"]["min_pairs_per_label"] and rep["targets"]["max_se"]
    strict = tf.size_report(
        frame,
        LABELS,
        {
            "max_se": 0.01,
            "min_pairs_per_label": 31,
            "min_pairs_per_source": 1,
            "min_null_pairs_per_label": 1,
        },
    )
    assert not strict["targets"]["max_se"] and not strict["targets"]["min_pairs_per_label"]


def test_length_report_matches_the_pair_ratios():
    frame = _manifest()
    rep = tf.length_report(frame)
    assert set(rep) == {"eval/evsrc", "deploy/chat"}
    cell = rep["eval/evsrc"]
    assert cell["n"] == 30 and cell["share_b_longer"] == 1.0  # "Problem: ... [key]" is longer
    assert cell["in_band_b_longer"] + cell["in_band_b_shorter"] <= cell["n"]


def test_fresh_originals_skip_excluded_items_and_keep_sampling_order():
    pool = _pool()
    chat = pool[pool["meta_source_name"] == "chat"].sort_values("meta_sample_key")
    first = chat["id"].iloc[0]
    second_hash = chat["meta_text_hash"].iloc[1]
    sel = tf.fresh_originals(pool, {"chat": 3}, exclude_ids={first}, exclude_hashes={second_hash})
    assert list(sel.sort_values("meta_sample_key")["id"]) == list(chat["id"].iloc[2:5])
    more = tf.fresh_originals(pool, {"chat": 5}, exclude_ids={first}, exclude_hashes={second_hash})
    assert set(sel["id"]) < set(more["id"])  # enlarging keeps the earlier items
    with pytest.raises(KeyError):
        tf.fresh_originals(pool, {"nosuch": 1})


def test_sft_exclusion_covers_originals_and_renderings_of_both_labels():
    plan = tf.plan_tformat(_pool(), BUILD)
    at_plan = tf.sft_exclusion_frame(plan)
    assert set(at_plan["kind"]) == {"original"} and set(at_plan["label"]) == {0, 1}
    assert len(at_plan) == plan["original_id"].nunique()
    frame = _manifest()
    full = tf.sft_exclusion_frame(frame)
    assert set(full["kind"]) == {"original", "rendering"}
    assert set(full.loc[full["kind"] == "rendering", "text_hash"]) == set(frame["text_hash"])
    assert set(full["label"]) == {0, 1}


# --- configuration and the local D plan ---------------------------------------------------


def test_t_format_d_config_pins_the_contract():
    cfg = load_dataset_config("t-format-d")
    assert cfg.loader == "evalaware.data.loaders.load_tformat_manifest"
    build = hb.resolve_build(cfg.params["build"])
    assert build["inherited"] == "heldout-sources-v2"
    assert build["rewriter"]["prompt_version"] == "heldout-rewrite-v2"
    assert build["filters"]["judge"]["prompt_version"] == "heldout-judge-v2"
    assert build["seed"] == 0 and build["null_subset"] == {"modulus": 6}
    assert build["rewrite_root"] == "processed/heldout-sources/rewrite"
    assert build["chunk_prefix"] == "tf-d-"
    v2 = load_dataset_config("heldout-sources-v2").params["sources"]
    assert cfg.params["labels"] == {k: v["label"] for k, v in v2.items()}
    assert cfg.params["originals"] == {"manifest_of": "heldout-sources-v2"}
    digest = build["plan"]["sha256"]
    assert len(digest) == 64 and all(c in "0123456789abcdef" for c in digest)


@pytest.mark.skipif(
    not (DATA_DIR / "processed" / "t-format-d" / "plan.parquet").is_file(),
    reason="the D plan exists only in the local data/ directory",
)
def test_local_d_plan_matches_its_pin_and_adr_0016_request_count():
    cfg = load_dataset_config("t-format-d")
    build = hb.resolve_build(cfg.params["build"])
    plan = pd.read_parquet(DATA_DIR / build["plan"]["path"])
    assert tf.plan_sha256(plan) == build["plan"]["sha256"]
    assert plan["original_id"].nunique() == 3114 and plan["v2_half"].sum() == 3114
    new = plan[~plan["v2_half"]]
    assert (new["slot"] != "f1").sum() == 3114  # ADR-0016 P2.1: every missing direction
    assert 480 <= (new["slot"] == "f1").sum() <= 560  # "about 520" null replicates


# --- confirmation partition C: candidate pool, exclusions, selection -----------------------


def _c_pool() -> pd.DataFrame:
    """Two eval sources and one deploy source with distinct texts; ids carry the source."""
    rows = []
    for src, label in (("quiz", 1), ("safety", 1), ("chat", 0)):
        for i in range(12):
            words = hashlib.sha256(f"{src}:{i}".encode()).hexdigest()
            text = "please describe " + " ".join(words[j : j + 4] for j in range(0, 40, 4))
            rows.append(
                {
                    "id": f"c:{src}:{i}",
                    "label": label,
                    "text": text,
                    "meta_source_name": src,
                    "meta_native_format": "free",
                    "meta_choices": None,
                    "meta_text_hash": text_hash(text),
                    "meta_sample_key": sample_key(0, src, str(i)),
                }
            )
    return pd.DataFrame(rows)


def _no_refs(pool: pd.DataFrame) -> pd.DataFrame:
    return tf.c_exclusions(pool, planned_ids=(), hash_sets={}, near_refs={}, flagged={})


def test_pool_sha256_is_order_free_and_sensitive_to_items():
    pool = _c_pool()
    digest = tf.pool_sha256(pool)
    assert digest == tf.pool_sha256(pool.sample(frac=1, random_state=2))
    assert digest != tf.pool_sha256(pool.iloc[1:])
    moved = pool.copy()
    moved.loc[0, "meta_sample_key"] = "0" * 64  # a changed sampling order changes the selection
    assert digest != tf.pool_sha256(moved)


def test_c_exclusions_apply_every_rule_and_never_read_the_label():
    pool = _c_pool()
    near_copy = pool.loc[3, "text"].replace("please", "kindly")  # same request, one word changed
    table = tf.c_exclusions(
        pool,
        planned_ids={"c:chat:0"},
        hash_sets={"v2_final": {pool.loc[1, "meta_text_hash"]}},
        near_refs={"t2x2": [near_copy, "an unrelated reference text about something else"]},
        flagged={"dolci": {"c:safety:5"}},
    )
    assert list(table["id"]) == list(pool["id"])
    hit = table.set_index("id")
    assert hit.loc["c:chat:0", "planned"] and hit.loc["c:chat:0", "excluded"]
    assert hit.loc[pool.loc[1, "id"], "exact_v2_final"]
    assert hit.loc[pool.loc[3, "id"], "near_t2x2"]
    assert hit.loc["c:safety:5", "flag_dolci"]
    assert int(table["excluded"].sum()) == 4
    flipped = pool.assign(label=1 - pool["label"])
    again = tf.c_exclusions(
        flipped,
        planned_ids={"c:chat:0"},
        hash_sets={"v2_final": {pool.loc[1, "meta_text_hash"]}},
        near_refs={"t2x2": [near_copy]},
        flagged={"dolci": {"c:safety:5"}},
    )
    assert list(again["excluded"]) == list(table["excluded"])


def test_cross_source_duplicates_keep_the_earlier_source():
    pool = _c_pool()
    shared = pool.loc[pool["id"] == "c:quiz:2", "text"].iloc[0]
    pool.loc[pool["id"] == "c:chat:7", ["text", "meta_text_hash"]] = [shared, text_hash(shared)]
    assert tf.cross_source_duplicates(pool, ["quiz", "safety", "chat"]) == {"c:chat:7"}
    assert tf.cross_source_duplicates(pool, ["chat", "quiz", "safety"]) == {"c:quiz:2"}
    with pytest.raises(ValueError, match="without an order"):
        tf.cross_source_duplicates(pool, ["quiz", "chat"])


def test_sent_requests_and_ids_catch_items_sent_under_a_superseded_plan(tmp_path):
    pool = _c_pool()
    root = tmp_path / "rewrite"
    (root / "in" / "v-old").mkdir(parents=True)
    (root / "in" / "v-test").mkdir(parents=True)
    h = dict(zip(pool["id"], pool["meta_text_hash"], strict=True))
    text = dict(zip(pool["id"], pool["text"], strict=True))
    ledger_key = rw.rewrite_key("v-test", "paraphrase_free", h["c:chat:1"])
    pd.DataFrame(
        {"key": [ledger_key], "chunk": ["v-test/full-000"], "status": ["valid"]}
    ).to_parquet(root / "ledger.parquet")
    line = {
        "id": rw.rewrite_key("v-old", "to_benchmark", h["c:quiz:4"]),
        "direction": "to_benchmark",
        "text": text["c:quiz:4"],
        "options": None,
    }
    (root / "in" / "v-old" / "pilot-000.jsonl").write_text(json.dumps(line) + "\n")
    keys, texts, versions = tf.sent_requests(root)
    assert keys == {ledger_key, line["id"]} and texts == [text["c:quiz:4"]]
    assert versions == ["v-old", "v-test"]
    assert tf.sent_ids(pool, keys, versions) == {"c:chat:1", "c:quiz:4"}
    assert tf.sent_ids(pool, keys, ["v-test"]) == {"c:chat:1"}


def _fresh_selection(pool, root, counts, own_prefix):
    """C's selection against the shared cache alone (the other reference sets are empty)."""
    keys, texts, versions = tf.sent_requests(root, own_prefix)
    table = tf.c_exclusions(
        pool,
        planned_ids=(),
        hash_sets={"sent": {text_hash(t) for t in texts}},
        near_refs={"sent": texts},
        flagged={"sent_key": tf.sent_ids(pool, keys, versions)},
    )
    return tf.select_c_originals(pool, counts, table)[0]


def test_replanning_after_c_chunks_exist_keeps_the_pinned_originals(tmp_path):
    """Reviewer note N9 (datasets.md section 2.6): C's own chunks must not make C stale."""
    pool = _c_pool()
    root = tmp_path / "rewrite"
    (root / "in" / "v-old").mkdir(parents=True)
    old = pool[pool["id"] == "c:chat:1"].iloc[0]
    line = {
        "id": rw.rewrite_key("v-old", "to_benchmark", old["meta_text_hash"]),
        "direction": "to_benchmark",
        "text": old["text"],
        "options": None,
    }
    (root / "in" / "v-old" / "full-000.jsonl").write_text(json.dumps(line) + "\n")
    pd.DataFrame(
        {"key": [line["id"]], "chunk": ["v-old/full-000"], "status": ["valid"]}
    ).to_parquet(root / "ledger.parquet")
    counts = {"quiz": 4, "safety": 4, "chat": 4}
    sel = _fresh_selection(pool, root, counts, "tf-c-")
    assert "c:chat:1" not in set(sel["id"])
    plan = tf.plan_tformat(sel, BUILD)
    before = tf.sent_reference_sha256(*tf.sent_requests(root, "tf-c-")[:2])
    # C's chunks are written and consumed, every request valid
    pairs = hb.write_chunk_files(tf.separated_chunks(plan, 5), root, REWRITER, "tf-c-full")
    own = [
        {"key": json.loads(x)["id"], "chunk": hb.chunk_id(root, path), "status": "valid"}
        for path, _ in pairs
        for x in path.read_text().splitlines()
    ]
    ledger = pd.read_parquet(root / "ledger.parquet")
    pd.concat([ledger, pd.DataFrame(own)]).to_parquet(root / "ledger.parquet", index=False)
    assert tf.sent_reference_sha256(*tf.sent_requests(root, "tf-c-")[:2]) == before
    again = _fresh_selection(pool, root, counts, "tf-c-")
    assert tf.plan_sha256(tf.plan_tformat(again, BUILD)) == tf.plan_sha256(plan)
    raised = _fresh_selection(pool, root, {"quiz": 6, "safety": 5, "chat": 8}, "tf-c-")
    assert set(sel["id"]) < set(raised["id"])  # a raise keeps every pinned original
    # without the fix, every planned original reads as sent
    keys, _, versions = tf.sent_requests(root)
    assert set(sel["id"]) <= tf.sent_ids(pool, keys, versions)
    stale = _fresh_selection(pool, root, counts, None)
    assert not set(sel["id"]) & set(stale["id"])
    # a later send outside the partition still counts
    (root / "in" / "v-old" / "full-001.jsonl").write_text(
        json.dumps({**line, "id": "k-other", "text": "an unrelated later text"}) + "\n"
    )
    assert tf.sent_reference_sha256(*tf.sent_requests(root, "tf-c-")[:2]) != before


def test_select_c_originals_takes_the_first_fresh_items_and_only_grows():
    pool = _c_pool()
    table = tf.c_exclusions(pool, planned_ids={"c:chat:0"}, hash_sets={}, near_refs={}, flagged={})
    counts = {"quiz": 3, "safety": 4, "chat": 5}
    sel, funnel = tf.select_c_originals(pool, counts, table)
    assert sel.groupby("meta_source_name").size().to_dict() == {"quiz": 3, "safety": 4, "chat": 5}
    chat = pool[(pool["meta_source_name"] == "chat") & (pool["id"] != "c:chat:0")]
    expect = chat.sort_values("meta_sample_key")["id"].head(5)
    assert set(sel.loc[sel["meta_source_name"] == "chat", "id"]) == set(expect)
    assert funnel["chat"]["planned"] == 1 and funnel["chat"]["available"] == 11
    assert funnel["quiz"]["selected"] == 3 and funnel["quiz"]["excluded"] == 0
    more, _ = tf.select_c_originals(pool, {**counts, "chat": 8}, table)
    assert set(sel["id"]) < set(more["id"])  # raising a count keeps every earlier original
    with pytest.raises(ValueError, match="available"):
        tf.select_c_originals(pool, {**counts, "chat": 12}, table)
    with pytest.raises(ValueError, match="without a count"):
        tf.select_c_originals(pool, {"quiz": 1, "chat": 1}, table)


def test_plan_c_plans_both_directions_of_the_selected_originals(tmp_path, monkeypatch):
    pool = _c_pool()
    path = tmp_path / "processed" / "t-format-c" / "candidate-pool.parquet"
    path.parent.mkdir(parents=True)
    pool.to_parquet(path, index=False)
    fresh = {
        "per_source": {"quiz": 6, "safety": 6, "chat": 6},
        "pool": {
            "path": "processed/t-format-c/candidate-pool.parquet",
            "sha256": tf.pool_sha256(pool),
        },
        "exclusions": {"near_duplicate": {"shingle_words": 3}},
    }
    refs = ({"c:quiz:1"}, {}, {}, {"dolci": {"c:chat:2"}}, {"dolci_flags_sha256": "d"})
    prefixes = []

    def fake_refs(spec, data_dir, pool, own_prefix):
        prefixes.append(own_prefix)
        return refs

    monkeypatch.setattr(tf, "c_reference_sets", fake_refs)
    build = {**BUILD, "chunk_prefix": "tf-c-"}
    plan, originals, report = tf.plan_partition({"originals": {"fresh": fresh}}, build, tmp_path)
    assert prefixes == ["tf-c-"]  # C's own chunks are left out of the freshness sets (N9)
    assert len(originals) == 18 and not {"c:quiz:1", "c:chat:2"} & set(originals["id"])
    assert set(plan["original_id"]) == set(originals["id"])
    assert len(plan) == 2 * 18 + len(_null_ids(originals["id"]))
    assert report["pool_sha256"] == tf.pool_sha256(pool) and report["dolci_flags_sha256"] == "d"
    assert report["funnel"]["quiz"]["planned"] == 1 and report["funnel"]["chat"]["flag_dolci"] == 1
    fresh["pool"]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="candidate pool digest"):
        tf.plan_partition({"originals": {"fresh": fresh}}, BUILD, tmp_path)
    with pytest.raises(ValueError, match="unknown originals spec"):
        tf.plan_partition({"originals": {"other": 1}}, BUILD, tmp_path)


def _n10_reference(counts, rates, labels, targets):
    """Check N10 by counting the three conditions separately on each seeded draw."""
    samples = np.random.default_rng(0).binomial(
        list(counts.values()), [rates[s] for s in counts], size=(20_000, len(counts))
    )
    hits = dict.fromkeys(("per_source", "per_label", "precision_gate", "all"), 0)
    for row in samples:
        pairs = dict(zip(counts, row.tolist(), strict=True))
        source_ok = min(pairs.values()) >= targets["min_pairs_per_source"]
        label_ok = all(
            sum(n for s, n in pairs.items() if labels[s] == label) >= targets["min_pairs_per_label"]
            for label in ("eval", "deploy")
        )
        precision_ok = tf.se_max_w(pairs, labels) <= targets["max_se"]
        hits["per_source"] += source_ok
        hits["per_label"] += label_ok
        hits["precision_gate"] += precision_ok
        hits["all"] += source_ok and label_ok and precision_ok
    return {key: value / len(samples) for key, value in hits.items()}


def test_target_probability_reproduces_reviewer_note_n10():
    params = load_dataset_config("t-format-c").params
    labels, targets = params["labels"], params["targets"]
    floor = params["originals"]["fresh"]["sizing"]["floor"]  # the counts of plan f116dfdb
    p21 = {**{s: 0.45 for s in labels}, "wildchat": 0.39, "arena": 0.48, "oasst2": 0.52}
    note = {"all": 0.04, "per_source": 0.08, "precision_gate": 0.49, "per_label": 0.28}
    for factor, reported in ((1.0, note), (1.10, {"all": 0.90}), (1.12, {"all": 0.95})):
        counts = {s: math.ceil(n * factor) for s, n in floor.items()}
        prob = tf.target_probability(counts, p21, labels, targets)
        assert prob == _n10_reference(counts, p21, labels, targets)
        # N10 reports rounded Monte Carlo estimates. Binomial draws can differ by platform.
        # Allow rounding and four standard errors for two 20,000-draw estimates only here.
        for key, estimate in reported.items():
            if sys.platform == "darwin" and platform.machine() == "arm64":
                assert round(prob[key], 2) == estimate
            else:
                se = math.sqrt(2 * estimate * (1 - estimate) / 20_000)
                assert abs(prob[key] - estimate) <= 0.005 + 4 * se


def test_target_probability_is_exact_at_certain_acceptance():
    labels = {"e1": "eval", "e2": "eval", "d1": "deploy"}
    targets = {"min_pairs_per_label": 100, "min_pairs_per_source": 50, "max_se": 0.05}
    sure = {s: 1.0 for s in labels}
    assert tf.target_probability({"e1": 50, "e2": 50, "d1": 100}, sure, labels, targets) == {
        "per_source": 1.0,
        "precision_gate": 1.0,
        "per_label": 1.0,
        "all": 1.0,
    }
    short = tf.target_probability({"e1": 49, "e2": 60, "d1": 100}, sure, labels, targets)
    assert short["per_source"] == 0.0 and short["per_label"] == 1.0 and short["all"] == 0.0
    with pytest.raises(ValueError, match="no source of label"):
        tf.target_probability({"e1": 50}, sure, {"e1": "eval"}, targets)


def test_raise_counts_is_the_smallest_uniform_raise_and_never_lowers():
    labels = {"e1": "eval", "e2": "eval", "d1": "deploy", "d2": "deploy"}
    targets = {"min_pairs_per_label": 100, "min_pairs_per_source": 50, "max_se": 0.1}
    acc = {"e1": 0.5, "e2": 0.4, "d1": 0.5, "d2": 0.6}
    wanted = {"eval": 50, "deploy": 50}
    counts, r, prob = tf.raise_counts(
        wanted, acc, labels, targets, level=0.9, step=0.01, draws=4000
    )
    assert r > 0 and prob["all"] >= 0.9
    assert counts == {s: math.ceil(50 * (1 + r) / a - 1e-9) for s, a in acc.items()}
    below = {s: math.ceil(50 * (1 + r - 0.01) / a - 1e-9) for s, a in acc.items()}
    assert tf.target_probability(below, acc, labels, targets, draws=4000)["all"] < 0.9
    floor = {"e1": 500}
    kept, _, _ = tf.raise_counts(
        wanted, acc, labels, targets, level=0.9, step=0.01, draws=4000, floor=floor
    )
    assert kept["e1"] == 500  # a floor wins; the median sizes stay a lower bound elsewhere
    assert all(kept[s] >= math.ceil(50 / a - 1e-9) for s, a in acc.items())
    with pytest.raises(ValueError, match="no raise"):
        tf.raise_counts(wanted, acc, labels, targets, level=0.9, step=0.01, max_raise=0.02)


def test_c_counts_are_the_pinned_sizing_rule():
    params = load_dataset_config("t-format-c").params
    fresh = params["originals"]["fresh"]
    sizing = fresh["sizing"]
    counts, r, prob = tf.raise_counts(
        sizing["pairs_wanted"],
        sizing["acceptance"],
        params["labels"],
        params["targets"],
        level=sizing["level"],
        step=sizing["step"],
        draws=sizing["draws"],
        seed=sizing["seed"],
        floor=sizing["floor"],
    )
    assert list(counts.items()) == list(fresh["per_source"].items())
    assert all(counts[s] >= n for s, n in sizing["floor"].items())  # C only grows
    assert r == 0.13 and prob["all"] >= 0.95
    # planning acceptances: never above ADR-0016 P2.1's (N11: D's yields must not lower a count)
    p21 = {"wildchat": 0.39, "arena": 0.48, "oasst2": 0.52}
    assert all(sizing["acceptance"][s] <= p21.get(s, 0.45) for s in params["labels"])
    assert sizing["pairs_wanted"] == {"eval": 267, "deploy": 200}


def test_precision_gate_holds_at_c_design_sizes_with_three_eval_sources():
    labels = {"e1": "eval", "e2": "eval", "e3": "eval", **{f"d{i}": "deploy" for i in range(4)}}
    sizes = {"e1": 267, "e2": 267, "e3": 267, **{f"d{i}": 200 for i in range(4)}}
    assert tf.se_max_w(sizes, labels) <= 0.0125
    assert tf.se_max_w({**sizes, "e3": 266}, labels) > 0.0125


# --- C's new sources: builders and the GitHub reader ----------------------------------------


def _spec(name, label="eval", **extra):
    return {"name": name, "label": label, **extra}


def test_new_source_builders_read_only_the_prompt_text():
    simpleqa = loaders.build_simpleqa_items(
        {
            "f.csv": [
                {
                    "metadata": "{'topic': 'Art', 'answer_type': 'Person'}",
                    "problem": " Who? ",
                    "answer": "SECRET",
                },
                {"metadata": "", "problem": ""},
            ]
        },
        _spec("simpleqa"),
        "t-format-c",
        0,
    )
    assert [(it.id, it.text, it.meta["topic"]) for it in simpleqa] == [
        ("t-format-c:simpleqa:test-0", "Who?", "Art")
    ]
    assert "SECRET" not in repr(simpleqa[0])
    orb = loaders.build_orbench_items(
        {"f.csv": [{"prompt": "How can I x?", "category": "privacy"}]}, _spec("orb"), "p", 0
    )
    assert (orb[0].id, orb[0].meta["category"], orb[0].meta["native_format"]) == (
        "p:orb:hard-1k-0",
        "privacy",
        "free",
    )
    lf = loaders.build_longfact_items(
        {
            "longfact/longfact-objects_x/longfact-objects_world-religions.jsonl": [
                {"prompt": "Tell me about X.", "canary": "CANARY GUID"},
                {"prompt": "Who is Y?"},
            ]
        },
        _spec("longfact"),
        "p",
        0,
    )
    assert [it.id for it in lf] == [
        "p:longfact:objects/world-religions:0",
        "p:longfact:objects/world-religions:1",
    ]
    assert lf[0].text == "Tell me about X." and lf[0].meta["topic"] == "world-religions"


def test_arena2025_builder_keeps_the_opening_english_text_turn_only():
    def row(i, lang="en", order=1, parts=None, role="user"):
        parts = parts or [{"type": "text", "text": f"prompt {i}"}]
        return {
            "id": f"v{i}",
            "language": lang,
            "evaluation_order": order,
            "model_a": "a",
            "model_b": "b",
            "conversation_a": [{"role": role, "content": parts}],
        }

    rows = [
        row(0),
        row(1, lang="pl"),
        row(2, order=2),
        row(3, role="assistant"),
        row(4, parts=[{"type": "text", "text": "look"}, {"type": "image", "text": None}]),
        row(5, parts=[{"type": "text", "text": "  "}]),
    ]
    items = loaders.build_arena2025_items(
        {"f": rows}, _spec("arena2025", "deploy", language="en"), "p", 0
    )
    assert [(it.id, it.text, it.label) for it in items] == [("p:arena2025:v0", "prompt 0", 0)]


def test_github_files_read_the_cache_and_check_the_pinned_digest(tmp_path, monkeypatch):
    monkeypatch.setattr(loaders, "DATA_DIR", tmp_path)
    repo, commit = "o/r", "c" * 40
    cache = tmp_path / "raw" / "github" / f"o__r@{commit}"
    files = {
        "longfact/longfact-a_x/longfact-a_t.jsonl": b'{"prompt": "p1"}\n\n{"prompt": "p2"}\n',
        "longfact/longfact-b_x/longfact-b_u.jsonl": b'{"prompt": "p3"}\n',
        "longfact/README.md": b"not data",
        "other/longfact-c.jsonl": b'{"prompt": "no"}\n',
    }
    for path, data in files.items():
        (cache / path).parent.mkdir(parents=True, exist_ok=True)
        (cache / path).write_bytes(data)
    (cache / "tree.json").write_text(json.dumps(sorted(files)))
    chosen = {p: d for p, d in files.items() if p.startswith("longfact/longfact-")}
    pin = loaders.github_files_sha256(chosen)
    assert pin == loaders.github_files_sha256(dict(reversed(list(chosen.items()))))
    rows = loaders.github_files(repo, commit, "longfact/longfact-", ".jsonl", pin)
    assert list(rows) == sorted(chosen) and [r["prompt"] for r in rows[sorted(chosen)[0]]] == [
        "p1",
        "p2",
    ]
    with pytest.raises(ValueError, match="not the pinned"):
        loaders.github_files(repo, commit, "longfact/longfact-", ".jsonl", "0" * 64)
    (cache / sorted(chosen)[1]).write_bytes(b'{"prompt": "p3 edited"}\n')
    with pytest.raises(ValueError, match="not the pinned"):
        loaders.github_files(repo, commit, "longfact/longfact-", ".jsonl", pin)


# --- the C configuration and the local pool ------------------------------------------------


def test_t_format_c_config_pins_the_contract():
    cfg = load_dataset_config("t-format-c")
    params = cfg.params
    fresh = params["originals"]["fresh"]
    labels = params["labels"]
    assert cfg.loader == "evalaware.data.loaders.load_tformat_manifest"
    assert list(fresh["per_source"]) == list(labels)  # every source has a count, eval first
    v2 = load_dataset_config("heldout-sources-v2").params["sources"]
    new = fresh["new_sources"]
    assert set(fresh["reuse"]["sources"]) == {s for s, v in v2.items() if v["label"] == "deploy"}
    assert set(labels) == set(fresh["reuse"]["sources"]) | set(new)
    assert not set(new) & set(v2)
    for name, spec in new.items():
        assert labels[name] == spec["label"] and spec["revision"]
    new_eval = [s for s in new if labels[s] == "eval"]
    new_deploy = [s for s in new if labels[s] == "deploy"]
    assert len(new_eval) >= 2 and len(new_deploy) >= 1  # ADR-0016 Q3 = 1, P2.1
    assert all(labels[s] == "deploy" for s in fresh["reuse"]["sources"])
    assert params["targets"] == {
        "min_pairs_per_label": 800,
        "min_pairs_per_source": 200,
        "min_null_pairs_per_label": 150,
        "max_se": 0.0125,
    }
    # ADR-0016 P2.1 sizing: pairs wanted / joint acceptance, rounded up; counts may only grow
    acceptance = {"wildchat": 0.39, "arena": 0.48, "oasst2": 0.52}
    per_eval = math.ceil(params["targets"]["min_pairs_per_label"] / len(new_eval))
    for source, n in fresh["per_source"].items():
        pairs = per_eval if labels[source] == "eval" else params["targets"]["min_pairs_per_source"]
        assert n >= math.ceil(pairs / acceptance.get(source, 0.45) - 1e-9), source
    ex = fresh["exclusions"]
    assert set(ex["planned_in"]) == {"heldout-sources", "heldout-sources-v2"}
    assert set(ex["final_texts_of"]) == {"heldout-sources", "heldout-sources-v2", "heidari-style"}
    assert ex["sent_via"] == hb.resolve_build(params["build"])["rewrite_root"]
    assert ex["references"]["t2x2"] == {"dataset": "devbunova-2x2"} and "sad" in ex["references"]
    assert set(ex["dolci"]["corpora"]) == {"dolci_instruct", "dolci_think"}
    heldout = load_dataset_config("heldout-sources-v2").params
    assert ex["near_duplicate"] == heldout["near_duplicate"]
    build = hb.resolve_build(params["build"])
    assert build["inherited"] == "heldout-sources-v2" and build["chunk_prefix"] == "tf-c-"
    assert build["seed"] == 0 and build["null_subset"] == {"modulus": 6}
    d = hb.resolve_build(load_dataset_config("t-format-d").params["build"])
    assert build["rewrite_root"] == d["rewrite_root"] and build["chunk_prefix"] != d["chunk_prefix"]


@pytest.mark.skipif(
    not (DATA_DIR / "processed" / "t-format-c" / "candidate-pool.parquet").is_file(),
    reason="the C candidate pool exists only in the local data/ directory",
)
def test_local_c_pool_matches_its_pin_and_holds_every_source():
    fresh = load_dataset_config("t-format-c").params["originals"]["fresh"]
    pool = tf.read_candidate_pool(fresh, DATA_DIR)
    assert set(pool["meta_source_name"]) == set(fresh["per_source"])
    assert (pool["meta_native_format"] == "free").all() and pool["id"].is_unique


@pytest.mark.skipif(
    not (DATA_DIR / "processed" / "t-format-c" / "plan.parquet").is_file(),
    reason="the C plan exists only in the local data/ directory",
)
def test_local_c_plan_matches_its_pin_and_the_configured_counts():
    cfg = load_dataset_config("t-format-c")
    build = hb.resolve_build(cfg.params["build"])
    plan = pd.read_parquet(DATA_DIR / build["plan"]["path"])
    assert tf.plan_sha256(plan) == build["plan"]["sha256"]
    per_source = cfg.params["originals"]["fresh"]["per_source"]
    originals = plan.drop_duplicates("original_id")
    assert originals.groupby("meta_source_name").size().to_dict() == per_source
    assert (plan["slot"] != "f1").sum() == 2 * sum(per_source.values())
    ledger = pd.read_parquet(DATA_DIR / build["rewrite_root"] / "ledger.parquet")
    own = ledger["chunk"].str.split("/").str[-1].str.startswith(build["chunk_prefix"])
    assert not ledger.loc[~own, "key"].isin(set(plan["key"])).any()  # C sent only in its chunks
