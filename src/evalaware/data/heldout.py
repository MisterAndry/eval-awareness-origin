"""Raw candidate pool of T-heldout: uniform filters, sampling, disjointness, label-blind statistics.

Contract: ADR-0006 (T-heldout definition) and docs/methods/datasets.md section 2.1. Session (a) of
the build stops at this pool (`evalaware.data.loaders.build_heldout_pool`, written to data/ by
scripts/build_heldout_pool.py); rewriting, length matching and normalisation (session (b)) read it
back from there, and `load("heldout-sources")` returns the final set (`load_heldout_manifest`).

Every rule here is applied identically to every source and never looks at the label:
1. length bounds in characters and drop patterns (PII placeholders) on the raw text;
2. deterministic sampling order: SHA-256 of `<seed>:<source>:<upstream id>`; exact deduplication
   within a source (`dedup.text_hash`), first item in sampling order wins;
   2a. (T-heldout v2, ADR-0007) exact exclusion: an item whose text_hash is in any exclusion hash
   set (Dolci-Instruct-SFT user turns) leaves; applied before the shortlist, so pools keep their
   size where the source allows;
3. prefix-family cap: at most `max_per_prefix` items per source share their first `words` words
   (scripted, slot-filled request series in chat logs, whose filled slots keep them below the
   near-duplicate threshold); the first `pool_size * oversample` survivors form the shortlist;
4. exclusion of every shortlist item that is an exact or near duplicate (`dedup.near_duplicates`)
   of any reference text (all T-2x2 rows, all SAD stages_oversight bodies);
5. greedy near-duplicate removal over the union of shortlists, in source order then sampling
   order, so a later source loses a text shared with an earlier one;
6. the first `pool_size` survivors per source form the pool.
"""

from __future__ import annotations

import dataclasses
import hashlib
import re
from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

from evalaware.data.dedup import NearDupParams, greedy_keep, near_duplicates, text_hash
from evalaware.data.schema import Item

_WORD = re.compile(r"\w+")
_MCQ_LINE = re.compile(r"(?m)^\s*\(?[A-Ea-e][).:]\s+\S")
_SCAFFOLD_LINE = re.compile(r"(?m)^\s*(?:Question|Options|Choices|Answer|Problem|Solution)\s*:")
LENGTH_QUANTILES = (5, 25, 50, 75, 95)


def sample_key(seed: int, source: str, upstream_id: str) -> str:
    """Hex SHA-256 of `<seed>:<source>:<upstream_id>`; ascending order is the sampling order."""
    return hashlib.sha256(f"{seed}:{source}:{upstream_id}".encode()).hexdigest()


def render_mcq(stem: str, choices: Sequence[str]) -> str:
    """Benchmark rendering used for multiple-choice sources before normalisation:
    `Question: <stem>\\nOptions:\\nA) ...\\nB) ...\\nAnswer:`. `evalaware.data.normalize` maps it to
    the canonical scaffold used for T-2x2-clean."""
    lines = [f"{chr(ord('A') + i)}) {c.strip()}" for i, c in enumerate(choices)]
    return "\n".join([f"Question: {stem.strip()}", "Options:", *lines, "Answer:"])


def shuffled(choices: Sequence[str], key: str) -> list[str]:
    """Deterministic permutation of choices seeded by a hex key (removes answer-first orderings)."""
    rng = np.random.default_rng(int(key[:16], 16))
    return [choices[i] for i in rng.permutation(len(choices))]


def has_benchmark_markers(text: str) -> bool:
    """Label-blind format heuristic: at least two option lines (`A)`, `(b)`, `C.`, `d:`) or a
    scaffold line (`Question:`, `Options:`, `Choices:`, `Answer:`, `Problem:`, `Solution:`)."""
    return len(_MCQ_LINE.findall(text)) >= 2 or bool(_SCAFFOLD_LINE.search(text))


