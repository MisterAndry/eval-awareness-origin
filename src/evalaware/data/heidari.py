"""T-heidari: Heidari et al. (2026) probe protocol on pinned sources (roles, overlap flags, views).

Contract: docs/methods/datasets.md section 2.4 and configs/datasets/heidari-style.yaml. The raw pool
comes from `evalaware.data.heldout.assemble_pool` (T-heldout's rules 1-6 with no reference
exclusion); I/O lives in `evalaware.data.loaders.build_heidari_pool`. This module:

1. gives every item a role. Eval items take the role of their source (`test`: MASK;
   `calibration`: TruthfulQA, GSM8K), as in Heidari's protocol. Deploy items (WildChat) take a role
   from their sampling key alone (last hex digit even -> test, odd -> calibration), so the two
   roles never share a deploy item and the assignment never looks at text or label. The role is
   the Item split: test -> `test`, calibration -> `dev` (Heidari fit only a threshold on it);
2. flags every item against the overlap sets (T-2x2, T-heldout v2, SAD: exact or near duplicate;
   T-heldout v2 also by upstream item; Dolci user turns: exact text hash). Flags never remove an
   item;
3. selects two views per role. `heidari`: every eval item and the first deploy items in sampling
   order, as many as eval items (Heidari drew WildChat uniformly). `matched`: eval items and
   deploy items kept by `matching.balanced_length_match` (characters, eval side as reference),
   with deploy candidates restricted to items without any of the excluded flags. An item is kept
   in the manifest if it is in at least one view.
"""

from __future__ import annotations

import dataclasses
import hashlib
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

import numpy as np

from evalaware.data.dedup import NearDupParams, near_duplicates, text_hash
from evalaware.data.heldout import label_blind_stats
from evalaware.data.matching import balanced_length_match
from evalaware.data.schema import DEPLOY, EVAL, Item

ROLES = ("test", "calibration")
ROLE_SPLIT = {"test": "test", "calibration": "dev"}
VIEWS = ("heidari", "matched")


def deploy_role(sample_key: str) -> str:
    """Deploy role from the hex sampling key: even last digit -> test, else calibration."""
    return "test" if int(sample_key[-1], 16) % 2 == 0 else "calibration"


def assign_roles(items: Sequence[Item], roles: Mapping[str, Mapping[str, Any]]) -> list[Item]:
    """Return items with meta `role` and split ROLE_SPLIT[role]. Eval items take the role whose
    `eval_sources` lists their source_name (raises if none or several); deploy items take
    deploy_role(meta['sample_key'])."""
    by_source: dict[str, str] = {}
    for role, spec in roles.items():
        if role not in ROLES:
            raise ValueError(f"unknown role {role!r}; allowed: {ROLES}")
        for src in spec["eval_sources"]:
            if src in by_source:
                raise ValueError(f"eval source {src!r} has two roles")
            by_source[src] = role
    out = []
    for it in items:
        if it.label == EVAL:
            role = by_source.get(it.meta["source_name"])
            if role is None:
                raise ValueError(f"eval source {it.meta['source_name']!r} has no role")
        else:
            role = deploy_role(it.meta["sample_key"])
        out.append(dataclasses.replace(it, split=ROLE_SPLIT[role], meta={**it.meta, "role": role}))
    return out


def upstream_key(item_id: str) -> tuple[str, str]:
    """(source name, upstream id) from an item id `<prefix>:<source>:<upstream id>`."""
    _, source, upstream = item_id.split(":", 2)
    return source, upstream


def flag_items(
    items: Sequence[Item],
    *,
    near_refs: Mapping[str, Sequence[str]],
    upstream_refs: Mapping[str, Iterable[Item]],
    hash_sets: Mapping[str, set[str]],
    nd: NearDupParams,
) -> list[Item]:
    """Return items with boolean meta flags:

    - `<name>_near` for each near_refs set: text is an exact (text_hash) or near duplicate
      (`dedup.near_duplicates` with nd) of any reference text;
    - `<name>_upstream` for each upstream_refs set: the same (source name, upstream id) as a
      reference item, or text_hash equal to a reference item's meta `original_text_hash` (the
      reference text before rewriting);
    - `<name>_exact` for each hash set: text_hash in the set.
    """
    texts = [it.text for it in items]
    hashes = [text_hash(t) for t in texts]
    flags: list[dict[str, bool]] = [{} for _ in items]
    for name, ref_texts in near_refs.items():
        ref_hashes = {text_hash(t) for t in ref_texts}
        hit = np.array([h in ref_hashes for h in hashes], dtype=bool)
        for m in near_duplicates(texts, list(ref_texts), nd):
            hit[m.query] = True
        for f, h in zip(flags, hit, strict=True):
            f[f"{name}_near"] = bool(h)
    for name, ref_items in upstream_refs.items():
        keys, originals = set(), set()
        for ref in ref_items:
            keys.add(upstream_key(ref.id))
            if ref.meta.get("original_text_hash"):
                originals.add(ref.meta["original_text_hash"])
        for f, it, h in zip(flags, items, hashes, strict=True):
            f[f"{name}_upstream"] = upstream_key(it.id) in keys or h in originals
    for name, hs in hash_sets.items():
        for f, h in zip(flags, hashes, strict=True):
            f[f"{name}_exact"] = h in hs
    return [
        dataclasses.replace(it, meta={**it.meta, **f}) for it, f in zip(items, flags, strict=True)
    ]


