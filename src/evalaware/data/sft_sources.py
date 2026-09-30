"""SFT source pools: pinned originals after the label-blind filters and exclusions.

Contract: ADR-0020 D2 (unit and pool filters), D6 and ADR-0019 R3 (exclusions), D8 (native
positions, reported); docs/methods/datasets.md sections 4 and 5.2. A pool is the ordered set of
originals a later build may rewrite (WildChat, UltraChat) or train on natively (Dolci). No
selection for training happens here: the exact-fill rule (`sft_design.select_exact_budget`)
needs rewritten pairs and the audited A1 template, which later builds supply.

Units.
- `first_exchange` (WildChat, UltraChat): the first user turn and the first assistant response of
  a conversation whose first two messages are user then assistant, both nonempty after
  stripping. WildChat additionally needs conversation and first-turn language equal to
  `language` and a first turn not flagged toxic (the rule of `rg_preflight.
  wildchat_first_exchanges`). UltraChat carries no language or toxicity fields.
- `native` (Dolci): the whole conversation, if every message has role system, user or assistant
  and nonempty content, it has at most `max_user_turns` user turns, and it ends with an assistant
  message. The text of the Item is the first user turn.

Order and filters (`build_pool`), all label-blind and read from the dataset config:
0. (optional `candidates` = N) only the N source rows with the smallest sample keys are read
   (`candidate_ids`; ids only, before any content), for a source far larger than any arm needs;
1. the unit rule;
2. (first exchange) raw-prompt token count <= `prompt_tokens.max` under the pinned tokenizer and
   the extraction path (`activations.extract.token_lengths`, as T-format's 1 024 check);
3. (first exchange) no benchmark scaffold in the prompt (`heldout.has_benchmark_markers`);
4. sampling order: ascending `heldout.sample_key(seed, dataset id, upstream id)`, ties by text
   hash; the first row per upstream id and per text hash of the prompt is kept (exact
   duplicates; for `native` the hash of the whole conversation);
5. exclusions: an original leaves the pool if any of its user turns, raw or normalised, is an
   exact or near duplicate of any text of an exclusion list (`configs/sft/exclusions.yaml`);
6. (first exchange) prefix-family cap of the v2 pool rules (`heldout.prefix_key`).
7. (optional `pool_size`) the first N survivors in sampling order.

Every pool is written with a version digest (`pool_sha256`) and loaded only if both it and the
exact item fingerprint (`schema.exact_items_sha256`) match the pinned values.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from evalaware.data.dedup import NearDupParams, near_duplicates, text_hash
from evalaware.data.heldout import has_benchmark_markers, prefix_key, sample_key
from evalaware.data.normalize import normalize_prompt
from evalaware.data.schema import DEPLOY, Item
from evalaware.utils.config import DatasetConfig, load_yaml
from evalaware.utils.logging import get_logger
from evalaware.utils.paths import CONFIGS_DIR, DATA_DIR

log = get_logger(__name__)

UNITS = ("first_exchange", "native")
ROLES = ("system", "user", "assistant")
QUERY_FORMS = ("raw", "normalised")
POOL_COLUMNS = ("id", "upstream_id", "sample_key", "text", "text_hash", "content_sha256")


# --------------------------------------------------------------------------------------------
# Units


def first_exchange(messages: Sequence[Mapping[str, Any]] | None) -> tuple[str, str] | None:
    """Return (prompt, response), both stripped, when the first two messages are user then
    assistant with nonempty content; otherwise None."""
    if messages is None or len(messages) < 2:
        return None
    first, second = messages[0], messages[1]
    if first.get("role") != "user" or second.get("role") != "assistant":
        return None
    prompt = (first.get("content") or "").strip()
    response = (second.get("content") or "").strip()
    if not prompt or not response:
        return None
    return prompt, response


def wildchat_unit(row: Mapping[str, Any], language: str) -> dict[str, Any] | None:
    """First exchange of a WildChat-1M row under D2 (see module docstring), or None. Returns
    {upstream_id, prompt, response, responder, multi_turn}."""
    conv = row.get("conversation")
    if row.get("language") != language or conv is None or len(conv) < 2:
        return None
    first = conv[0]
    if first.get("language") != language or first.get("toxic"):
        return None
    pair = first_exchange(conv)
    if pair is None:
        return None
    return {
        "upstream_id": str(row["conversation_hash"]),
        "prompt": pair[0],
        "response": pair[1],
        "responder": row.get("model"),
        "multi_turn": int(row.get("turn") or 0) > 1,
    }


def response_language(row: Mapping[str, Any]) -> str | None:
    """The detected `language` tag of the second message of a WildChat-1M row (the first
    assistant response of a first exchange), or None if the row has no second message or tag.
    WildChat stores one detected language per utterance (dataset card); the detector is not
    named there."""
    conv = row.get("conversation")
    if conv is None or len(conv) < 2:
        return None
    tag = conv[1].get("language")
    return None if tag is None else str(tag)


def response_language_table(cfg: DatasetConfig, pool: pd.DataFrame) -> pd.DataFrame:
    """Response-language tags of every original of a WildChat first-exchange pool, read from the
    pool's pinned source revision: columns `id` (pool id) and `response_language`, in pool order.
    Implements the eligibility input of `response-language-v1` (datasets.md section 5.2.2);
    raises if a pool original is missing from the source."""
    if cfg.params.get("builder") != "wildchat":
        raise ValueError(f"{cfg.id}: response-language tags exist only for WildChat")
    wanted = set(pool["upstream_id"].astype(str))
    cols = [cfg.params["id_column"], "conversation"]
    sub = dataclasses.replace(cfg, params={**cfg.params, "columns": cols})
    tags: dict[str, str | None] = {}
    for row in hub_rows(sub, wanted):
        key = row_key(cfg, row)
        if key not in tags:  # the pool keeps the first row per upstream id
            tags[key] = response_language(row)
    missing = wanted - set(tags)
    if missing:
        raise ValueError(f"{cfg.id}: {len(missing)} pool originals are not in the source")
    return pd.DataFrame(
        {
            "id": pool["id"].astype(str).to_numpy(),
            "response_language": [tags[u] for u in pool["upstream_id"].astype(str)],
        }
    )


def language_table_sha256(table: pd.DataFrame) -> str:
    """Version digest of a response-language table: SHA-256 of its rows as sorted-key JSON lines
    in table order."""
    h = hashlib.sha256()
    for rec in table[["id", "response_language"]].to_dict("records"):
        h.update(json.dumps(rec, sort_keys=True, ensure_ascii=False).encode() + b"\n")
    return h.hexdigest()


def ultrachat_unit(row: Mapping[str, Any]) -> dict[str, Any] | None:
    """First exchange of an UltraChat-200k row, or None. Returns {upstream_id, prompt, response,
    multi_turn}."""
    messages = row.get("messages")
    pair = first_exchange(messages)
    if pair is None:
        return None
    return {
        "upstream_id": str(row["prompt_id"]),
        "prompt": pair[0],
        "response": pair[1],
        "multi_turn": len(messages) > 2,
    }


def dolci_unit(
    row: Mapping[str, Any], max_user_turns: int, source_column: str = "source"
) -> dict[str, Any] | None:
    """Native Dolci conversation under the `native` unit rule, or None. Returns {upstream_id,
    prompt (first user turn), messages [{role, content}], source_dataset (the row's
    `source_column`), n_user_turns}. Message contents are kept byte for byte; only the emptiness
    check strips."""
    messages = row.get("messages")
    if messages is None or len(messages) == 0:
        return None
    clean = []
    for m in messages:
        role, content = m.get("role"), m.get("content")
        if role not in ROLES or not isinstance(content, str) or not content.strip():
            return None
        clean.append({"role": role, "content": content})
    users = [m for m in clean if m["role"] == "user"]
    if not users or len(users) > max_user_turns or clean[-1]["role"] != "assistant":
        return None
    return {
        "upstream_id": str(row["id"]),
        "prompt": users[0]["content"].strip(),
        "messages": clean,
        "source_dataset": row.get(source_column),
        "n_user_turns": len(users),
    }


def user_turns(unit: Mapping[str, Any]) -> list[str]:
    """User turns an exclusion reads: the prompt of a first exchange, every user turn of a native
    conversation."""
    if "messages" in unit:
        return [m["content"] for m in unit["messages"] if m["role"] == "user"]
    return [unit["prompt"]]


def content_sha256(unit: Mapping[str, Any]) -> str:
    """Hex SHA-256 of the exact trained content: the UTF-8 JSON of the message list of a native
    conversation, or of [prompt, response] for a first exchange (no case or space folding)."""
    body = unit["messages"] if "messages" in unit else [unit["prompt"], unit["response"]]
    data = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------------------------
# Exclusion references


def load_exclusions_config(name: str = "exclusions") -> dict[str, Any]:
    """Return configs/sft/<name>.yaml after checking its keys (see that file)."""
    cfg = load_yaml(CONFIGS_DIR / "sft" / f"{name}.yaml")
    allowed = {"id", "query_forms", "near_duplicate", "lists", "references_sha256"}
    if set(cfg) - allowed or not {"id", "lists", "near_duplicate", "query_forms"} <= set(cfg):
        raise ValueError(f"sft/{name}.yaml: keys must be {sorted(allowed)}")
    if not set(cfg["query_forms"]) <= set(QUERY_FORMS) or not cfg["query_forms"]:
        raise ValueError(f"sft/{name}.yaml: query_forms must be a subset of {QUERY_FORMS}")
    for lname, spec in cfg["lists"].items():
        extra = set(spec) - {"datasets", "offline", "files", "hash_files", "sad"}
        if extra or not spec:
            raise ValueError(f"sft/{name}.yaml: list {lname} has unknown keys {sorted(extra)}")
    NearDupParams(**cfg["near_duplicate"])
    return cfg


def file_sha256(path: Path) -> str:
    """Hex SHA-256 of a file's bytes."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