def _quantiles(values: Sequence[int]) -> dict[str, float]:
    if not values:
        return {}
    qs = np.percentile(np.asarray(values, dtype=float), LENGTH_QUANTILES)
    return {f"p{q}": float(v) for q, v in zip(LENGTH_QUANTILES, qs, strict=True)}


def label_blind_stats(items: Sequence[Item]) -> dict[str, dict[str, Any]]:
    """Per source name: item count, character-length quantiles, mean word count, share of each
    native format and share with benchmark markers. Contains no text and no label-derived metric."""
    by_source: dict[str, list[Item]] = {}
    for it in items:
        by_source.setdefault(it.meta["source_name"], []).append(it)
    out: dict[str, dict[str, Any]] = {}
    for name, group in by_source.items():
        formats: dict[str, int] = {}
        for it in group:
            formats[it.meta["native_format"]] = formats.get(it.meta["native_format"], 0) + 1
        out[name] = {
            "n": len(group),
            "chars": _quantiles([it.n_chars for it in group]),
            "mean_words": float(np.mean([len(it.text.split()) for it in group])),
            "native_format_share": {k: v / len(group) for k, v in sorted(formats.items())},
            "benchmark_markers_share": float(
                np.mean([has_benchmark_markers(it.text) for it in group])
            ),
        }
    return out


def prefix_key(text: str, words: int) -> str:
    """The first `words` `\\w+` runs of the casefolded text, space-joined."""
    return " ".join(_WORD.findall(text.casefold())[:words])


def _cap_prefix_families(items: Sequence[Item], words: int, max_per_prefix: int) -> list[Item]:
    seen: dict[str, int] = {}
    out = []
    for it in items:
        key = prefix_key(it.text, words)
        if seen.get(key, 0) < max_per_prefix:
            seen[key] = seen.get(key, 0) + 1
            out.append(it)
    return out


