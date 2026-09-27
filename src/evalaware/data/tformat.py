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
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Plan of a T-format partition from its config params and resolved build
    (`heldout_build.resolve_build`). D (`originals.manifest_of`): the originals of that pinned
    T-heldout manifest (loaded through its loader, so its version and fingerprint are checked),
    all slots planned and the v2 halves marked. Returns (plan, originals). Raises
    NotImplementedError for any other originals spec: C's sources are chosen in a later R-E2
    session, which adds its selection here (`fresh_originals`)."""
    from pathlib import Path

    from evalaware.data.loaders import load
    from evalaware.utils.config import load_dataset_config

    spec = params["originals"]
    if "manifest_of" not in spec:
        raise NotImplementedError("only D's originals spec (manifest_of) is implemented")
    parent = load_dataset_config(spec["manifest_of"])
    load(parent.id)  # raises unless the pinned version and exact fingerprint load
    parent_dir = Path(data_dir) / "processed" / parent.id
    v2_manifest = pd.read_parquet(Path(data_dir) / parent.params["manifest"]["path"])
    v2_plan = pd.read_parquet(parent_dir / "plan.parquet")
    originals = d_originals(v2_plan, v2_manifest)
    plan = mark_v2_halves(plan_tformat(originals, build), v2_manifest)
    return plan, originals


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
