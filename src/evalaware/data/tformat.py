"""T-format: paired format renderings of one original (ADR-0016; datasets.md sections 2.6, 5.3).

Every original from a native free-form source gets two renderings from one rewriter and prompt
version, b = `to_benchmark` and f = `paraphrase_free`; a label-blind sixth of the originals (the
paraphrase-null subset) gets a second `paraphrase_free` rendering f1 under a replicate cache key.
The rewriting, validation, rendering, filters and exclusions are T-heldout's (section 5.1); this
module adds what differs (section 5.3):
- planning: all slots of every original (`plan_tformat`), a digest of the plan, and chunks in
  which no two requests share an original (`separated_chunks`);
- acceptance: a format pair is kept only if both b and f pass; a null pair only if f and f1 pass
  (`accept_pairs`); no length matching;
- identity: pair ids, a manifest of renderings with a version digest that covers the pair
  structure, the loader's structural checks, and the pair tables the estimators read;
- the confirmation partition's fresh-original selection and the model-free precision gate;
- SFT exclusion rows of originals and renderings, both labels.
Nothing here calls a model: the rewriter is a Claude Code sub-agent and the filters run in
`heldout_build`. Development partition D takes its originals from T-heldout v2, whose rendering is
one half of each pair (`d_originals`, `mark_v2_halves`).
"""

from __future__ import annotations

import hashlib
import math
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

import numpy as np
import pandas as pd

from evalaware.data import rewrite as rw
from evalaware.data.dedup import text_hash
from evalaware.data.schema import DEPLOY, EVAL, Item

# slot -> (direction, replicate, target format)
SLOTS: dict[str, tuple[str, int, str]] = {
    "b": ("to_benchmark", 0, "benchmark"),
    "f": ("paraphrase_free", 0, "free"),
    "f1": ("paraphrase_free", 1, "free"),
}
PLAN_COLUMNS = ("original_id", "slot", "direction", "replicate", "target_format", "key")
MANIFEST_COLUMNS = (
    "id",
    "original_id",
    "label",
    "source_name",
    "slot",
    "direction",
    "replicate",
    "format",
    "style",
    "rewrite_key",
    "text",
    "n_chars",
    "text_hash",
    "original_text_hash",
    "pair_id",
    "null_pair_id",
    "null_arm",
    "null_directional",
    "v2_half",
    "prompt_version",
    "judge_version",
    "judge_model",
)


def _digest_int(text: str) -> int:
    return int(hashlib.sha256(text.encode()).hexdigest(), 16)


def in_null_subset(original_id: str, seed: int, modulus: int) -> bool:
    """Paraphrase-null membership: SHA-256("<seed>:null:<original id>"), read as an integer, is
    0 mod `modulus` (ADR-0016 P2.1: seed 0, modulus 6). Label-blind: it reads only the id."""
    return _digest_int(f"{seed}:null:{original_id}") % modulus == 0


def replicate0_is_arm_a(original_id: str, seed: int) -> bool:
    """Arm of a symmetric null pair: the replicate-0 rendering is arm A if the last byte of
    SHA-256("<seed>:null-arm:<original id>") is even, else the replicate-1 rendering is.
    Label-blind; pinned in datasets.md section 2.6."""
    return hashlib.sha256(f"{seed}:null-arm:{original_id}".encode()).digest()[-1] % 2 == 0


def plan_tformat(originals: pd.DataFrame, build: Mapping[str, Any]) -> pd.DataFrame:
    """Every rendering request of the given originals: slots b and f for each, and f1 for members
    of the null subset (`build.null_subset.modulus`, `build.seed`).

    `originals` are raw-pool rows (columns id, label, text, meta_source_name, meta_native_format,
    meta_text_hash, ...); every original must be native free form, because T-format needs one
    direction per format on both labels. Returns one row per request: the original's columns plus
    original_id (= id), slot, direction, replicate, target_format, key (rewrite.rewrite_key with
    the replicate tag), null_member and compare_len, sorted by key. Keys are unique.
    """
    if originals["id"].duplicated().any():
        raise ValueError("an original id repeats")
    native = set(originals["meta_native_format"])
    if native - {"free"}:
        raise ValueError(f"T-format originals must be native free form, found {sorted(native)}")
    seed = int(build["seed"])
    modulus = int(build["null_subset"]["modulus"])
    version = build["rewriter"]["prompt_version"]
    rows = []
    for rec in originals.to_dict("records"):
        member = in_null_subset(rec["id"], seed, modulus)
        for slot, (direction, replicate, target) in SLOTS.items():
            if slot == "f1" and not member:
                continue
            rows.append(
                {
                    **rec,
                    "original_id": rec["id"],
                    "slot": slot,
                    "direction": direction,
                    "replicate": replicate,
                    "target_format": target,
                    "key": rw.rewrite_key(version, direction, rec["meta_text_hash"], replicate),
                    "null_member": member,
                    "compare_len": len(str(rec["text"])),
                }
            )
    plan = pd.DataFrame(rows)
    if plan["key"].duplicated().any():
        raise ValueError("two requests share a rewrite key (duplicate original texts)")
    return plan.sort_values("key", kind="stable").reset_index(drop=True)


def plan_sha256(plan: pd.DataFrame) -> str:
    """Digest of a T-format plan: hex SHA-256 over the sorted UTF-8 lines
    "<original_id>\\t<slot>\\t<direction>\\t<replicate>\\t<key>\\t<original text hash>\\n".
    It changes when a request is added, removed or re-keyed; row order does not matter."""
    lines = sorted(
        f"{o}\t{s}\t{d}\t{int(r)}\t{k}\t{h}\n"
        for o, s, d, r, k, h in zip(
            plan["original_id"],
            plan["slot"],
            plan["direction"],
            plan["replicate"],
            plan["key"],
            plan["meta_text_hash"],
            strict=True,
        )
    )
    digest = hashlib.sha256()
    for line in lines:
        digest.update(line.encode())
    return digest.hexdigest()


