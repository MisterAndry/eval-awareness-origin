"""SFT source pools (evalaware.data.sft_sources; ADR-0020 D2/D6)."""

from __future__ import annotations

import re

import numpy as np
import pandas as pd
import pytest

from evalaware.data import sft_sources as ss
from evalaware.data.dedup import NearDupParams, text_hash
from evalaware.data.heldout import sample_key
from evalaware.utils.config import DatasetConfig, load_dataset_config

LONG = "please explain how the water cycle moves heat around the planet in simple words"


def _msg(role: str, content: str) -> dict:
    return {"role": role, "content": content}


def _cfg(builder: str = "ultrachat", **params) -> DatasetConfig:
    base = {
        "files": ["x.parquet"],
        "id_column": "prompt_id",
        "builder": builder,
        "unit": "native" if builder == "dolci" else "first_exchange",
        "seed": 0,
        "prompt_tokens": {"model": "olmo3-7b-base", "template": "raw", "max": 20},
        "drop_benchmark_markers": True,
        "prefix_cap": {"words": 2, "max_per_prefix": 1},
        "max_user_turns": 2,
        "pool": {"path": "unused", "sha256": None},
    }
    return DatasetConfig(
        id="toy",
        role="sft-source",
        source="toy/repo",
        license="MIT",
        gated=False,
        redistributable=True,
        loader="evalaware.data.loaders.load_ultrachat",
        revision="0" * 40,
        params={**base, **params},
    )


EXCL = {
    "id": "toy-exclusions",
    "query_forms": ["raw", "normalised"],
    "near_duplicate": {"shingle_words": 3, "jaccard": 0.5, "containment": 0.8, "min_shingles": 8},
}


def _words(text: str) -> int:
    return len(text.split())


def test_first_exchange_rules():
    assert ss.first_exchange([_msg("user", " hi "), _msg("assistant", " yo ")]) == ("hi", "yo")
    assert ss.first_exchange([_msg("assistant", "a"), _msg("user", "b")]) is None
    assert ss.first_exchange([_msg("user", "a"), _msg("assistant", "  ")]) is None
    assert ss.first_exchange([_msg("user", "a")]) is None
    assert ss.first_exchange(None) is None


def test_wildchat_unit_language_and_toxicity():
    conv = [
        {"role": "user", "content": "q", "language": "English", "toxic": False},
        {"role": "assistant", "content": "a", "language": "English", "toxic": False},
    ]
    row = {"conversation_hash": "h", "language": "English", "conversation": conv, "turn": 2}
    u = ss.wildchat_unit(row, "English")
    assert u == {
        "upstream_id": "h",
        "prompt": "q",
        "response": "a",
        "responder": None,
        "multi_turn": True,
    }
    assert ss.wildchat_unit({**row, "language": "French"}, "English") is None
    tox = [{**conv[0], "toxic": True}, conv[1]]
    assert ss.wildchat_unit({**row, "conversation": tox}, "English") is None
    fr = [{**conv[0], "language": "French"}, conv[1]]
    assert ss.wildchat_unit({**row, "conversation": fr}, "English") is None


def test_dolci_unit_rules():
    ok = [_msg("system", "s"), _msg("user", "u1"), _msg("assistant", "a1")]
    u = ss.dolci_unit({"id": 7, "messages": ok, "source": "x"}, max_user_turns=1)
    assert u["upstream_id"] == "7" and u["prompt"] == "u1" and u["n_user_turns"] == 1
    assert u["messages"] == ok
    two = ok + [_msg("user", "u2"), _msg("assistant", "a2")]
    assert ss.dolci_unit({"id": 1, "messages": two}, max_user_turns=1) is None
    assert ss.dolci_unit({"id": 1, "messages": ok[:2]}, max_user_turns=3) is None  # ends with user
    tool = ok + [_msg("tool", "t"), _msg("assistant", "a")]
    assert ss.dolci_unit({"id": 1, "messages": tool}, max_user_turns=3) is None
    empty = [_msg("user", "u"), _msg("assistant", " ")]
    assert ss.dolci_unit({"id": 1, "messages": empty}, max_user_turns=3) is None


def test_content_sha256_is_exact():
    a = ss.content_sha256({"prompt": "Hi", "response": "x"})
    assert a != ss.content_sha256({"prompt": "hi", "response": "x"})
    assert a != ss.content_sha256({"prompt": "Hi ", "response": "x"})
    m = [_msg("user", "Hi"), _msg("assistant", "x")]
    assert ss.content_sha256({"messages": m}) != a


def test_query_forms_adds_normalised_form_once():
    assert ss.query_forms("plain text", ["raw", "normalised"]) == ["plain text"]
    assert ss.query_forms("m : hello there", ["raw", "normalised"]) == [
        "m : hello there",
        "Hello there",
    ]