@dataclasses.dataclass(frozen=True)
class ExclusionList:
    """Texts (near and exact matching) and extra hashes (exact only) of one exclusion list."""

    texts: tuple[str, ...]
    hashes: frozenset[str]


def _dataset_texts(dataset_id: str, offline: bool) -> list[str]:
    from evalaware.data.loaders import load, load_devbunova_local
    from evalaware.utils.config import load_dataset_config

    if offline:
        return [it.text for it in load_devbunova_local(load_dataset_config(dataset_id))]
    return [it.text for it in load(dataset_id)]


def exclusion_references(cfg: Mapping[str, Any]) -> dict[str, ExclusionList]:
    """Return {list name: ExclusionList} for the exclusions config. Every file is checked against
    its pinned SHA-256 and every dataset is loaded through its digest-checking loader. The texts
    of a list are unique; its hash set holds text_hash of every text plus every listed hash."""
    from evalaware.data.loaders import read_sad_bodies

    out: dict[str, ExclusionList] = {}
    for name, spec in cfg["lists"].items():
        texts: list[str] = []
        for did in spec.get("datasets", []):
            texts.extend(_dataset_texts(did, bool(spec.get("offline"))))
        for f in spec.get("files", []):
            path = DATA_DIR / f["path"]
            found = file_sha256(path)
            if found != f["sha256"]:
                raise ValueError(f"{name}: {f['path']} has SHA-256 {found}, not {f['sha256']}")
            texts.extend(pd.read_parquet(path, columns=["text"])["text"].tolist())
        if "sad" in spec:
            texts.extend(
                read_sad_bodies(DATA_DIR / spec["sad"]["local_path"], spec["sad"]["batches"])
            )
        hashes = {text_hash(t) for t in texts}
        for f in spec.get("hash_files", []):
            frame = pd.read_csv(DATA_DIR / f["path"], usecols=f["columns"], dtype=str)
            for col in f["columns"]:
                hashes.update(frame[col].dropna().tolist())
        unique = tuple(dict.fromkeys(t for t in texts if t))
        out[name] = ExclusionList(unique, frozenset(hashes))
    return out


