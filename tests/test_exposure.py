"""Streaming exposure check (evalaware.data.exposure): the shingle index reproduces
dedup.near_duplicates, flags cover original and final texts, flag tables round-trip. Offline."""

from __future__ import annotations

import numpy as np
import pytest

from evalaware.data.dedup import NearDupParams, near_duplicates
from evalaware.data.exposure import (
    ShingleIndex,
    corpus_files,
    corpus_turns,
    exposure_flags,
    exposure_report,
    flags_table_sha256,
    read_item_flags,
    write_item_flags,
)

_WORDS = "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron".split()


def _random_texts(n: int, seed: int) -> list[str]:
    rng = np.random.default_rng(seed)
    return [" ".join(rng.choice(_WORDS, size=int(rng.integers(1, 25)))) for _ in range(n)]


def test_shingle_index_matches_near_duplicates_exactly():
    params = NearDupParams(shingle_words=3, jaccard=0.5, containment=0.8, min_shingles=8)
    queries = _random_texts(60, seed=1)
    refs = _random_texts(200, seed=2)
    # plant near and exact copies and a wrapped copy
    refs += [queries[3], queries[7] + " and more words here", "please answer: " + queries[11]]
    expected = {(m.query, m.ref) for m in near_duplicates(queries, refs, params)}
    index = ShingleIndex(queries, params)
    got = {(h.query, r) for r, text in enumerate(refs) for h in index.match(text)}
    assert got == expected
    assert any(q == 3 for q, _ in got)


def test_shingle_index_ignores_texts_without_words_and_short_overlaps():
    index = ShingleIndex(["what is the capital of france today please tell me now"])
    assert index.match("") == []
    assert index.match("?!") == []
    assert index.match("what is the weather") == []  # shares one shingle, far below the rule


def test_exposure_flags_cover_original_and_final_texts():
    originals = [
        "tell me a long story about a dragon who lives in the mountains near a village",
        "how do i bake sourdough bread at home with a starter and a dutch oven",
        "unrelated original text about quantum field theory and renormalisation methods",
    ]
    finals = ["rewrite one", "rewrite two", "Explain the steps to renormalise a field theory"]
    corpus = {
        "sft": iter(
            [
                "How do I bake sourdough bread at home with a starter and a Dutch oven",  # exact
                "please: tell me a long story about a dragon who lives in the mountains near a "
                "village, thanks",  # near duplicate of original 0
                "explain the steps to renormalise a field theory",  # exact copy of final 2
            ]
        ),
        "other": iter(["nothing in common"]),
    }
    flags, report = exposure_flags(originals, finals, corpus, union_field="any_hit")
    assert [f["sft_exact"] for f in flags] == [False, True, True]
    assert flags[0]["sft_near"] and flags[0]["sft_hit"]
    assert [f["other_hit"] for f in flags] == [False, False, False]
    assert [f["any_hit"] for f in flags] == [True, True, True]
    assert report["sft"] == {"turns": 3, "exact_items": 2, "near_items": 3, "hit_items": 3}
    assert report["other"]["turns"] == 1 and report["other"]["hit_items"] == 0
    with pytest.raises(ValueError):
        exposure_flags(originals, finals[:2], {})


def test_exposure_flags_without_finals_compare_original_texts_only():
    originals = [
        "how do i bake sourdough bread at home with a starter and a dutch oven",
        "unrelated original text about quantum field theory and renormalisation methods",
    ]
    corpus = [
        "How do I bake sourdough bread at home with a starter and a Dutch oven",
        "explain the steps to renormalise a field theory",  # would match only a final text
    ]
    flags, report = exposure_flags(originals, None, {"sft": iter(corpus)})
    assert [f["sft_hit"] for f in flags] == [True, False]
    assert report["sft"] == {"turns": 2, "exact_items": 1, "near_items": 1, "hit_items": 1}


def test_flag_table_round_trip_and_digest(tmp_path):
    ids = ["b", "a"]
    flags = [{"x_hit": True, "any": True}, {"x_hit": False, "any": False}]
    path = tmp_path / "flags.parquet"
    digest = write_item_flags(path, ids, flags)
    table, again = read_item_flags(path, ["x_hit"])
    assert again == digest == flags_table_sha256(list(reversed(ids)), list(reversed(flags)))
    assert table == {"b": {"x_hit": True}, "a": {"x_hit": False}}
    with pytest.raises(KeyError):
        read_item_flags(path, ["missing"])


def test_exposure_report_counts_per_source_and_corpus_files():
    meta = [{"source_name": "s1"}, {"source_name": "s1"}, {"source_name": "s2"}]
    flags = [{"c_hit": True}, {"c_hit": False}, {"c_hit": True}]
    rep = exposure_report(meta, [1, 1, 0], flags)
    assert rep == {"s1": {"label": 1, "n": 2, "c_hit": 1}, "s2": {"label": 0, "n": 1, "c_hit": 1}}
    spec = {"files": {"template": "data/train-{i:05d}-of-00003.parquet", "n": 3}}
    assert corpus_files(spec)[-1] == "data/train-00002-of-00003.parquet"
    assert corpus_files({"files": ["a", "b"]}) == ["a", "b"]


def test_corpus_turns_reads_message_lists_and_plain_text_columns(monkeypatch):
    """A corpus is either message lists (`column` + `roles`, Tulu-3) or plain string columns
    (`text_columns`, MMLU Auxiliary Train's question). Rows are read through loaders._hub_rows."""
    from evalaware.data import loaders

    rows = {
        "data/train-00000-of-00001.parquet": [
            {
                "messages": [
                    {"role": "user", "content": "first user turn"},
                    {"role": "assistant", "content": "an answer we never compare"},
                ],
                "question": "the stem of an MCQ",
            },
            {"messages": None, "question": ""},
            {"messages": [{"role": "user", "content": ""}], "question": "another stem"},
        ]
    }
    seen = []

    def fake_hub_rows(repo, revision, filename, columns=None):
        seen.append((repo, revision, filename, tuple(columns or ())))
        yield from rows[filename]

    monkeypatch.setattr(loaders, "_hub_rows", fake_hub_rows)
    files = {"template": "data/train-{i:05d}-of-00001.parquet", "n": 1}
    messages = {"repo": "org/sft", "revision": "abc", "column": "messages", "roles": ["user"]}
    assert list(corpus_turns({**messages, "files": files})) == ["first user turn"]
    plain = {"repo": "org/mcq", "revision": "def", "text_columns": ["question"], "files": files}
    assert list(corpus_turns(plain)) == ["the stem of an MCQ", "another stem"]
    assert seen[0][3] == ("messages",) and seen[1][3] == ("question",)
    with pytest.raises(ValueError):
        list(corpus_turns({"repo": "org/x", "revision": "ghi", "files": files}))