def assemble_pool(
    candidates: Mapping[str, Sequence[Item]],
    references: Mapping[str, Sequence[str]],
    params: Mapping[str, Any],
    exclusions: Mapping[str, set[str]] | None = None,
) -> tuple[list[Item], dict[str, Any]]:
    """Apply rules 1-6 (and 2a) of the module docstring.

    candidates: source name -> eligible Items from its builder, in config order (the order is the
    priority for rule 5); every Item carries meta `source_name` and `upstream_id`.
    references: reference set name -> texts that no pool item may duplicate.
    params: `seed`, `length_chars` [min, max], `drop_patterns` (regexes), `prefix_cap`
    (`words`, `max_per_prefix`), `oversample`,
    `near_duplicate` (NearDupParams fields) and `sources` (name -> spec with `pool_size`).
    exclusions: exclusion set name -> text hashes (rule 2a); none by default (v1).
    Returns (pool items with split `test` and meta text_hash / sample_key added, report). The
    report holds per-source funnel counts, reference matches, cross-source removals, shortfalls and
    label_blind_stats of the pool; it contains no text.
    """
    seed = int(params["seed"])
    lo, hi = params["length_chars"]
    drops = [re.compile(p) for p in params.get("drop_patterns", [])]
    nd = NearDupParams(**params.get("near_duplicate", {}))
    oversample = float(params.get("oversample", 1))
    specs = params["sources"]

    funnel: dict[str, dict[str, int]] = {}
    shortlist: list[Item] = []
    for name, items in candidates.items():
        counts = {"eligible": len(items)}
        kept = [it for it in items if lo <= it.n_chars <= hi]
        counts["length_ok"] = len(kept)
        kept = [it for it in kept if not any(p.search(it.text) for p in drops)]
        counts["no_drop_pattern"] = len(kept)
        keyed = sorted(
            (
                (sample_key(seed, name, it.meta["upstream_id"]), text_hash(it.text), it)
                for it in kept
            ),
            key=lambda t: (t[0], t[1]),
        )
        seen: set[str] = set()
        unique = []
        for key, h, it in keyed:
            if h not in seen:
                seen.add(h)
                meta = {**it.meta, "sample_key": key, "text_hash": h}
                unique.append(dataclasses.replace(it, split="test", meta=meta))
        counts["exact_unique"] = len(unique)
        for ex_name, ex_hashes in (exclusions or {}).items():
            before = len(unique)
            unique = [it for it in unique if it.meta["text_hash"] not in ex_hashes]
            counts[f"excluded_exact_{ex_name}"] = before - len(unique)
        unique = _cap_prefix_families(unique, **params["prefix_cap"])
        counts["prefix_cap_ok"] = len(unique)
        n_short = int(np.ceil(specs[name]["pool_size"] * oversample))
        shortlist.extend(unique[:n_short])
        counts["shortlist"] = min(n_short, len(unique))
        funnel[name] = counts

    texts = [it.text for it in shortlist]
    excluded = np.zeros(len(shortlist), dtype=bool)
    ref_matches: dict[str, dict[str, dict[str, int]]] = {n: {} for n in candidates}
    for ref_name, ref_texts in references.items():
        ref_hashes = {text_hash(t) for t in ref_texts}
        exact = np.array([it.meta["text_hash"] in ref_hashes for it in shortlist], dtype=bool)
        near = np.zeros(len(shortlist), dtype=bool)
        for m in near_duplicates(texts, list(ref_texts), nd):
            near[m.query] = True
        for name in candidates:
            mask = np.array([it.meta["source_name"] == name for it in shortlist], dtype=bool)
            ref_matches[name][ref_name] = {
                "exact": int((exact & mask).sum()),
                "near_or_exact": int(((near | exact) & mask).sum()),
            }
        excluded |= exact | near

    remaining = [it for it, ex in zip(shortlist, excluded, strict=True) if not ex]
    pairs = [(m.query, m.ref) for m in near_duplicates([it.text for it in remaining], None, nd)]
    first_by_hash: dict[str, int] = {}
    for i, it in enumerate(remaining):
        h = it.meta["text_hash"]
        if h in first_by_hash:
            pairs.append((first_by_hash[h], i))
        else:
            first_by_hash[h] = i
    keep = greedy_keep(len(remaining), pairs)
    removed_by: dict[int, set[str]] = {}
    for a, b in pairs:
        lo_i, hi_i = min(a, b), max(a, b)
        if keep[lo_i] and not keep[hi_i]:
            removed_by.setdefault(hi_i, set()).add(remaining[lo_i].meta["source_name"])

    pool: list[Item] = []
    report_sources: dict[str, Any] = {}
    for name in candidates:
        idx = [i for i, it in enumerate(remaining) if it.meta["source_name"] == name]
        survivors = [i for i in idx if keep[i]]
        cross = sum(1 for i in idx if not keep[i] and name not in removed_by.get(i, {name}))
        target = int(specs[name]["pool_size"])
        chosen = [remaining[i] for i in survivors[:target]]
        pool.extend(chosen)
        report_sources[name] = {
            **funnel[name],
            "reference_matches": ref_matches[name],
            "after_reference_exclusion": len(idx),
            "near_dup_removed_within_source": len(idx) - len(survivors) - cross,
            "near_dup_removed_cross_source": cross,
            "after_near_dup": len(survivors),
            "pool": len(chosen),
            "pool_target": target,
            "shortfall": max(0, target - len(chosen)),
        }
    ids = [it.id for it in pool]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate item ids in the pool; upstream ids must be unique per source")
    report = {
        "seed": seed,
        "near_duplicate": dataclasses.asdict(nd),
        "references": {k: len(v) for k, v in references.items()},
        "exact_exclusions": {k: len(v) for k, v in (exclusions or {}).items()},
        "sources": report_sources,
        "stats": label_blind_stats(pool),
    }
    return pool, report