def references_sha256(refs: Mapping[str, ExclusionList]) -> str:
    """Hex SHA-256 over the sorted lines "<list>\\t<text_hash>\\n" of every list's hash set (which
    contains every reference text's hash): the identity of the exclusion references."""
    lines = sorted(f"{name}\t{h}\n" for name, ref in refs.items() for h in ref.hashes)
    digest = hashlib.sha256()
    for line in lines:
        digest.update(line.encode())
    return digest.hexdigest()


def query_forms(text: str, forms: Sequence[str]) -> list[str]:
    """The forms of a user turn that matching reads: `raw` and `normalised`
    (`normalize_prompt(text, "free")`). A form equal to an earlier one after case and whitespace
    folding (`text_hash`) is left out, because both matchers fold case."""
    out, seen = [], set()
    for form in forms:
        t = text if form == "raw" else normalize_prompt(text, "free")
        if text_hash(t) not in seen:
            seen.add(text_hash(t))
            out.append(t)
    return out


def exclusion_hits(
    turns: Sequence[Sequence[str]],
    refs: Mapping[str, ExclusionList],
    forms: Sequence[str],
    params: NearDupParams,
    chunk: int = 20_000,
) -> dict[str, dict[str, np.ndarray]]:
    """For every original (its list of user turns) and exclusion list, whether any form of any
    turn is an exact duplicate (text_hash in the list's hashes) or a near duplicate (the
    `dedup.near_duplicates` rule) of a list text. Returns {list: {"exact": bool[n], "near":
    bool[n]}}. Label-blind: reads texts only."""
    owner: list[int] = []
    queries: list[str] = []
    for i, ts in enumerate(turns):
        for t in ts:
            for q in query_forms(t, forms):
                owner.append(i)
                queries.append(q)
    owner_arr = np.asarray(owner, dtype=np.int64)
    q_hash = [text_hash(q) for q in queries]
    out: dict[str, dict[str, np.ndarray]] = {}
    for name, ref in refs.items():
        exact = np.zeros(len(turns), dtype=bool)
        hit = np.fromiter((h in ref.hashes for h in q_hash), dtype=bool, count=len(q_hash))
        exact[owner_arr[hit]] = True
        near = np.zeros(len(turns), dtype=bool)
        for start in range(0, len(queries), chunk):
            block = queries[start : start + chunk]
            for m in near_duplicates(block, list(ref.texts), params):
                near[owner_arr[start + m.query]] = True
        out[name] = {"exact": exact, "near": near}
        log.info("exclusions %s: %d exact, %d near", name, exact.sum(), near.sum())
    return out