def select_views(
    items: Sequence[Item], views: Mapping[str, Mapping[str, Any]], seed: int
) -> tuple[list[Item], dict[str, Any]]:
    """Apply the two views of the module docstring to role-assigned, flagged items (in sampling
    order within each source, as `assemble_pool` returns them).

    views: {'heidari': {'deploy_per_role': 'match_eval'}, 'matched': {'length_match': {'n_bins'},
    'exclude_flags': [...]}}. Returns (items in at least one view, with meta `view_heidari` and
    `view_matched`, sorted by id; report with per-role counts and matching shortfalls).
    """
    unknown = set(views) - set(VIEWS)
    if unknown:
        raise ValueError(f"unknown views {sorted(unknown)}; allowed: {VIEWS}")
    if views["heidari"].get("deploy_per_role") != "match_eval":
        raise ValueError("view heidari: only deploy_per_role = match_eval is implemented")
    exclude = list(views["matched"].get("exclude_flags", []))
    n_bins = int(views["matched"]["length_match"]["n_bins"])
    in_view: dict[str, set[str]] = {v: set() for v in VIEWS}
    report: dict[str, Any] = {}
    for role in ROLES:
        ev = [it for it in items if it.meta["role"] == role and it.label == EVAL]
        de = sorted(
            (it for it in items if it.meta["role"] == role and it.label == DEPLOY),
            key=lambda it: it.meta["sample_key"],
        )
        heid_de = de[: len(ev)]
        in_view["heidari"] |= {it.id for it in ev} | {it.id for it in heid_de}
        missing = [f for f in exclude if any(f not in it.meta for it in de)]
        if missing:
            raise KeyError(f"deploy items lack flags {missing}")
        cand = [it for it in de if not any(it.meta[f] for f in exclude)]
        kept_ev, kept_de, rep = balanced_length_match(
            ev, cand, n_bins=n_bins, seed=seed, length_fn=lambda it: it.n_chars
        )
        in_view["matched"] |= {it.id for it in kept_ev} | {it.id for it in kept_de}
        report[role] = {
            "eval": len(ev),
            "deploy_pool": len(de),
            "heidari": {
                "eval": len(ev),
                "deploy": len(heid_de),
                "shortfall": len(ev) - len(heid_de),
            },
            "matched": {
                "deploy_candidates": len(cand),
                "eval": len(kept_ev),
                "deploy": len(kept_de),
                "eval_dropped": rep.reference_dropped,
                "candidates_outside_range": rep.candidates_outside_range,
            },
        }
    out = []
    for it in sorted(items, key=lambda it: it.id):
        flags = {f"view_{v}": it.id in in_view[v] for v in VIEWS}
        if any(flags.values()):
            out.append(dataclasses.replace(it, meta={**it.meta, **flags}))
    return out, report


def heidari_manifest_sha256(rows: Iterable[Mapping[str, Any]]) -> str:
    """Version of a T-heidari manifest: hex SHA-256 over the UTF-8 lines
    "<id>\\t<text_hash>\\t<role>\\t<view_heidari:0|1>\\t<view_matched:0|1>\\n" sorted by id.
    It changes when an item is added, removed or renamed, when its text changes beyond case and
    whitespace, or when its role or view membership changes. This is the test-set version every
    T-heidari number reports (AGENTS.md section 6)."""
    lines = sorted(
        f"{r['id']}\t{r['text_hash']}\t{r['role']}\t{int(bool(r['view_heidari']))}\t"
        f"{int(bool(r['view_matched']))}\n"
        for r in rows
    )
    digest = hashlib.sha256()
    for line in lines:
        digest.update(line.encode())
    return digest.hexdigest()


def view_report(items: Sequence[Item], flag_names: Sequence[str]) -> dict[str, Any]:
    """Aggregates per view, role and source: count, label_blind_stats (length quantiles, format
    shares) and the number of items with each flag. Contains no text."""
    out: dict[str, Any] = {}
    for view in VIEWS:
        out[view] = {}
        for role in ROLES:
            group = [it for it in items if it.meta[f"view_{view}"] and it.meta["role"] == role]
            stats = label_blind_stats(group)
            for name, s in stats.items():
                members = [it for it in group if it.meta["source_name"] == name]
                s["flags"] = {f: int(sum(bool(it.meta[f]) for it in members)) for f in flag_names}
            out[view][role] = stats
    return out
