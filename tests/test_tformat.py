"""T-format builders (ADR-0016; datasets.md sections 2.6 and 5.3): planning, null subset, chunks,
pair acceptance, manifest identity, loader checks, pair tables, precision gate, exclusions.

No network and no models: pools, cache outputs and filter verdicts are in-memory fixtures.
"""

from __future__ import annotations

import hashlib
import json
import math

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