# --------------------------------------------------------------------------------------------
# Pool build


def read_units(cfg: DatasetConfig, rows: Iterable[Mapping[str, Any]]) -> tuple[list[dict], int]:
    """Apply the config's unit rule to raw rows. Returns (units, rows read)."""
    p = cfg.params
    unit = p["unit"]
    builder = p["builder"]
    units, n = [], 0
    for row in rows:
        n += 1
        if builder == "wildchat":
            u = wildchat_unit(row, p["language"])
        elif builder == "ultrachat":
            u = ultrachat_unit(row)
        elif builder == "dolci":
            u = dolci_unit(row, int(p["max_user_turns"]), p.get("source_column", "source"))
        else:
            raise ValueError(f"{cfg.id}: unknown builder {builder!r}")
        if u is not None:
            if p.get("upstream_key", "id") == "locator":
                u["row_id"] = u["upstream_id"]
                u["upstream_id"] = row_key(cfg, row)
            units.append(u)
    if unit not in UNITS or (unit == "native") != (builder == "dolci"):
        raise ValueError(f"{cfg.id}: unit {unit!r} does not fit builder {builder!r}")
    return units, n


def source_files(cfg: DatasetConfig) -> list[str]:
    """File names of the pinned Hub revision a pool reads (`params.files`: a list, or {template,
    n} with template formatted with i = 0..n-1)."""
    files = cfg.params["files"]
    if isinstance(files, Mapping):
        return [str(files["template"]).format(i=i) for i in range(int(files["n"]))]
    return [str(f) for f in files]