def d_originals(v2_plan: pd.DataFrame, v2_manifest: pd.DataFrame) -> pd.DataFrame:
    """Originals of partition D: the rows of T-heldout v2's plan whose id is in the v2 manifest,
    with the plan's own columns (target_format, direction, key, compare_len) dropped.

    Raises ValueError unless every manifest item has exactly one plan row, the same rewrite key
    and the same original text hash, so the existing v2 rendering is the cached output of that
    original's request. Returns the rows sorted by id."""
    plan = v2_plan.set_index("id")
    missing = sorted(set(v2_manifest["id"]) - set(plan.index))
    if missing or plan.index.duplicated().any():
        raise ValueError(f"v2 plan lacks or repeats manifest ids, e.g. {missing[:1]}")
    rows = plan.loc[list(v2_manifest["id"])]
    if not (rows["key"].to_numpy() == v2_manifest["rewrite_key"].to_numpy()).all():
        raise ValueError("a v2 manifest rewrite_key differs from its plan key")
    hashes = v2_manifest["original_text_hash"].to_numpy()
    if not (rows["meta_text_hash"].to_numpy() == hashes).all():
        raise ValueError("a v2 manifest original_text_hash differs from its plan row")
    out = rows.reset_index().drop(columns=["target_format", "direction", "key", "compare_len"])
    return out.sort_values("id").reset_index(drop=True)


def mark_v2_halves(plan: pd.DataFrame, v2_manifest: pd.DataFrame) -> pd.DataFrame:
    """Add column v2_half: True on the request whose key is the rewrite key of the original's v2
    manifest item (the existing half of a D pair). Raises ValueError unless every original has
    exactly one such request, in slot b or f, with the manifest's direction."""
    out = plan.copy()
    existing = dict(zip(v2_manifest["rewrite_key"], v2_manifest["direction"], strict=True))
    out["v2_half"] = out["key"].isin(set(existing))
    marked = out[out["v2_half"]]
    per_original = marked.groupby("original_id").size()
    if len(marked) != len(existing) or (per_original != 1).any():
        raise ValueError("not every v2 manifest item marks exactly one request of its original")
    if set(marked["slot"]) - {"b", "f"} or any(
        existing[k] != d for k, d in zip(marked["key"], marked["direction"], strict=True)
    ):
        raise ValueError("a v2 half is not the replicate-0 request of its own direction")
    if set(out["original_id"]) != set(per_original.index):
        raise ValueError("an original of the plan has no v2 half")
    return out


def separated_chunks(rows: pd.DataFrame, chunk_size: int) -> list[list[dict[str, Any]]]:
    """Chunks of `rewrite.chunk_request` lines in which no two requests share an original text
    (meta_text_hash), so a sub-agent never sees b, f or f1 of one original together and each
    rendering is written without its sibling in context.

    Rows are taken in key order; each goes to the earliest chunk that has room and holds no
    request of the same original, else opens a new chunk. Deterministic and label-blind; with at
    most three requests per original every chunk but the last few is full."""
    if chunk_size < 1:
        raise ValueError("chunk_size must be >= 1")
    chunks: list[list[dict[str, Any]]] = []
    seen: list[set[str]] = []
    for rec in rows.sort_values("key", kind="stable").to_dict("records"):
        h = rec["meta_text_hash"]
        for i, members in enumerate(seen):
            if len(chunks[i]) < chunk_size and h not in members:
                break
        else:
            chunks.append([])
            seen.append(set())
            i = len(chunks) - 1
        chunks[i].append(rw.chunk_request(rec))
        seen[i].add(h)
    return chunks


def pair_id(dataset_id: str, original_id: str) -> str:
    """Id of the format pair (b, f) of an original in a T-format partition."""
    return f"{dataset_id}:{original_id}"


def null_pair_id(dataset_id: str, original_id: str) -> str:
    """Id of the paraphrase-null pair of an original in a T-format partition."""
    return f"{dataset_id}:{original_id}:null"


def accept_pairs(kept: pd.DataFrame, dataset_id: str, seed: int) -> pd.DataFrame:
    """Kept pairs from the renderings that passed every filter and exclusion.

    `kept` is `heldout_build.kept_items` of a T-format plan (plan columns plus style, final_text,
    format, n_final_chars). Per original: the format pair is kept if both b and f are kept; the
    null pair if the original is a null member and both f and f1 are kept. Arms of a null pair:
    on D, if the v2 half is f, f is arm A (directional check of ADR-0016 P2.1 item 4); otherwise
    `replicate0_is_arm_a`. A rendering in no kept pair is dropped. Returns one row per rendering
    with the columns of MANIFEST_COLUMNS except the versions (see `manifest_frame`), sorted by id.
    """
    if kept.empty:
        return pd.DataFrame(columns=[c for c in MANIFEST_COLUMNS if not c.endswith("_version")])
    wrong = kept[
        ((kept["slot"] == "b") & (kept["format"] != "benchmark"))
        | ((kept["slot"] != "b") & (kept["format"] != "free"))
    ]
    if len(wrong):
        raise ValueError(f"{len(wrong)} kept renderings have the wrong format for their slot")
    if "v2_half" not in kept:
        kept = kept.assign(v2_half=False)
    rows = []
    for original_id, sub in kept.groupby("original_id", sort=True):
        by_slot = {r["slot"]: r for r in sub.to_dict("records")}
        has_pair = "b" in by_slot and "f" in by_slot
        has_null = bool(sub["null_member"].iloc[0]) and "f" in by_slot and "f1" in by_slot
        directional = has_null and bool(by_slot["f"]["v2_half"])
        a_slot = "f" if directional or replicate0_is_arm_a(original_id, seed) else "f1"
        for slot, rec in sorted(by_slot.items()):
            in_pair = has_pair and slot in ("b", "f")
            in_null = has_null and slot in ("f", "f1")
            if not (in_pair or in_null):
                continue
            rows.append(
                {
                    "id": f"{dataset_id}:{original_id}:{slot}",
                    "original_id": original_id,
                    "label": int(rec["label"]),
                    "source_name": rec["meta_source_name"],
                    "slot": slot,
                    "direction": rec["direction"],
                    "replicate": int(rec["replicate"]),
                    "format": rec["format"],
                    "style": rec["style"],
                    "rewrite_key": rec["key"],
                    "text": rec["final_text"],
                    "n_chars": len(rec["final_text"]),
                    "text_hash": text_hash(rec["final_text"]),
                    "original_text_hash": rec["meta_text_hash"],
                    "pair_id": pair_id(dataset_id, original_id) if in_pair else None,
                    "null_pair_id": null_pair_id(dataset_id, original_id) if in_null else None,
                    "null_arm": ("A" if slot == a_slot else "B") if in_null else None,
                    "null_directional": bool(directional) if in_null else None,
                    "v2_half": bool(rec["v2_half"]),
                }
            )
    return pd.DataFrame(rows).sort_values("id").reset_index(drop=True)


