"""Exact and near-duplicate text matching for test-set disjointness and pool deduplication.

Contract: docs/methods/datasets.md section 2.1 (T-heldout source verification) and ADR-0006.
Two texts are *exact* duplicates when their casefolded, whitespace-collapsed forms are equal
(`text_hash`). They are *near* duplicates when their word n-gram shingle sets are identical, or when
the smaller set has at least `min_shingles` shingles and either the Jaccard similarity is
>= `jaccard` or at least `containment` of the smaller set occurs in the other one (one text
embedded in the other, e.g. a user prompt that pastes a benchmark question, or a benchmark item
wrapped in a template). Words are `\\w+` runs of the casefolded text, so tokenisation spacing and
punctuation do not hide a match. The size floor exists because short questions that share an opening
reach Jaccard 0.5 without being the same request.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from scipy import sparse

_WORD = re.compile(r"\w+")


def canonical_text(text: str) -> str:
    """Casefolded text with runs of whitespace collapsed to one space and ends stripped."""
    return " ".join(text.casefold().split())


def text_hash(text: str) -> str:
    """Hex SHA-256 of canonical_text(text): the key for exact duplicates and exclusion lists."""
    return hashlib.sha256(canonical_text(text).encode("utf-8")).hexdigest()


def word_shingles(text: str, n: int = 3) -> set[str]:
    """Set of word n-grams of the casefolded text. A text with fewer than n words (but at least
    one) yields one shingle made of all its words; an empty text yields the empty set."""
    words = _WORD.findall(text.casefold())
    if not words:
        return set()
    if len(words) < n:
        return {" ".join(words)}
    return {" ".join(words[i : i + n]) for i in range(len(words) - n + 1)}


@dataclass(frozen=True)
class NearDupParams:
    """Thresholds of the near-duplicate rule (values live in the dataset config)."""

    shingle_words: int = 3
    jaccard: float = 0.5
    containment: float = 0.8
    min_shingles: int = 8


@dataclass(frozen=True)
class Match:
    """A near-duplicate pair: index into the query list, index into the reference list (or into the
    same list for self-matching, with ref > query), and the two similarity scores."""

    query: int
    ref: int
    jaccard: float
    containment: float


def _shingle_matrices(
    groups: Sequence[Sequence[str]], n: int
) -> tuple[list[sparse.csr_matrix], list[np.ndarray]]:
    vocab: dict[str, int] = {}
    mats, sizes = [], []
    for texts in groups:
        indptr, indices = [0], []
        for text in texts:
            cols = sorted({vocab.setdefault(s, len(vocab)) for s in word_shingles(text, n)})
            indices.extend(cols)
            indptr.append(len(indices))
        mats.append((np.asarray(indptr, dtype=np.int64), np.asarray(indices, dtype=np.int64)))
        sizes.append(np.diff(np.asarray(indptr, dtype=np.int64)))
    out = []
    for indptr, indices in mats:
        data = np.ones(len(indices), dtype=np.int32)
        out.append(
            sparse.csr_matrix((data, indices, indptr), shape=(len(indptr) - 1, max(len(vocab), 1)))
        )
    return out, sizes


def near_duplicates(
    queries: Sequence[str],
    references: Sequence[str] | None = None,
    params: NearDupParams | None = None,
    chunk_size: int = 1000,
) -> list[Match]:
    """Return every near-duplicate pair between queries and references (module docstring rule).

    With references=None the queries are matched against each other and only pairs with
    ref > query are returned. Texts with identical shingle sets always match, whatever their size;
    texts without any word never match. Computation is a chunked sparse product of binary shingle
    matrices, so memory is bounded by the number of shingle-sharing pairs per chunk.
    """
    p = params or NearDupParams()
    self_match = references is None
    groups = [queries] if self_match else [queries, references]
    mats, sizes = _shingle_matrices(groups, p.shingle_words)
    q_mat, q_size = mats[0], sizes[0]
    r_mat, r_size = (mats[0], sizes[0]) if self_match else (mats[1], sizes[1])
    r_t = r_mat.T.tocsr()
    found: list[Match] = []
    for start in range(0, q_mat.shape[0], chunk_size):
        block = (q_mat[start : start + chunk_size] @ r_t).tocoo()
        rows = block.row.astype(np.int64) + start
        cols = block.col.astype(np.int64)
        inter = block.data.astype(np.float64)
        if self_match:
            keep = cols > rows
            rows, cols, inter = rows[keep], cols[keep], inter[keep]
        a, b = q_size[rows], r_size[cols]
        jac = inter / (a + b - inter)
        smaller = np.minimum(a, b)
        cont = inter / np.maximum(smaller, 1)
        similar = (jac >= p.jaccard) | (cont >= p.containment)
        hit = (jac >= 1.0) | ((smaller >= p.min_shingles) & similar)
        found.extend(
            Match(int(r), int(c), float(j), float(k))
            for r, c, j, k in zip(rows[hit], cols[hit], jac[hit], cont[hit], strict=True)
        )
    found.sort(key=lambda m: (m.query, m.ref))
    return found


def best_containment(
    queries: Sequence[str],
    references: Sequence[str],
    shingle_words: int = 3,
    chunk_size: int = 1000,
) -> np.ndarray:
    """Return, for every query, the largest share of its own shingles found in any single reference
    (0 for a query without words). Used for template-level overlap, where name substitutions keep
    Jaccard low but most of a template's word n-grams survive."""
    (q_mat, r_mat), (q_size, _) = _shingle_matrices([queries, references], shingle_words)
    best = np.zeros(q_mat.shape[0], dtype=np.float64)
    r_t = r_mat.T.tocsr()
    for start in range(0, q_mat.shape[0], chunk_size):
        inter = (q_mat[start : start + chunk_size] @ r_t).max(axis=1).toarray().ravel()
        size = q_size[start : start + chunk_size]
        best[start : start + len(size)] = inter / np.maximum(size, 1)
    return best


def greedy_keep(n: int, pairs: Sequence[tuple[int, int]]) -> list[bool]:
    """Walk items 0..n-1 in order and keep an item unless it is paired with an earlier kept item.
    Returns one bool per item. The order of the items is the priority order."""
    partners: dict[int, list[int]] = {}
    for a, b in pairs:
        lo, hi = min(a, b), max(a, b)
        if lo != hi:
            partners.setdefault(hi, []).append(lo)
    keep = [True] * n
    for i in range(n):
        if any(keep[j] for j in partners.get(i, ())):
            keep[i] = False
    return keep