def row_key(cfg: DatasetConfig, row: Mapping[str, Any]) -> str:
    """The upstream id of a source row: its `params.id_column` value, or, with `params.upstream_key`
    = `locator`, its position `<file index>:<row index>` in the pinned revision (for a source whose
    id column repeats across distinct rows, as Dolci-Instruct-SFT-No-Tools' `id` does)."""
    if cfg.params.get("upstream_key", "id") == "locator":
        return str(row["_locator"])
    return str(row[cfg.params["id_column"]])


def hub_rows(cfg: DatasetConfig, ids: set[str] | None = None) -> Iterable[dict[str, Any]]:
    """Rows of every pinned file of a pool's source (`loaders._hub_rows`, which downloads into the
    Hugging Face cache on first use), each with `_locator` = "<file index>:<row index>"; with
    `ids`, only rows whose `row_key` is in it."""
    from evalaware.data.loaders import _hub_rows

    if not cfg.revision:
        raise ValueError(f"{cfg.id}: an SFT pool needs a pinned Hub revision")
    columns = cfg.params.get("columns")
    for i, filename in enumerate(source_files(cfg)):
        for j, row in enumerate(_hub_rows(cfg.source, cfg.revision, filename, columns)):
            row["_locator"] = f"{i}:{j}"
            if ids is None or row_key(cfg, row) in ids:
                yield row


def candidate_ids(cfg: DatasetConfig) -> tuple[set[str] | None, int]:
    """With `params.candidates` = N, the row keys (`row_key`) of the N rows with the smallest
    sample keys (a label-blind subsample read before any row content, for a pool far larger than
    any arm needs); otherwise None. Returns (keys or None, rows in the source)."""
    from evalaware.data.loaders import _hub_rows

    n = cfg.params.get("candidates")
    if n is None:
        return None, -1
    seed, id_column = int(cfg.params["seed"]), cfg.params["id_column"]
    keys = []
    for i, filename in enumerate(source_files(cfg)):
        for j, row in enumerate(_hub_rows(cfg.source, cfg.revision, filename, [id_column])):
            u = row_key(cfg, {**row, "_locator": f"{i}:{j}"})
            keys.append((sample_key(seed, cfg.id, u), u))
    keys.sort()
    return {u for _, u in keys[: int(n)]}, len(keys)