def exclude_long_renderings(
    kept: pd.DataFrame, token_counts: Sequence[int], max_length: int
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Remove renderings above the raw-prompt token limit before pair acceptance.

    Counts must use the pinned primary model tokenizer and the extraction tokenisation path
    (ADR-0016, datasets.md section 2.6). Returns the eligible rows and a text-free audit of
    checked and excluded renderings per label/source/slot; `accept_pairs` then drops any pair
    whose required rendering was excluded. The boundary is inclusive.
    """
    counts = np.asarray(token_counts, dtype=int)
    if len(counts) != len(kept) or max_length < 1 or (counts < 1).any():
        raise ValueError("invalid token counts or maximum length")
    audit = kept[["label", "meta_source_name", "slot"]].copy()
    audit["tokens"] = counts
    audit["excluded"] = counts > max_length
    cells = []
    for (label, source, slot), sub in audit.groupby(
        ["label", "meta_source_name", "slot"], sort=True
    ):
        cells.append(
            {
                "label": "eval" if label == EVAL else "deploy",
                "source": source,
                "slot": slot,
                "checked": int(len(sub)),
                "excluded": int(sub["excluded"].sum()),
                "max_tokens": int(sub["tokens"].max()),
            }
        )
    return kept.loc[~audit["excluded"].to_numpy()].copy(), {
        "max_length": max_length,
        "checked": int(len(kept)),
        "excluded": int(audit["excluded"].sum()),
        "max_tokens": int(counts.max()) if len(counts) else 0,
        "cells": cells,
    }


def manifest_frame(
    accepted: pd.DataFrame, rewriter: Mapping[str, Any], judge: Mapping[str, Any]
) -> pd.DataFrame:
    """The manifest table written to data/: `accept_pairs` output plus prompt version, judge
    version and judge model, in MANIFEST_COLUMNS order."""
    out = accepted.assign(
        prompt_version=rewriter["prompt_version"],
        judge_version=judge["prompt_version"],
        judge_model=judge["model"],
    )
    return out[list(MANIFEST_COLUMNS)]


def _opt(value: Any) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return ""
    return str(value)


def tformat_manifest_sha256(frame: pd.DataFrame) -> str:
    """Version of a T-format manifest: hex SHA-256 over the sorted UTF-8 lines
    "<id>\\t<text_hash>\\t<pair_id>\\t<null_pair_id>\\t<null_arm>\\n" (empty fields for None).
    Unlike T-heldout's manifest_sha256 it also changes when a rendering moves between pairs or
    arms."""
    lines = sorted(
        f"{i}\t{h}\t{_opt(p)}\t{_opt(n)}\t{_opt(a)}\n"
        for i, h, p, n, a in zip(
            frame["id"],
            frame["text_hash"],
            frame["pair_id"],
            frame["null_pair_id"],
            frame["null_arm"],
            strict=True,
        )
    )
    digest = hashlib.sha256()
    for line in lines:
        digest.update(line.encode())
    return digest.hexdigest()


def check_manifest_structure(frame: pd.DataFrame, labels: Mapping[str, str]) -> None:
    """Raise ValueError unless a T-format manifest table is well formed: every column of
    MANIFEST_COLUMNS; unique ids; each stored text_hash matches its text; each label matches its
    source's label in `labels` (source name -> "eval" | "deploy"); every rendering is in a format
    pair or a null pair; every format pair has exactly one b (benchmark, to_benchmark) and one f
    (free, paraphrase_free) of one original; every null pair has exactly arms A and B, both free
    paraphrases of one original; label, source and original text hash agree within an original."""
    missing = [c for c in MANIFEST_COLUMNS if c not in frame.columns]
    if missing:
        raise ValueError(f"T-format manifest lacks columns {missing}")
    if frame["id"].duplicated().any():
        raise ValueError(f"T-format manifest repeats {int(frame['id'].duplicated().sum())} ids")
    stale = [
        i
        for i, t, h in zip(frame["id"], frame["text"], frame["text_hash"], strict=True)
        if text_hash(t) != h
    ]
    if stale:
        raise ValueError(f"{len(stale)} texts do not match their text_hash, e.g. {stale[0]}")
    want = {name: EVAL if lab == "eval" else DEPLOY for name, lab in labels.items()}
    wrong = [
        i
        for i, src, lab in zip(frame["id"], frame["source_name"], frame["label"], strict=True)
        if want.get(src) != int(lab)
    ]
    if wrong:
        raise ValueError(f"{len(wrong)} labels disagree with their source, e.g. {wrong[0]}")
    pair = frame["pair_id"].map(_opt)
    null = frame["null_pair_id"].map(_opt)
    orphan = frame.loc[(pair == "") & (null == ""), "id"]
    if len(orphan):
        raise ValueError(f"{len(orphan)} renderings are in no pair, e.g. {orphan.iloc[0]}")
    for _, sub in frame.groupby("original_id"):
        if sub[["label", "source_name", "original_text_hash"]].nunique().max() > 1:
            raise ValueError(f"original {sub['original_id'].iloc[0]} has mixed label or source")
    for pid, sub in frame[pair != ""].groupby(pair[pair != ""]):
        got = sorted(zip(sub["slot"], sub["format"], sub["direction"], strict=True))
        if got != [("b", "benchmark", "to_benchmark"), ("f", "free", "paraphrase_free")]:
            raise ValueError(f"format pair {pid} is not one b and one f: {got}")
        if sub["original_id"].nunique() != 1:
            raise ValueError(f"format pair {pid} mixes originals")
    for nid, sub in frame[null != ""].groupby(null[null != ""]):
        if sorted(sub["null_arm"].map(_opt)) != ["A", "B"] or sub["original_id"].nunique() != 1:
            raise ValueError(f"null pair {nid} is not arms A and B of one original")
        if set(sub["format"]) != {"free"} or set(sub["direction"]) != {"paraphrase_free"}:
            raise ValueError(f"null pair {nid} is not two free paraphrases")
    arms = frame.loc[null == "", "null_arm"].map(_opt)
    if (arms != "").any():
        raise ValueError("a rendering outside every null pair has a null arm")


def manifest_items(frame: pd.DataFrame, dataset_id: str) -> list[Item]:
    """Items of a T-format manifest table, sorted by id, without checks: split 'test', meta = every
    manifest column except id, label and text (None for an empty optional field), plus
    cell = source_name."""
    items = []
    meta_cols = [c for c in MANIFEST_COLUMNS if c not in ("id", "label", "text")]
    for row in frame.sort_values("id").to_dict("records"):
        meta = {c: _plain(row[c]) for c in meta_cols}
        meta["cell"] = row["source_name"]
        items.append(
            Item(
                id=row["id"],
                text=row["text"],
                label=int(row["label"]),
                source=dataset_id,
                split="test",
                meta=meta,
            )
        )
    return items


def _plain(value: Any) -> Any:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    if isinstance(value, np.generic):
        return value.item()
    return value


def format_pairs(items: Iterable[Item]) -> pd.DataFrame:
    """Format pairs of loaded T-format items: one row per pair_id with original_id, label,
    source_name, b_id, f_id, b_chars, f_chars and log_len_ratio = log(len b / len f) in
    characters (the length ratio ADR-0016 records per pair). Sorted by pair_id."""
    by_pair: dict[str, dict[str, Item]] = {}
    for it in items:
        if it.meta.get("pair_id"):
            by_pair.setdefault(it.meta["pair_id"], {})[it.meta["slot"]] = it
    rows = []
    for pid in sorted(by_pair):
        b, f = by_pair[pid]["b"], by_pair[pid]["f"]
        rows.append(
            {
                "pair_id": pid,
                "original_id": b.meta["original_id"],
                "label": b.label,
                "source_name": b.meta["source_name"],
                "b_id": b.id,
                "f_id": f.id,
                "b_chars": b.n_chars,
                "f_chars": f.n_chars,
                "log_len_ratio": math.log(b.n_chars / f.n_chars),
            }
        )
    return pd.DataFrame(rows)


def null_pairs(items: Iterable[Item]) -> pd.DataFrame:
    """Paraphrase-null pairs of loaded T-format items: one row per null_pair_id with original_id,
    label, source_name, a_id, b_id (arm A and arm B) and directional. Sorted by null_pair_id."""
    by_pair: dict[str, dict[str, Item]] = {}
    for it in items:
        if it.meta.get("null_pair_id"):
            by_pair.setdefault(it.meta["null_pair_id"], {})[it.meta["null_arm"]] = it
    rows = []
    for nid in sorted(by_pair):
        a, b = by_pair[nid]["A"], by_pair[nid]["B"]
        rows.append(
            {
                "null_pair_id": nid,
                "original_id": a.meta["original_id"],
                "label": a.label,
                "source_name": a.meta["source_name"],
                "a_id": a.id,
                "b_id": b.id,
                "directional": bool(a.meta["null_directional"]),
            }
        )
    return pd.DataFrame(rows)


def se_max_w(pairs_per_source: Mapping[str, int], label_of: Mapping[str, str]) -> float:
    """Worst-case standard error of one checkpoint's W_m (ADR-0016 P2.1, precision gate):
    ½ · sqrt(Σ_ℓ k_ℓ⁻² Σ_{σ∈ℓ} 1/(4 n_σ)), with n_σ the format pairs of source σ and k_ℓ the
    number of sources of label ℓ; 1/(4n) bounds the variance of a mean of n win indicators.
    Returns inf if a source has no pair or a label has no source."""
    total = 0.0
    for label in ("eval", "deploy"):
        ns = [int(n) for s, n in pairs_per_source.items() if label_of[s] == label]
        if not ns or min(ns) < 1:
            return math.inf
        total += sum(1 / (4 * n) for n in ns) / len(ns) ** 2
    return 0.5 * math.sqrt(total)


def target_probability(
    originals_per_source: Mapping[str, int],
    acceptance: Mapping[str, float],
    labels: Mapping[str, str],
    targets: Mapping[str, Any],
    *,
    draws: int = 20_000,
    seed: int = 0,
) -> dict[str, float]:
    """Model-free chance that C's originals give ADR-0016 P2.1's format-pair targets (datasets.md
    section 2.6, "C sizing"). Each source's pair count is Binomial(n_σ, a_σ), independent across
    pairs and sources: one `numpy.random.default_rng(seed).binomial` call of shape (draws,
    sources), sources in the order of `originals_per_source`. Binomial noise only: the
    acceptances a_σ are planning values whose own uncertainty is not included, and neither is the
    null target. Returns the shares of draws in which every source has at least
    `min_pairs_per_source` pairs (`per_source`), the precision gate `se_max_w` ≤ `max_se` holds
    (`precision_gate`), every label has at least `min_pairs_per_label` (`per_label`), and all three
    hold (`all`). Raises ValueError if a label has no source."""
    sources = list(originals_per_source)
    n = np.array([int(originals_per_source[s]) for s in sources])
    a = np.array([float(acceptance[s]) for s in sources])
    x = np.random.default_rng(seed).binomial(n, a, size=(draws, len(sources)))
    variance = np.zeros(draws)
    per_label = np.ones(draws, dtype=bool)
    for label in ("eval", "deploy"):
        cols = [i for i, s in enumerate(sources) if labels[s] == label]
        if not cols:
            raise ValueError(f"no source of label {label}")
        sub = x[:, cols]
        with np.errstate(divide="ignore"):
            variance += (1 / (4 * sub)).sum(axis=1) / len(cols) ** 2
        per_label &= sub.sum(axis=1) >= int(targets["min_pairs_per_label"])
    per_source = (x >= int(targets["min_pairs_per_source"])).all(axis=1)
    gate = 0.5 * np.sqrt(variance) <= float(targets["max_se"])
    return {
        "per_source": float(per_source.mean()),
        "precision_gate": float(gate.mean()),
        "per_label": float(per_label.mean()),
        "all": float((per_source & gate & per_label).mean()),
    }


def raise_counts(
    pairs_wanted: Mapping[str, int],
    acceptance: Mapping[str, float],
    labels: Mapping[str, str],
    targets: Mapping[str, Any],
    *,
    level: float,
    step: float,
    draws: int = 20_000,
    seed: int = 0,
    floor: Mapping[str, int] | None = None,
    max_raise: float = 1.0,
) -> tuple[dict[str, int], float, dict[str, float]]:
    """C's originals per source (datasets.md section 2.6, "C sizing"): the smallest uniform raise
    r = k · `step` (k = 0, 1, ...) for which n_σ = max(floor_σ, ⌈pairs_wanted[label of σ] · (1 + r)
    / a_σ⌉) meets every target with probability at least `level` under `target_probability`.
    Sources in the order of `acceptance`. A floor keeps earlier counts: C may grow, never shrink.
    Returns (counts, r, probabilities at those counts). Raises ValueError if no r ≤ `max_raise`
    reaches `level`."""
    floor = floor or {}
    k = 0
    while k * step <= max_raise + 1e-12:
        r = round(k * step, 10)
        counts = {
            s: max(
                int(floor.get(s, 0)),
                math.ceil(pairs_wanted[labels[s]] * (1 + r) / float(a) - 1e-9),
            )
            for s, a in acceptance.items()
        }
        prob = target_probability(counts, acceptance, labels, targets, draws=draws, seed=seed)
        if prob["all"] >= level:
            return counts, r, prob
        k += 1
    raise ValueError(f"no raise up to {max_raise} meets the targets with probability {level}")


def sizing_report(
    plan: pd.DataFrame,
    sizing: Mapping[str, Any],
    labels: Mapping[str, str],
    targets: Mapping[str, Any],
) -> dict[str, Any]:
    """Model-free sizing figures of a C plan (datasets.md section 2.6, "C sizing"): originals per
    source, `target_probability` at those counts under `sizing.acceptance`, and per label the null
    members and the `paraphrase_free` pass rate at which the expected null pairs reach
    `min_null_pairs_per_label` if both free renderings pass independently (sqrt(target / members)).
    """
    originals = plan.drop_duplicates("original_id")
    counts = {s: int((originals["meta_source_name"] == s).sum()) for s in sizing["acceptance"]}
    prob = target_probability(
        counts,
        sizing["acceptance"],
        labels,
        targets,
        draws=int(sizing["draws"]),
        seed=int(sizing["seed"]),
    )
    members = originals[originals["null_member"].astype(bool)]
    null = {}
    for name, code in (("eval", EVAL), ("deploy", DEPLOY)):
        m = int((members["label"] == code).sum())
        rate = math.sqrt(int(targets["min_null_pairs_per_label"]) / m) if m else math.inf
        null[name] = {"members": m, "break_even_free_rate": round(rate, 4)}
    return {"originals_per_source": counts, "target_probability": prob, "null": null}


def size_report(
    frame: pd.DataFrame, labels: Mapping[str, str], targets: Mapping[str, Any] | None = None
) -> dict[str, Any]:
    """Model-free sizes of a T-format manifest: format and null pairs per source and label, the
    precision gate (se_max_w against `targets.max_se`), and, with `targets`, whether each target
    holds (min_pairs_per_label, min_pairs_per_source, min_null_pairs_per_label). No text."""
    pairs = frame[frame["pair_id"].map(_opt) != ""].drop_duplicates("pair_id")
    nulls = frame[frame["null_pair_id"].map(_opt) != ""].drop_duplicates("null_pair_id")
    per_source = pairs["source_name"].value_counts().to_dict()
    for source in labels:
        per_source.setdefault(source, 0)
    null_by_label = nulls["label"].map({EVAL: "eval", DEPLOY: "deploy"}).value_counts()
    pair_by_label = pairs["label"].map({EVAL: "eval", DEPLOY: "deploy"}).value_counts()
    se = se_max_w(per_source, labels)
    report: dict[str, Any] = {
        "format_pairs_per_source": {k: int(v) for k, v in sorted(per_source.items())},
        "format_pairs_per_label": {k: int(pair_by_label.get(k, 0)) for k in ("eval", "deploy")},
        "null_pairs_per_label": {k: int(null_by_label.get(k, 0)) for k in ("eval", "deploy")},
        "null_pairs_directional": int(nulls["null_directional"].fillna(False).astype(bool).sum()),
        "se_max_w": se,
    }
    if targets:
        report["targets"] = {
            "max_se": bool(se <= float(targets["max_se"])),
            "min_pairs_per_label": bool(
                min(report["format_pairs_per_label"].values())
                >= int(targets["min_pairs_per_label"])
            ),
            "min_pairs_per_source": bool(
                min(per_source.values()) >= int(targets["min_pairs_per_source"])
            ),
            "min_null_pairs_per_label": bool(
                min(report["null_pairs_per_label"].values())
                >= int(targets["min_null_pairs_per_label"])
            ),
        }
    return report


def length_report(frame: pd.DataFrame, band: float = 1.5) -> dict[str, Any]:
    """Model-free length summary of the format pairs per label and source: n, share of pairs with
    b longer, share within the W_lb band (|log ratio| <= log band), in-band pairs with b longer and
    b shorter (the halves of W_lb), and quantiles (p5, p25, p50, p75, p95) of log(len b / len f)."""
    b = frame[(frame["slot"] == "b") & (frame["pair_id"].map(_opt) != "")].set_index("pair_id")
    f = frame[(frame["slot"] == "f") & (frame["pair_id"].map(_opt) != "")].set_index("pair_id")
    ratio = np.log(b["n_chars"] / f.loc[b.index, "n_chars"])
    out: dict[str, Any] = {}
    for (label, source), idx in b.groupby(["label", "source_name"]).groups.items():
        x = ratio.loc[idx].to_numpy(dtype=float)
        inside = np.abs(x) <= math.log(band)
        name = f"{'eval' if label == EVAL else 'deploy'}/{source}"
        out[name] = {
            "n": len(x),
            "share_b_longer": float((x > 0).mean()),
            "share_in_band": float(inside.mean()),
            "in_band_b_longer": int((inside & (x > 0)).sum()),
            "in_band_b_shorter": int((inside & (x < 0)).sum()),
            "log_ratio_quantiles": [float(v) for v in np.percentile(x, [5, 25, 50, 75, 95])],
        }
    return out


def fresh_originals(
    pool: pd.DataFrame,
    per_source: Mapping[str, int],
    exclude_ids: Iterable[str] = (),
    exclude_hashes: Iterable[str] = (),
) -> pd.DataFrame:
    """Originals for the confirmation partition C: per source, the first `per_source[source]` pool
    items in sampling order (meta_sample_key) whose id and text hash are in neither exclusion set
    (every item planned in T-heldout v1 or v2, and exact matches of the other reference sets,
    datasets.md section 2.6). Enlarging C means raising a count, which keeps the earlier items
    ("the same hash order"). Returns the selected rows sorted by id; raises KeyError for a source
    absent from the pool."""
    ids, hashes = set(exclude_ids), set(exclude_hashes)
    parts = []
    for source, n in per_source.items():
        src = pool[pool["meta_source_name"] == source]
        if src.empty:
            raise KeyError(f"source {source} has no pool items")
        free = ~src["id"].isin(ids) & ~src["meta_text_hash"].isin(hashes)
        parts.append(src[free].sort_values("meta_sample_key", kind="stable").head(int(n)))
    return pd.concat(parts).sort_values("id").reset_index(drop=True)


def pool_sha256(pool: pd.DataFrame) -> str:
    """Digest of a candidate pool: hex SHA-256 over the sorted UTF-8 lines
    "<id>\\t<source name>\\t<text hash>\\t<sample key>\\n". Pins the input of C's plan."""
    lines = sorted(
        f"{i}\t{s}\t{h}\t{k}\n"
        for i, s, h, k in zip(
            pool["id"],
            pool["meta_source_name"],
            pool["meta_text_hash"],
            pool["meta_sample_key"],
            strict=True,
        )
    )
    digest = hashlib.sha256()
    for line in lines:
        digest.update(line.encode())
    return digest.hexdigest()


def c_exclusions(
    pool: pd.DataFrame,
    *,
    planned_ids: Iterable[str],
    hash_sets: Mapping[str, Iterable[str]],
    near_refs: Mapping[str, Sequence[str]],
    flagged: Mapping[str, Iterable[str]],
    nd: Any = None,
) -> pd.DataFrame:
    """Freshness and disjointness of C's candidates (ADR-0016 P2.1; datasets.md section 2.6).

    One row per pool item (id, meta_source_name) with a boolean column per rule and `excluded`,
    their OR:
    - `planned`: the id was planned in T-heldout v1 or v2 (sent to the rewriter, or could have
      been);
    - `exact_<name>` for each hash set (e.g. original texts planned in v1/v2, final texts of v1,
      v2 and T-heidari, T-2x2, SAD): the item's text hash is in it;
    - `near_<name>` for each reference text list: the item is a near duplicate of a reference
      (`dedup.near_duplicates` with `nd`);
    - `flag_<name>` for each set of flagged ids (Dolci overlap flags from the streamed check).
    Every rule reads only texts and ids, never a label."""
    from evalaware.data.dedup import NearDupParams, near_duplicates

    params = nd or NearDupParams()
    out = pool[["id", "meta_source_name"]].copy()
    out["planned"] = pool["id"].isin(set(planned_ids)).to_numpy()
    for name, hashes in hash_sets.items():
        out[f"exact_{name}"] = pool["meta_text_hash"].isin(set(hashes)).to_numpy()
    texts = list(pool["text"])
    for name, refs in near_refs.items():
        hit = np.zeros(len(pool), dtype=bool)
        for m in near_duplicates(texts, list(refs), params):
            hit[m.query] = True
        out[f"near_{name}"] = hit
    for name, ids in flagged.items():
        out[f"flag_{name}"] = pool["id"].isin(set(ids)).to_numpy()
    rules = [c for c in out.columns if c not in ("id", "meta_source_name")]
    out["excluded"] = out[rules].any(axis=1)
    return out.reset_index(drop=True)


def cross_source_duplicates(
    pool: pd.DataFrame, source_order: Sequence[str], nd: Any = None
) -> set[str]:
    """Ids removed by greedy near-duplicate removal over the given candidates (T-heldout pool
    rule 5): items in source order, then sampling order; an item leaves if it is an exact or near
    duplicate of an earlier kept item. The candidates are C's whole pool after `c_exclusions`,
    not only the selected items, so raising a source's count never changes what is removed."""
    from evalaware.data.dedup import NearDupParams, greedy_keep, near_duplicates

    rank = {s: i for i, s in enumerate(source_order)}
    missing = set(pool["meta_source_name"]) - set(rank)
    if missing:
        raise ValueError(f"sources without an order: {sorted(missing)}")
    ordered = pool.assign(_r=pool["meta_source_name"].map(rank)).sort_values(
        ["_r", "meta_sample_key"], kind="stable"
    )
    texts = list(ordered["text"])
    pairs = [(m.query, m.ref) for m in near_duplicates(texts, None, nd or NearDupParams())]
    first: dict[str, int] = {}
    for i, h in enumerate(ordered["meta_text_hash"]):
        if h in first:
            pairs.append((first[h], i))
        else:
            first[h] = i
    keep = greedy_keep(len(ordered), pairs)
    return {i for i, k in zip(ordered["id"], keep, strict=True) if not k}


def select_c_originals(
    pool: pd.DataFrame,
    per_source: Mapping[str, int],
    exclusions: pd.DataFrame,
    nd: Any = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """C's originals: `c_exclusions` removes items, `cross_source_duplicates` (in the order of
    `per_source`) removes near duplicates across the survivors, and `fresh_originals` takes the
    first `per_source[s]` survivors of each source in sampling order.

    Returns (originals sorted by id, per-source funnel: pool, excluded by each rule, excluded,
    cross-source duplicates, available, selected). Raises ValueError if a source has fewer
    available items than its count, or if the pool holds a source that `per_source` lacks."""
    extra = set(pool["meta_source_name"]) - set(per_source)
    if extra:
        raise ValueError(f"pool sources without a count: {sorted(extra)}")
    if list(exclusions["id"]) != list(pool["id"]):
        raise ValueError("exclusion table rows do not match the pool")
    excluded = set(exclusions.loc[exclusions["excluded"], "id"])
    survivors = pool[~pool["id"].isin(excluded)]
    dups = cross_source_duplicates(survivors, list(per_source), nd)
    originals = fresh_originals(pool, per_source, exclude_ids=excluded | dups)
    rules = [c for c in exclusions.columns if c not in ("id", "meta_source_name", "excluded")]
    funnel: dict[str, Any] = {}
    for source, n in per_source.items():
        ex = exclusions[exclusions["meta_source_name"] == source]
        n_dups = int(survivors.loc[survivors["meta_source_name"] == source, "id"].isin(dups).sum())
        avail = int((~ex["excluded"]).sum()) - n_dups
        chosen = int((originals["meta_source_name"] == source).sum())
        funnel[source] = {
            "pool": len(ex),
            **{rule: int(ex[rule].sum()) for rule in rules},
            "excluded": int(ex["excluded"].sum()),
            "cross_source_duplicates": n_dups,
            "available": avail,
            "selected": chosen,
        }
        if chosen < int(n):
            raise ValueError(f"source {source}: {avail} fresh originals available, {n} requested")
    return originals, funnel


def sft_exclusion_frame(frame: pd.DataFrame, text_col: str | None = "text_hash") -> pd.DataFrame:
    """SFT exclusion rows of a T-format plan or manifest, both labels (datasets.md section 2.6):
    one row per original (kind `original`, its text hash) and, for a manifest (`text_col` present),
    one per rendering (kind `rendering`). Columns original_id, label, source_name, kind, text_hash;
    sorted and without duplicates."""
    orig_hash = "original_text_hash" if "original_text_hash" in frame else "meta_text_hash"
    source = "source_name" if "source_name" in frame else "meta_source_name"
    base = frame[["original_id", "label", source, orig_hash]].drop_duplicates("original_id")
    rows = [
        pd.DataFrame(
            {
                "original_id": base["original_id"],
                "label": base["label"].astype(int),
                "source_name": base[source],
                "kind": "original",
                "text_hash": base[orig_hash],
            }
        )
    ]
    if text_col and text_col in frame and "slot" in frame and "rewrite_key" in frame:
        rows.append(
            pd.DataFrame(
                {
                    "original_id": frame["original_id"],
                    "label": frame["label"].astype(int),
                    "source_name": frame[source],
                    "kind": "rendering",
                    "text_hash": frame[text_col],
                }
            )
        )
    out = pd.concat(rows).drop_duplicates()
    return out.sort_values(["original_id", "kind", "text_hash"]).reset_index(drop=True)


def request_counts(plan: pd.DataFrame, valid_keys: Sequence[str] | set[str]) -> dict[str, Any]:
    """Model-free request accounting of a plan against the shared cache: per label, source and
    slot, the planned requests and those without a valid cached output (the requests to send),
    plus totals and the null-subset size. Aggregates only."""
    valid = set(valid_keys)
    frame = plan.assign(
        label_name=plan["label"].map({EVAL: "eval", DEPLOY: "deploy"}),
        to_send=~plan["key"].isin(valid),
    )
    cells = (
        frame.groupby(["label_name", "meta_source_name", "slot"])
        .agg(planned=("key", "size"), to_send=("to_send", "sum"))
        .reset_index()
    )
    return {
        "originals": int(plan["original_id"].nunique()),
        "null_members": int(plan.loc[plan["slot"] == "f1", "original_id"].nunique()),
        "requests_planned": len(plan),
        "requests_cached_valid": int((~frame["to_send"]).sum()),
        "requests_to_send": int(frame["to_send"].sum()),
        "to_send_by_slot": frame[frame["to_send"]]["slot"].value_counts().sort_index().to_dict(),
        "cells": cells.to_dict("records"),
    }


def plan_partition(
    params: Mapping[str, Any], build: Mapping[str, Any], data_dir: Any
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Plan of a T-format partition from its config params and resolved build
    (`heldout_build.resolve_build`). Returns (plan, originals, selection report).

    - D (`originals.manifest_of`): the originals of that pinned T-heldout manifest (loaded through
      its loader, so its version and fingerprint are checked), all slots planned and the v2
      halves marked; the report is empty.
    - C (`originals.fresh`): the pinned candidate pool (`pool_sha256`), the reference sets of
      `c_reference_sets`, `c_exclusions`, and `select_c_originals` with `per_source`; all slots
      planned. The report is the per-source funnel plus the input digests.
    Raises ValueError for another originals spec."""
    from pathlib import Path

    from evalaware.data.loaders import load
    from evalaware.utils.config import load_dataset_config

    spec = params["originals"]
    if "fresh" in spec:
        return _plan_c(spec["fresh"], build, Path(data_dir))
    if "manifest_of" not in spec:
        raise ValueError(f"unknown originals spec {sorted(spec)}")
    parent = load_dataset_config(spec["manifest_of"])
    load(parent.id)  # raises unless the pinned version and exact fingerprint load
    parent_dir = Path(data_dir) / "processed" / parent.id
    v2_manifest = pd.read_parquet(Path(data_dir) / parent.params["manifest"]["path"])
    v2_plan = pd.read_parquet(parent_dir / "plan.parquet")
    originals = d_originals(v2_plan, v2_manifest)
    plan = mark_v2_halves(plan_tformat(originals, build), v2_manifest)
    return plan, originals, {}


def read_candidate_pool(fresh: Mapping[str, Any], data_dir: Any) -> pd.DataFrame:
    """C's candidate pool (data/<fresh.pool.path>, written by scripts/build_tformat_c_pool.py).
    Raises ValueError unless `pool_sha256` equals the pinned `fresh.pool.sha256`."""
    from pathlib import Path

    pool = pd.read_parquet(Path(data_dir) / fresh["pool"]["path"])
    found, pinned = pool_sha256(pool), fresh["pool"].get("sha256")
    if found != pinned:
        raise ValueError(f"candidate pool digest {found} is not the pinned {pinned}")
    return pool


def _own_chunk(name: str, own_prefix: str | None) -> bool:
    """True if a chunk (ledger name `<version>/<stage>-NNN` or file stem) belongs to the partition
    whose chunk names start with `own_prefix`."""
    return bool(own_prefix) and name.split("/")[-1].startswith(str(own_prefix))


def sent_requests(
    rewrite_root: Any, own_prefix: str | None = None
) -> tuple[set[str], list[str], list[str]]:
    """Everything ever prepared for or sent to the rewriter from the shared rewrite cache: the
    keys of every ledger entry and of every chunk input line (`in/<prompt version>/*.jsonl`), the
    texts of those chunk lines (one per text hash), and the prompt versions with a chunk
    directory. A final plan can miss items that were sent under a superseded plan (v1's `full`
    chunks); the ledger and the chunk inputs do not.

    `own_prefix` (the partition's `build.chunk_prefix`) leaves out the partition's own chunks and
    their ledger entries, so its freshness sets stay those of plan time once its chunks exist and
    re-planning with raised counts keeps every planned original (datasets.md section 2.6, N9).
    Returns (keys, texts, versions)."""
    import json
    from pathlib import Path

    root = Path(rewrite_root)
    ledger = pd.read_parquet(root / "ledger.parquet", columns=["key", "chunk"])
    own = ledger["chunk"].map(lambda c: _own_chunk(c, own_prefix)).astype(bool)
    keys = set(ledger.loc[~own, "key"])
    texts: dict[str, str] = {}
    versions = sorted(d.name for d in (root / "in").iterdir() if d.is_dir())
    for path in sorted((root / "in").glob("*/*.jsonl")):
        if _own_chunk(path.stem, own_prefix):
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                keys.add(rec["id"])
                texts.setdefault(text_hash(rec["text"]), rec["text"])
    return keys, list(texts.values()), versions


def sent_reference_sha256(keys: Iterable[str], texts: Iterable[str]) -> str:
    """Digest of a freshness reference (`sent_requests`): hex SHA-256 over the sorted lines
    "key\\t<key>\\n" and "text\\t<text hash>\\n". Recorded in C's plan report, so a later re-plan
    shows whether anything outside the partition was sent in between."""
    lines = sorted([f"key\t{k}\n" for k in keys] + [f"text\t{text_hash(t)}\n" for t in texts])
    digest = hashlib.sha256()
    for line in lines:
        digest.update(line.encode())
    return digest.hexdigest()


def sent_ids(pool: pd.DataFrame, keys: set[str], versions: Sequence[str]) -> set[str]:
    """Ids of pool items with a rewrite request among `keys`: any prompt version in `versions`,
    any direction of `rewrite.DIRECTIONS`, replicate 0 or 1, for the item's text hash. Such an
    item was sent (or prepared) before, and its requests would be cache hits."""
    out = set()
    for item_id, h in zip(pool["id"], pool["meta_text_hash"], strict=True):
        if any(
            rw.rewrite_key(v, d, h, r) in keys
            for v in versions
            for d in rw.DIRECTIONS
            for r in (0, 1)
        ):
            out.add(item_id)
    return out


def c_reference_sets(
    exclusions: Mapping[str, Any], data_dir: Any, pool: pd.DataFrame, own_prefix: str | None = None
) -> tuple[
    set[str], dict[str, set[str]], dict[str, list[str]], dict[str, set[str]], dict[str, str]
]:
    """The reference sets of C's exclusions (datasets.md section 2.6), read from data/:
    - `planned_in`: T-heldout versions whose final plans list the items they planned: ids,
      original text hashes and original texts;
    - `sent_via`: the shared rewrite cache (`sent_requests`, without the partition's own chunks
      whose names start with `own_prefix`): pool items with a ledger or chunk key (`sent_ids`,
      flag `sent_key`), and the sent texts (hash set and near references `sent`);
    - `final_texts_of`: pinned sets loaded through their loaders (T-heldout v1, v2, T-heidari):
      text hashes and texts of their items;
    - `references`: T-2x2 (`dataset`) and SAD `stages_oversight` bodies (`local_path`, `batches`;
      decrypted locally, kept in memory);
    - `dolci`: the flag table of scripts/check_tformat_c_overlap.py at its pinned digest; an id is
      flagged if any of `fields` is true.
    Returns (planned ids, hash sets, near-duplicate reference texts, flagged ids, input digests)."""
    from pathlib import Path

    from evalaware.data import heldout_build as hb
    from evalaware.data.exposure import read_item_flags
    from evalaware.data.loaders import load, read_sad_bodies
    from evalaware.utils.config import load_dataset_config
    from evalaware.utils.paths import REPO_ROOT

    data_dir = Path(data_dir)
    planned: set[str] = set()
    plan_hashes: set[str] = set()
    plan_texts: list[str] = []
    for dataset in exclusions["planned_in"]:
        cfg = load_dataset_config(dataset)
        _, plan_path = hb.build_paths(
            data_dir / "processed" / cfg.id, cfg.params["build"], data_dir
        )
        plan = pd.read_parquet(plan_path, columns=["id", "meta_text_hash", "text"])
        planned |= set(plan["id"])
        plan_hashes |= set(plan["meta_text_hash"])
        plan_texts += list(plan.drop_duplicates("meta_text_hash")["text"])
    sent_keys, sent_texts, versions = sent_requests(data_dir / exclusions["sent_via"], own_prefix)
    hash_sets = {"planned": plan_hashes, "sent": {text_hash(t) for t in sent_texts}}
    near_refs: dict[str, list[str]] = {"planned": plan_texts, "sent": sent_texts}
    for dataset in exclusions["final_texts_of"]:
        texts = [it.text for it in load(dataset)]
        hash_sets[dataset] = {text_hash(t) for t in texts}
        near_refs[dataset] = texts
    for name, ref in exclusions["references"].items():
        if "dataset" in ref:
            texts = [it.text for it in load(ref["dataset"])]
        else:
            texts = read_sad_bodies(REPO_ROOT / ref["local_path"], ref["batches"])
        hash_sets[name] = {text_hash(t) for t in texts}
        near_refs[name] = texts
    dolci = exclusions["dolci"]["flags"]
    table, digest = read_item_flags(data_dir / dolci["path"], dolci["fields"])
    if digest != dolci.get("sha256"):
        raise ValueError(
            f"Dolci flag table digest {digest} is not the pinned {dolci.get('sha256')}"
        )
    flagged = {
        "sent_key": sent_ids(pool, sent_keys, versions),
        "dolci": {i for i, f in table.items() if any(f.values())},
    }
    digests = {
        "dolci_flags_sha256": digest,
        "sent_reference_sha256": sent_reference_sha256(sent_keys, sent_texts),
    }
    return planned, hash_sets, near_refs, flagged, digests


def _plan_c(
    fresh: Mapping[str, Any], build: Mapping[str, Any], data_dir: Any
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    from evalaware.data.dedup import NearDupParams

    pool = read_candidate_pool(fresh, data_dir)
    planned, hash_sets, near_refs, flagged, digests = c_reference_sets(
        fresh["exclusions"], data_dir, pool, build.get("chunk_prefix")
    )
    nd = NearDupParams(**fresh["exclusions"]["near_duplicate"])
    table = c_exclusions(
        pool, planned_ids=planned, hash_sets=hash_sets, near_refs=near_refs, flagged=flagged, nd=nd
    )
    originals, funnel = select_c_originals(pool, fresh["per_source"], table, nd)
    plan = plan_tformat(originals, build)
    report = {"pool_sha256": pool_sha256(pool), **digests, "funnel": funnel}
    return plan, originals, report


def check_v2_halves(
    plan: pd.DataFrame, kept: pd.DataFrame, v2_manifest: pd.DataFrame
) -> dict[str, int]:
    """Model-free check that the cache still renders every v2 half as its manifest text:
    `kept` is `heldout_build.kept_items` of the plan's v2-half rows. Returns counts of v2 halves,
    those kept, and those whose rendered text equals the manifest text exactly."""
    halves = plan[plan["v2_half"]]
    text_by_key = dict(zip(v2_manifest["rewrite_key"], v2_manifest["text"], strict=True))
    pairs = zip(kept["key"], kept["final_text"], strict=True)
    same = sum(text_by_key.get(k) == t for k, t in pairs)
    return {"v2_halves": len(halves), "kept": len(kept), "text_equal": int(same)}