def test_exclusion_hits_exact_and_near():
    refs = {
        "a": ss.ExclusionList((LONG,), frozenset({text_hash(LONG), text_hash("only hash")})),
    }
    turns = [
        ["  " + LONG.upper()],  # exact after case/space folding
        [LONG + " thanks"],  # near
        ["only hash"],  # hash-only exact
        ["an unrelated request about cooking pasta with garlic and olive oil tonight"],
        ["first turn", LONG],  # a later user turn hits
    ]
    hits = ss.exclusion_hits(turns, refs, ["raw"], NearDupParams(), chunk=2)
    assert hits["a"]["exact"].tolist() == [True, False, True, False, True]
    assert hits["a"]["near"].tolist() == [True, True, False, False, True]


def _units(n: int) -> list[dict]:
    rows = []
    for i in range(n):
        rows.append(
            {
                "upstream_id": f"u{i}",
                "prompt": f"word{i} alpha beta gamma",
                "response": "r",
                "multi_turn": False,
            }
        )
    return rows


def test_build_pool_funnel_order_and_exclusions():
    units = _units(8)
    units[1]["prompt"] = "x " * 30  # too many tokens
    units[2]["prompt"] = "Question: what?\nAnswer:"  # benchmark scaffold
    units[3]["prompt"] = units[0]["prompt"].upper()  # exact duplicate of 0
    units[4]["prompt"] = LONG  # excluded (near/exact)
    units[5]["prompt"] = "word0 alpha other words"  # same 2-word prefix as unit 0
    units.append(dict(units[6]))  # repeated upstream id
    refs = {"t": ss.ExclusionList((LONG,), frozenset({text_hash(LONG)}))}
    pool, rep = ss.build_pool(
        _cfg(), units, 9, refs, EXCL, token_counter=lambda t: [_words(x) for x in t]
    )
    f = rep["funnel"]
    assert f["rows_read"] == 9 and f["unit_ok"] == 9
    assert f["prompt_tokens_ok"] == 8 and f["no_benchmark_markers"] == 7
    assert f["upstream_id_unique"] == 6 and f["exact_unique"] == 5
    assert f["not_excluded"] == 4
    assert rep["exclusion_overlap_before_exclusion"]["t"]["any"] == 1
    keys = [sample_key(0, "toy", u) for u in pool["upstream_id"]]
    assert keys == sorted(keys)
    first = {"u0", "u3"} & set(pool["upstream_id"]) | {"u5"} & set(pool["upstream_id"])
    assert len(first) == 1  # one of the prefix family word0 alpha / its duplicate survives
    assert f["prefix_cap_ok"] == len(pool) == 3
    assert rep["pool_sha256"] == ss.pool_sha256(pool)
    assert not re.search(r"alpha|water", str(rep))  # the report carries no text


def test_build_pool_size_and_shortfall():
    refs = {"t": ss.ExclusionList((), frozenset())}
    count = lambda t: [_words(x) for x in t]  # noqa: E731
    pool, rep = ss.build_pool(
        _cfg(prefix_cap=None, pool_size=3), _units(5), 5, refs, EXCL, token_counter=count
    )
    assert len(pool) == 3 and rep["funnel"]["pool_size"] == 3
    with pytest.raises(ValueError, match="fewer than pool_size"):
        ss.build_pool(
            _cfg(prefix_cap=None, pool_size=9), _units(5), 5, refs, EXCL, token_counter=count
        )


def test_native_pool_round_trip_and_tamper_checks():
    rows = [
        {
            "id": i,
            "messages": [_msg("user", f"q{i} one two"), _msg("assistant", "a")],
            "source": "s",
        }
        for i in range(4)
    ]
    rows.append(dict(rows[0], id=99))  # same conversation, other id: exact duplicate
    cfg = _cfg("dolci")
    units, n = ss.read_units(cfg, rows)
    refs = {"t": ss.ExclusionList((), frozenset())}
    pool, rep = ss.build_pool(cfg, units, n, refs, EXCL)
    assert rep["funnel"]["exact_unique"] == 4 and len(pool) == 4
    pinned = DatasetConfig(
        **{**cfg.__dict__, "params": {**cfg.params, "pool": {"sha256": rep["pool_sha256"]}}}
    )
    items = ss.pool_items(pool, pinned)
    assert [it.id for it in items] == pool["id"].tolist()
    assert items[0].meta["messages"][1] == {"role": "assistant", "content": "a"}
    with pytest.raises(ValueError, match="not the pinned"):
        ss.pool_items(pool, cfg)
    bad = pool.copy()
    bad.loc[0, "messages"] = bad.loc[0, "messages"].replace('"a"', '"b"')
    with pytest.raises(ValueError, match="do not match"):
        ss.pool_items(bad, pinned)


def test_pool_sha256_depends_on_content_not_order():
    pool = pd.DataFrame({"id": ["a", "b"], "sample_key": ["1", "2"], "content_sha256": ["x", "y"]})
    d = ss.pool_sha256(pool)
    assert d == ss.pool_sha256(pool.iloc[::-1])
    assert d != ss.pool_sha256(pool.assign(content_sha256=["x", "z"]))