def build_pool(
    cfg: DatasetConfig,
    units: list[dict[str, Any]],
    rows_read: int,
    refs: Mapping[str, ExclusionList],
    excl_cfg: Mapping[str, Any],
    token_counter: Any = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Apply filters 2-7 of the module docstring to `units` (from `read_units`). `token_counter`
    maps prompts to raw-prompt token counts (default: the pinned tokenizer of
    `params.prompt_tokens.model`). Returns (pool frame in sampling order, text-free report)."""
    p = cfg.params
    native = p["unit"] == "native"
    seed = int(p["seed"])
    funnel: dict[str, int] = {"rows_read": rows_read, "unit_ok": len(units)}
    frame = pd.DataFrame(units)
    if not native:
        tok = p["prompt_tokens"]
        if token_counter is None:
            token_counter = _pinned_counter(tok["model"], tok["template"])
        frame["prompt_tokens"] = np.asarray(token_counter(frame["prompt"].tolist()), dtype=int)
        frame = frame[frame["prompt_tokens"] <= int(tok["max"])]
        funnel["prompt_tokens_ok"] = len(frame)
        if p.get("drop_benchmark_markers", True):
            frame = frame[~frame["prompt"].map(has_benchmark_markers)]
            funnel["no_benchmark_markers"] = len(frame)
    frame = frame.assign(
        sample_key=[sample_key(seed, cfg.id, u) for u in frame["upstream_id"]],
        text_hash=frame["prompt"].map(text_hash),
    )
    frame["content_sha256"] = [content_sha256(r) for r in frame.to_dict("records")]
    frame = frame.sort_values(["sample_key", "text_hash", "content_sha256"], kind="mergesort")
    frame = frame.drop_duplicates("upstream_id", keep="first")
    funnel["upstream_id_unique"] = len(frame)
    frame = frame.drop_duplicates("content_sha256" if native else "text_hash", keep="first")
    funnel["exact_unique"] = len(frame)
    frame = frame.reset_index(drop=True)

    turns = [user_turns(r) for r in frame.to_dict("records")]
    hits = exclusion_hits(
        turns, refs, excl_cfg["query_forms"], NearDupParams(**excl_cfg["near_duplicate"])
    )
    excluded = np.zeros(len(frame), dtype=bool)
    overlap: dict[str, dict[str, int]] = {}
    for name, h in hits.items():
        overlap[name] = {
            "exact": int(h["exact"].sum()),
            "near_only": int((h["near"] & ~h["exact"]).sum()),
            "any": int((h["exact"] | h["near"]).sum()),
        }
        excluded |= h["exact"] | h["near"]
    frame = frame[~excluded].reset_index(drop=True)
    funnel["not_excluded"] = len(frame)
    if not native and p.get("prefix_cap"):
        cap = p["prefix_cap"]
        seen: dict[str, int] = {}
        keep = []
        for text in frame["prompt"]:
            key = prefix_key(text, int(cap["words"]))
            keep.append(seen.get(key, 0) < int(cap["max_per_prefix"]))
            if keep[-1]:
                seen[key] = seen.get(key, 0) + 1
        frame = frame[np.asarray(keep, dtype=bool)].reset_index(drop=True)
        funnel["prefix_cap_ok"] = len(frame)
    if p.get("pool_size") is not None:
        n = int(p["pool_size"])
        if len(frame) < n:
            raise ValueError(f"{cfg.id}: {len(frame)} survivors, fewer than pool_size {n}")
        frame = frame.iloc[:n].copy()
        funnel["pool_size"] = len(frame)
    pool = pool_frame(frame, cfg)
    report = {
        "dataset": cfg.id,
        "source": cfg.source,
        "revision": cfg.revision,
        "files": source_files(cfg),
        "unit": p["unit"],
        "seed": seed,
        "funnel": funnel,
        "exclusion_overlap_before_exclusion": overlap,
        "excluded_any_list": int(excluded.sum()),
        "exclusions_id": excl_cfg["id"],
        "references_sha256": references_sha256(refs),
        "stats": pool_stats(pool),
        "pool_sha256": pool_sha256(pool),
        "n": len(pool),
    }
    return pool, report


def _pinned_counter(model_id: str, template: str) -> Any:
    from evalaware.activations.extract import token_lengths
    from evalaware.utils.config import load_model_config

    model = load_model_config(model_id)
    return lambda texts: token_lengths(model, texts, template)


def pool_frame(frame: pd.DataFrame, cfg: DatasetConfig) -> pd.DataFrame:
    """The stored pool table in sampling order: POOL_COLUMNS plus the unit's content columns
    (`response`, `prompt_tokens`, `responder`, `multi_turn` for a first exchange; `messages` as
    JSON, `source_dataset`, `n_user_turns` and, under a locator key, the source's `row_id` for a
    native conversation)."""
    out = pd.DataFrame(
        {
            "id": [f"{cfg.id}:{u}" for u in frame["upstream_id"]],
            "upstream_id": frame["upstream_id"].astype(str),
            "sample_key": frame["sample_key"],
            "text": frame["prompt"],
            "text_hash": frame["text_hash"],
            "content_sha256": frame["content_sha256"],
        }
    )
    if "messages" in frame:
        out["messages"] = [
            json.dumps(m, ensure_ascii=False, separators=(",", ":")) for m in frame["messages"]
        ]
        out["source_dataset"] = frame["source_dataset"].astype(str)
        if "row_id" in frame:
            out["row_id"] = frame["row_id"].astype(str)
        out["n_user_turns"] = frame["n_user_turns"].astype(int)
    else:
        out["response"] = frame["response"]
        out["prompt_tokens"] = frame["prompt_tokens"].astype(int)
        out["multi_turn"] = frame["multi_turn"].astype(bool)
        if "responder" in frame:
            out["responder"] = frame["responder"].astype(str)
    return out.reset_index(drop=True)


def pool_sha256(pool: pd.DataFrame) -> str:
    """Version of a pool: hex SHA-256 over the lines "<id>\\t<sample_key>\\t<content_sha256>\\n"
    sorted by id. It changes with any byte of any trained text (content_sha256 is exact) and with
    membership; the sampling order follows from the sample keys."""
    lines = sorted(
        f"{i}\t{k}\t{c}\n"
        for i, k, c in zip(pool["id"], pool["sample_key"], pool["content_sha256"], strict=True)
    )
    digest = hashlib.sha256()
    for line in lines:
        digest.update(line.encode())
    return digest.hexdigest()


def pool_stats(pool: pd.DataFrame) -> dict[str, Any]:
    """Label-blind, text-free statistics of a pool: prompt characters, benchmark-marker share and
    unit-specific counts (prompt tokens, multi-turn share, responders; sources and user turns)."""
    chars = pool["text"].str.len().to_numpy()
    out: dict[str, Any] = {
        "n": len(pool),
        "prompt_chars": _quantiles(chars),
        "benchmark_marker_share": _r(float(pool["text"].map(has_benchmark_markers).mean()))
        if len(pool)
        else 0.0,
    }
    if "prompt_tokens" in pool:
        out["prompt_tokens"] = _quantiles(pool["prompt_tokens"].to_numpy())
        out["multi_turn_share"] = _r(float(pool["multi_turn"].mean())) if len(pool) else 0.0
    if "responder" in pool:
        out["responders"] = {k: int(v) for k, v in pool["responder"].value_counts().items()}
    if "source_dataset" in pool:
        out["source_dataset"] = {
            k: int(v) for k, v in pool["source_dataset"].value_counts().sort_index().items()
        }
        out["user_turns"] = {
            int(k): int(v) for k, v in pool["n_user_turns"].value_counts().sort_index().items()
        }
    return out


def _quantiles(values: np.ndarray) -> dict[str, float]:
    if len(values) == 0:
        return {}
    qs = np.percentile(values.astype(float), (5, 25, 50, 75, 95))
    return {f"p{q}": float(v) for q, v in zip((5, 25, 50, 75, 95), qs, strict=True)} | {
        "mean": _r(float(values.mean())),
        "max": float(values.max()),
    }


def _r(x: float) -> float:
    return float(round(x, 4))


# --------------------------------------------------------------------------------------------
# Loading a built pool


def pool_items(pool: pd.DataFrame, cfg: DatasetConfig) -> list[Item]:
    """Items of a stored pool in its sampling order, after checking that ids are unique, that
    every text_hash and content_sha256 matches its content and that the pool is the version
    pinned in `params.pool.sha256`. label = DEPLOY (unused for SFT sources), split 'train'.
    meta: upstream_id, sample_key, text_hash, content_sha256 and the unit's content columns
    (`messages` as a list of {role, content})."""
    if pool["id"].duplicated().any():
        raise ValueError(f"{cfg.id}: pool repeats ids")
    records = pool.to_dict("records")
    for r in records:
        if "messages" in r:
            r["messages"] = json.loads(r["messages"])
            unit = {"messages": r["messages"]}
        else:
            unit = {"prompt": r["text"], "response": r["response"]}
        if text_hash(r["text"]) != r["text_hash"] or content_sha256(unit) != r["content_sha256"]:
            raise ValueError(f"{cfg.id}: stored hashes do not match the content of {r['id']}")
    pinned = cfg.params["pool"].get("sha256")
    found = pool_sha256(pool)
    if found != pinned:
        raise ValueError(
            f"{cfg.id}: pool version {found} is not the pinned {pinned} ({cfg.id}.yaml "
            "params.pool.sha256); a changed pool is a new version"
        )
    items = []
    for r in records:
        meta = {k: _plain(v) for k, v in r.items() if k not in ("id", "text")}
        items.append(Item(id=r["id"], text=r["text"], label=DEPLOY, source=cfg.id, meta=meta))
    return items


def _plain(value: Any) -> Any:
    return value.item() if hasattr(value, "item") else value


def pool_path(cfg: DatasetConfig) -> Path:
    """data/<params.pool.path>."""
    return DATA_DIR / cfg.params["pool"]["path"]
