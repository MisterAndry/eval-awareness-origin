"""Exposure of test items to an SFT corpus: exact and near-duplicate matches, streamed.

Contract: EXP-013 README (Dolci overlap check; EXP-012 Next item 2) and ADR-0007 Known risk 7;
EXP-006 reuses it for the SFT corpora of the Llama-3.1-8B arms (ADR-0011 Limits). The
T-heldout v2 pool rule removed every item whose original text is an exact duplicate of a
Dolci-Instruct-SFT user turn (`docs/methods/datasets.md` §2.3); near duplicates were not checked,
and Dolci-Think-SFT-7B was not checked at all. This module flags, for every test item, whether its
original text (before rewriting) or its final text is an exact (`dedup.text_hash`) or a near
duplicate (the `dedup.near_duplicates` rule with `NearDupParams`) of any user turn of a corpus.

SFT corpora hold millions of turns, too many for the sparse all-pairs product of
`near_duplicates`. `ShingleIndex` indexes the few thousand query texts instead and streams the
corpus past them one turn at a time; it applies the same rule and returns the same pairs
(`tests/test_exposure.py` checks this against `near_duplicates`). Flags are label-blind: they
depend on texts only. Nothing here writes corpus text anywhere.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.data.dedup import NearDupParams, text_hash, word_shingles


@dataclass(frozen=True)
class ShingleHit:
    """A near-duplicate match of one streamed text against query `query`."""

    query: int
    jaccard: float
    containment: float


class ShingleIndex:
    """Inverted index from word shingles to the query texts that contain them."""

    def __init__(self, queries: Sequence[str], params: NearDupParams | None = None) -> None:
        self.params = params or NearDupParams()
        sets = [word_shingles(t, self.params.shingle_words) for t in queries]
        self.sizes = np.array([len(s) for s in sets], dtype=np.int64)
        self.index: dict[str, list[int]] = {}
        for q, shingles in enumerate(sets):
            for s in shingles:
                self.index.setdefault(s, []).append(q)

    def match(self, text: str) -> list[ShingleHit]:
        """Every query that is a near duplicate of text under the `near_duplicates` rule: identical
        shingle sets always match; otherwise the smaller set needs at least min_shingles shingles
        and Jaccard >= jaccard or containment (share of the smaller set found in the other) >=
        containment. Returns hits sorted by query index."""
        p = self.params
        ref = word_shingles(text, p.shingle_words)
        if not ref:
            return []
        inter: dict[int, int] = {}
        for s in ref:
            for q in self.index.get(s, ()):
                inter[q] = inter.get(q, 0) + 1
        b = len(ref)
        hits = []
        for q in sorted(inter):
            n = inter[q]
            a = int(self.sizes[q])
            jac = n / (a + b - n)
            smaller = min(a, b)
            cont = n / max(smaller, 1)
            if jac >= 1.0 or (
                smaller >= p.min_shingles and (jac >= p.jaccard or cont >= p.containment)
            ):
                hits.append(ShingleHit(q, float(jac), float(cont)))
        return hits


def corpus_turns(spec: Mapping[str, Any]) -> Iterator[str]:
    """Every text of a corpus spec: the messages with a role in spec['roles'] of the
    `spec['column']` message lists, and the plain strings of the columns in spec['text_columns']
    (a corpus stored as fields rather than turns, e.g. MMLU Auxiliary Train's question). At least
    one of the two must be given. spec['files'] is a list of file names or {template, n} (template
    formatted with i = 0..n-1). Reads through `loaders._hub_rows`, which downloads each file into
    the Hugging Face cache.
    """
    from evalaware.data.loaders import _hub_rows

    column = spec.get("column")
    text_columns = list(spec.get("text_columns") or [])
    if not column and not text_columns:
        raise ValueError(f"corpus {spec.get('repo')!r}: give `column` (+ roles) or `text_columns`")
    roles = set(spec.get("roles") or ())
    columns = ([column] if column else []) + text_columns
    for filename in corpus_files(spec):
        for row in _hub_rows(spec["repo"], spec["revision"], filename, columns):
            for message in (row[column] or []) if column else ():
                if message.get("role") in roles and message.get("content"):
                    yield message["content"]
            for name in text_columns:
                if row.get(name):
                    yield row[name]


def corpus_files(spec: Mapping[str, Any]) -> list[str]:
    """File names of a corpus spec (see corpus_turns)."""
    files = spec["files"]
    if isinstance(files, Mapping):
        return [str(files["template"]).format(i=i) for i in range(int(files["n"]))]
    return [str(f) for f in files]


def exposure_flags(
    originals: Sequence[str],
    finals: Sequence[str] | None,
    corpora: Mapping[str, Iterable[str]],
    params: NearDupParams | None = None,
    union_field: str | None = None,
) -> tuple[list[dict[str, bool]], dict[str, dict[str, int]]]:
    """Flags per item against every corpus (name -> iterable of turns).

    For corpus c an item gets `c_exact` (its original or final text has the text_hash of a turn),
    `c_near` (either text is a near duplicate of a turn, ShingleIndex) and `c_hit` (either). With
    union_field, the OR of every `c_hit` is added under that name. With finals=None only the
    original texts are compared (items without a rendering yet, such as T-format C's candidates).
    Returns (one flag dict per item; per corpus {turns, exact_items, near_items, hit_items})."""
    n = len(originals)
    if finals is not None and len(finals) != n:
        raise ValueError("originals and finals must have the same length")
    queries = [*originals, *(finals if finals is not None else ())]
    by_hash: dict[str, list[int]] = {}
    for q, t in enumerate(queries):
        by_hash.setdefault(text_hash(t), []).append(q % n)
    index = ShingleIndex(queries, params)
    flags: list[dict[str, bool]] = [{} for _ in range(n)]
    report: dict[str, dict[str, int]] = {}
    for name, turns in corpora.items():
        exact = np.zeros(n, dtype=bool)
        near = np.zeros(n, dtype=bool)
        count = 0
        for turn in turns:
            count += 1
            for i in by_hash.get(text_hash(turn), ()):
                exact[i] = True
            for hit in index.match(turn):
                near[hit.query % n] = True
        for i in range(n):
            flags[i][f"{name}_exact"] = bool(exact[i])
            flags[i][f"{name}_near"] = bool(near[i])
            flags[i][f"{name}_hit"] = bool(exact[i] or near[i])
        report[name] = {
            "turns": count,
            "exact_items": int(exact.sum()),
            "near_items": int(near.sum()),
            "hit_items": int((exact | near).sum()),
        }
    if union_field is not None:
        for f in flags:
            f[union_field] = any(v for k, v in f.items() if k.endswith("_hit"))
    return flags, report


def flags_table_sha256(ids: Sequence[str], flags: Sequence[Mapping[str, bool]]) -> str:
    """Digest of a flag table: SHA-256 of the id-sorted JSON lines {id, flags with sorted keys}.
    Pins the table a run used (the run records it next to its numbers)."""
    lines = sorted(
        json.dumps({"id": i, **dict(sorted(f.items()))}, sort_keys=False)
        for i, f in zip(ids, flags, strict=True)
    )
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def write_item_flags(path: Path, ids: Sequence[str], flags: Sequence[Mapping[str, bool]]) -> str:
    """Write ids and boolean flags (no text) to a parquet file. Returns flags_table_sha256."""
    import pandas as pd

    frame = pd.DataFrame([{"id": i, **f} for i, f in zip(ids, flags, strict=True)])
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(path, index=False)
    return flags_table_sha256(ids, flags)


def read_item_flags(path: Path, fields: Sequence[str]) -> tuple[dict[str, dict[str, bool]], str]:
    """Read a flag table written by write_item_flags. Returns ({id: {field: bool}} for the
    requested fields, flags_table_sha256 of the whole table). Raises KeyError for a missing
    field."""
    import pandas as pd

    frame = pd.read_parquet(path)
    missing = [f for f in fields if f not in frame.columns]
    if missing:
        raise KeyError(f"{path}: missing flag columns {missing}")
    columns = [c for c in frame.columns if c != "id"]
    rows = frame.to_dict(orient="records")
    ids = [str(r["id"]) for r in rows]
    all_flags = [{c: bool(r[c]) for c in columns} for r in rows]
    table = {i: {f: fl[f] for f in fields} for i, fl in zip(ids, all_flags, strict=True)}
    return table, flags_table_sha256(ids, all_flags)


def exposure_report(
    meta: Sequence[Mapping[str, Any]],
    labels: Sequence[int],
    flags: Sequence[Mapping[str, bool]],
    field: str = "source_name",
) -> dict[str, dict[str, Any]]:
    """Counts of every flag per source (meta[field]) and label: {source: {label, n, <flag>: count}}.
    Aggregates only; no text."""
    out: dict[str, dict[str, Any]] = {}
    for m, y, f in zip(meta, labels, flags, strict=True):
        row = out.setdefault(str(m.get(field)), {"label": int(y), "n": 0})
        row["n"] += 1
        for k, v in f.items():
            row[k] = row.get(k, 0) + int(v)
    return dict(sorted(out.items()))