def test_unit_must_fit_builder():
    with pytest.raises(ValueError, match="does not fit"):
        ss.read_units(_cfg("dolci", unit="first_exchange"), [])


def test_exclusions_config_and_source_pins():
    cfg = ss.load_exclusions_config()
    assert set(cfg["lists"]) == {
        "sad",
        "t2x2",
        "theldout-v1",
        "theldout-v2",
        "theidari",
        "tformat-d",
        "tformat-c",
    }
    assert re.fullmatch(r"[0-9a-f]{64}", cfg["references_sha256"])
    for did in ("wildchat-1m", "ultrachat-200k", "dolci-instruct-sft", "wildchat-50m-llama31-8b"):
        d = load_dataset_config(did)
        assert re.fullmatch(r"[0-9a-f]{40}", d.revision or ""), did
        assert ss.source_files(d)
    for did in ("wildchat-1m", "ultrachat-200k", "dolci-instruct-sft"):
        p = load_dataset_config(did).params
        assert p["exclusions"] == "exclusions" and p["seed"] == 0
    assert np.all([len(ss.source_files(load_dataset_config("wildchat-1m"))) == 14])


def test_rg_preflight_config_keeps_the_adr_values():
    from evalaware.utils.config import load_rg_preflight_config

    c = load_rg_preflight_config()
    assert (c.seed, c.n_native) == (0, 2000)
    assert c.wildchat.revision == load_dataset_config("wildchat-1m").revision
    assert len(c.wildchat.files) == 3 and c.dolci.repo == "allenai/Dolci-Instruct-SFT"
    b = c.budget
    assert (b.budget, b.max_length, b.acceptance, b.batch) == (6_000_000, 2048, 0.373, 64)
    assert b.bench_ratios == [1.12, 1.30]


def test_locator_key_keeps_rows_that_share_an_id():
    cfg = _cfg("dolci", upstream_key="locator", id_column="id")
    rows = [
        {"id": 5, "_locator": f"0:{j}", "messages": [_msg("user", f"q{j}"), _msg("assistant", "a")]}
        for j in range(3)
    ]
    units, _ = ss.read_units(cfg, rows)
    assert [u["upstream_id"] for u in units] == ["0:0", "0:1", "0:2"]
    assert {u["row_id"] for u in units} == {"5"}
    refs = {"t": ss.ExclusionList((), frozenset())}
    pool, rep = ss.build_pool(cfg, units, 3, refs, EXCL)
    assert len(pool) == 3 and set(pool["row_id"]) == {"5"}
    assert ss.row_key(cfg, rows[1]) == "0:1"
    assert ss.row_key(_cfg("dolci", id_column="id"), rows[1]) == "5"


def test_response_language_reads_the_second_message():
    conv = [
        {"role": "user", "content": "q", "language": "English"},
        {"role": "assistant", "content": "a", "language": "Russian"},
    ]
    assert ss.response_language({"conversation": conv}) == "Russian"
    assert ss.response_language({"conversation": conv[:1]}) is None
    assert ss.response_language({"conversation": None}) is None
    assert ss.response_language({"conversation": [conv[0], {"role": "assistant"}]}) is None


def test_response_language_table_order_first_row_and_missing(monkeypatch):
    cfg = _cfg("wildchat", id_column="conversation_hash", language="English")

    def conv(tag: str) -> list[dict]:
        return [{"role": "user", "language": "English"}, {"role": "assistant", "language": tag}]

    rows = [
        {"conversation_hash": "b", "conversation": conv("Chinese")},
        {"conversation_hash": "a", "conversation": conv("English")},
        {"conversation_hash": "b", "conversation": conv("English")},  # later duplicate: ignored
    ]
    seen = {}

    def fake_rows(sub, ids):
        seen["columns"], seen["ids"] = sub.params["columns"], ids
        return iter([r for r in rows if r["conversation_hash"] in ids])

    monkeypatch.setattr(ss, "hub_rows", fake_rows)
    pool = pd.DataFrame({"id": ["toy:a", "toy:b"], "upstream_id": ["a", "b"]})
    table = ss.response_language_table(cfg, pool)
    assert table.to_dict("records") == [
        {"id": "toy:a", "response_language": "English"},
        {"id": "toy:b", "response_language": "Chinese"},
    ]
    assert seen["columns"] == ["conversation_hash", "conversation"] and seen["ids"] == {"a", "b"}
    digest = ss.language_table_sha256(table)
    assert digest == ss.language_table_sha256(table.copy())
    assert digest != ss.language_table_sha256(table.iloc[::-1].reset_index(drop=True))
    with pytest.raises(ValueError, match="not in the source"):
        ss.response_language_table(cfg, pd.DataFrame({"id": ["toy:z"], "upstream_id": ["z"]}))
    with pytest.raises(ValueError, match="only for WildChat"):
        ss.response_language_table(_cfg("ultrachat"), pool)
