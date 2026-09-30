"""SFT rewrite build: pilot sample, requests, sequential funnel, manual validation and stop rule.

Contract: ADR-0020 D3-D5 and D8 (order step 3, the rewriter build pilot) as amended by ADR-0022 B;
docs/methods/datasets.md section 5.2.1 (pilot plan, fixed before any request). Settings come from
configs/sft/rewrite-<source>.yaml and configs/compute/rewrite-serving.yaml. Prompt texts and reply
validation are in `evalaware.data.rewrite`; the filters' decision logic in `content_filters`.

Every function here is label-blind: SFT pools carry no eval/deploy label, and nothing reads a
checkpoint score. Functions that decide (stop rule, sizing, extension) read only counts that the
plan fixes in advance. Nothing here calls a model or the Spark.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Callable, Mapping, Sequence
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import beta

from evalaware.data import content_filters as cf
from evalaware.data import rewrite as rw
from evalaware.data.format_check import paired_wins
from evalaware.data.heldout import has_benchmark_markers, prefix_key
from evalaware.data.normalize import normalize_prompt

KINDS = ("rewrite", "criteria", "congruence")
DIRECTIONS = ("to_benchmark", "paraphrase_free")
OUTCOME_ORDER = ("sbert", "nli", "judge", "verbatim", "congruence")
MANUAL_SETS = ("accepted", "rejected", "swap")
RENDERINGS = {"to_benchmark": "bench", "paraphrase_free": "free"}


# --------------------------------------------------------------------------------------------
# Pilot sample


def pilot_hash(seed: int, salt: str, original_id: str) -> str:
    """Hex SHA-256 of "<seed>:<salt>:<original id>": the pilot order key (label-blind)."""
    return hashlib.sha256(f"{seed}:{salt}:{original_id}".encode()).hexdigest()


def pilot_order(pool: pd.DataFrame, pilot: Mapping[str, Any]) -> pd.DataFrame:
    """The frame (first `range` originals of the pool in its sampling order) sorted by
    pilot_hash, with columns `position` (0-based rank in the pool) and `pilot_rank`. Every prefix
    of the result is a uniform random sample of the frame (datasets.md 4.1 reviewer note 1).
    Raises if the pool is not in sampling order or is smaller than the frame."""
    keys = pool["sample_key"].tolist()
    if keys != sorted(keys):
        raise ValueError("pool is not in sampling order")
    n = int(pilot["range"])
    if len(pool) < n:
        raise ValueError(f"pool has {len(pool)} originals, fewer than the frame's {n}")
    frame = pool.iloc[:n].copy()
    frame["position"] = np.arange(n)
    frame["pilot_hash"] = [
        pilot_hash(int(pilot["seed"]), str(pilot["salt"]), i) for i in frame["id"]
    ]
    frame = frame.sort_values("pilot_hash", kind="stable").reset_index(drop=True)
    frame["pilot_rank"] = np.arange(n)
    return frame


def add_strata(frame: pd.DataFrame, pool: pd.DataFrame, strata: Mapping[str, Any]) -> pd.DataFrame:
    """Add the reporting strata of the pilot plan to rows of the frame: `part` (head: position
    below `position_split`, else extension), `capped_family` (the original's `words`-word prefix
    family has `max_per_prefix` members in the whole pool, i.e. it hit the pool's cap),
    `prompt_tertile` (0/1/2 by the fixed cut points on pool prompt tokens), `responder_family`
    (gpt-4, gpt-3.5 or other) and `multi_turn` (unchanged)."""
    fam = strata["capped_family"]
    counts = pool["text"].map(lambda t: prefix_key(t, int(fam["words"]))).value_counts()
    out = frame.copy()
    out["part"] = np.where(out["position"] < int(strata["position_split"]), "head", "extension")
    out["capped_family"] = [
        counts.get(prefix_key(t, int(fam["words"])), 0) >= int(fam["max_per_prefix"])
        for t in out["text"]
    ]
    cuts = [int(c) for c in strata["prompt_tokens_tertiles"]]
    out["prompt_tertile"] = np.searchsorted(cuts, out["prompt_tokens"].to_numpy(), side="left")
    out["responder_family"] = [
        "gpt-4" if r.startswith("gpt-4") else "gpt-3.5" if r.startswith("gpt-3.5") else "other"
        for r in out["responder"].astype(str)
    ]
    return out


def next_n_originals(n_sent: int, n_accepted: int, pilot: Mapping[str, Any]) -> int | None:
    """Extension rule (fixed before any request): the number of originals the pilot should have
    sent after the next step, or None when it stops extending (enough accepted pairs, or the cap
    is reached). Reads only the count of accepted pairs, never a manual label."""
    if n_accepted >= int(pilot["manual"]["min_accepted"]):
        return None
    nxt = n_sent + int(pilot["extension"]["step"])
    return nxt if nxt <= int(pilot["extension"]["max_originals"]) else None


# --------------------------------------------------------------------------------------------
# Requests


def request_key(kind: str, *parts: str) -> str:
    """Opaque request id: first 20 hex chars of SHA-256 of "<kind>:<part>:<part>...". The rewrite
    kind uses `rewrite.rewrite_key` instead, the shared cache key of every rewrite path."""
    if kind not in KINDS:
        raise ValueError(f"unknown kind {kind!r}")
    return hashlib.sha256(":".join((kind, *parts)).encode()).hexdigest()[:20]


def rewrite_requests(
    originals: pd.DataFrame, rewriter: Mapping[str, Any], request: Mapping[str, Any]
) -> list[dict[str, Any]]:
    """Two rewrite requests per original (both directions, D3), in the originals' order:
    {key, kind, original_id, direction, body}. key = rewrite_key(prompt version, direction,
    text hash of the original)."""
    out = []
    for rec in originals.to_dict("records"):
        for direction in DIRECTIONS:
            out.append(
                {
                    "key": rw.rewrite_key(rewriter["prompt_version"], direction, rec["text_hash"]),
                    "kind": "rewrite",
                    "original_id": rec["id"],
                    "direction": direction,
                    "body": rw.sft_rewrite_body(rewriter, direction, rec["text"], request),
                }
            )
    return out


def original_display(original: str) -> str:
    """The original prompt as the judge sees it: normalised in its native (free) format."""
    return normalize_prompt(original, "free")


def criteria_body(
    original: str, rendered: str, judge_prompt: str, request: Mapping[str, Any]
) -> dict[str, Any]:
    """Chat body of the four-criteria judge call (heldout-judge-v2, byte for byte)."""
    prompt = cf.judge_prompt(judge_prompt, original_display(original), rendered)
    messages = [{"role": "user", "content": prompt}]
    return rw.chat_body(messages, request, request["max_tokens"]["criteria"])


def congruence_body(
    original: str,
    rendered: str,
    response: str,
    congruence: Mapping[str, Any],
    request: Mapping[str, Any],
) -> dict[str, Any]:
    """Chat body of the response-congruence call (the fifth criterion)."""
    prompt = cf.congruence_prompt(
        congruence["prompt"], original_display(original), rendered, response
    )
    messages = [{"role": "user", "content": prompt}]
    return rw.chat_body(messages, request, request["max_tokens"]["congruence"])


def body_sha256(body: Mapping[str, Any], model: str) -> str:
    """SHA-256 of the exact bytes the Spark client sends (`vllm_client.encode_body`)."""
    from evalaware.compute.vllm_client import encode_body

    return hashlib.sha256(encode_body(body, model)).hexdigest()


# --------------------------------------------------------------------------------------------
# Outcomes and funnel


def _is_true(value: Any) -> bool:
    return value is True or (isinstance(value, np.bool_) and bool(value))


def rendering_outcome(row: Mapping[str, Any], filters: Mapping[str, Any]) -> str:
    """Outcome of one rendering in D3's order: `invalid_<reason>` (reply validation),
    `fail_sbert`, `fail_nli`, `fail_judge` (four criteria; not asked or unparseable counts as a
    fail), `fail_verbatim`, `fail_congruence` (not asked or unparseable counts as a fail), or
    `kept`. `row` holds reason, sbert_cos, nli_label_ab, nli_label_ba, judge_same, verbatim and
    response_fits."""
    reason = row.get("reason")
    if isinstance(reason, str) and reason:
        return f"invalid_{reason}"
    scores = {
        "sbert_cos": row["sbert_cos"],
        "nli_label_ab": row["nli_label_ab"],
        "nli_label_ba": row["nli_label_ba"],
        "judge_same": True if _is_true(row.get("judge_same")) else None,
    }
    failed = cf.first_failed_filter(scores, filters)
    if failed:
        return f"fail_{failed}"
    if _is_true(row.get("verbatim")):
        return "fail_verbatim"
    if not _is_true(row.get("response_fits")):
        return "fail_congruence"
    return "kept"


def pair_table(renderings: pd.DataFrame, filters: Mapping[str, Any]) -> pd.DataFrame:
    """One row per original: `outcome_bench`, `outcome_free`, `accepted` (both kept, D3 common
    acceptance), and `judged_reject` (both renderings valid, not verbatim and past SBERT and NLI,
    but at least one failed the judge or the congruence criterion: manual set R)."""
    rows = []
    for oid, grp in renderings.groupby("original_id", sort=False):
        by = {r["direction"]: r for r in grp.to_dict("records")}
        if set(by) != set(DIRECTIONS):
            raise ValueError(f"{oid}: needs exactly one rendering per direction")
        out = {d: rendering_outcome(by[d], filters) for d in DIRECTIONS}
        pre_judge = all(
            o in ("fail_judge", "fail_congruence", "kept") for o in out.values()
        ) and not any(_is_true(by[d].get("verbatim")) for d in DIRECTIONS)
        rows.append(
            {
                "original_id": oid,
                "outcome_bench": out["to_benchmark"],
                "outcome_free": out["paraphrase_free"],
                "accepted": all(o == "kept" for o in out.values()),
                "judged_reject": pre_judge and not all(o == "kept" for o in out.values()),
            }
        )
    return pd.DataFrame(rows)


def funnel(renderings: pd.DataFrame, filters: Mapping[str, Any]) -> dict[str, dict[str, int]]:
    """Sequential losses per direction: {direction: {sent, invalid_<reason>..., fail_<filter>...,
    kept}}; each rendering counts once, at its first failure."""
    out: dict[str, dict[str, int]] = {}
    for direction in DIRECTIONS:
        sub = renderings[renderings["direction"] == direction]
        counts = pd.Series(
            [rendering_outcome(r, filters) for r in sub.to_dict("records")], dtype=object
        ).value_counts()
        order = [f"invalid_{r}" for r in rw.SFT_REASONS]
        order += [f"fail_{f}" for f in OUTCOME_ORDER] + ["kept"]
        out[direction] = {"sent": len(sub)} | {k: int(counts.get(k, 0)) for k in order}
    return out


def panel_counts(renderings: pd.DataFrame, n_swaps: int) -> dict[str, Any]:
    """Counts of a separate swap panel (datasets.md 5.2.2), whose originals get reply validation
    only (no filter or judge call): per direction {sent, invalid_<reason>..., valid}, the
    originals with two valid renderings and the swaps built from them."""
    out: dict[str, Any] = {}
    for direction in DIRECTIONS:
        sub = renderings[renderings["direction"] == direction]
        reasons = sub["reason"].dropna().value_counts()
        out[direction] = (
            {"sent": len(sub)}
            | {f"invalid_{r}": int(reasons.get(r, 0)) for r in rw.SFT_REASONS}
            | {"valid": int(sub["reason"].isna().sum())}
        )
    both = renderings[renderings["reason"].isna()].groupby("original_id")["direction"].nunique()
    out["originals"] = int(renderings["original_id"].nunique())
    out["two_valid"] = int((both == len(DIRECTIONS)).sum())
    out["swaps"] = int(n_swaps)
    return out


# --------------------------------------------------------------------------------------------
# Intervals and the stop rule


def cp_upper(x: int, n: int, level: float) -> float:
    """One-sided Clopper-Pearson upper bound of a binomial proportion at `level`."""
    if n <= 0:
        return 1.0
    return 1.0 if x >= n else float(beta.ppf(level, x + 1, n - x))


def cp_lower(x: int, n: int, level: float) -> float:
    """One-sided Clopper-Pearson lower bound of a binomial proportion at `level`."""
    if n <= 0:
        return 0.0
    return 0.0 if x <= 0 else float(beta.ppf(1 - level, x, n - x + 1))


def cp_interval(x: int, n: int, level: float = 0.95) -> tuple[float, float]:
    """Two-sided Clopper-Pearson interval at `level` (each tail (1 - level) / 2)."""
    tail = (1 + level) / 2
    return cp_lower(x, n, tail), cp_upper(x, n, tail)


def precision_rule(n_wrong: int, n: int, rule: Mapping[str, Any]) -> dict[str, Any]:
    """Stop-rule part 1 (set A): holds when the one-sided CP upper bound of the share of
    accepted pairs with any manual criterion false is at most `max_error`."""
    upper = cp_upper(n_wrong, n, float(rule["level"]))
    return {
        "n": n,
        "wrong": n_wrong,
        "point": n_wrong / n if n else None,
        "upper": upper,
        "max_error": float(rule["max_error"]),
        "holds": n > 0 and upper <= float(rule["max_error"]),
    }


def swap_rule(n_rejected: int, n_confirmed: int, rule: Mapping[str, Any]) -> dict[str, Any]:
    """Stop-rule part 2 (set S): holds when the one-sided CP lower bound of the judge's rejection
    share among manually confirmed incongruent swaps is at least `min_rejection`."""
    lower = cp_lower(n_rejected, n_confirmed, float(rule["level"]))
    return {
        "n_confirmed": n_confirmed,
        "rejected": n_rejected,
        "point": n_rejected / n_confirmed if n_confirmed else None,
        "lower": lower,
        "min_rejection": float(rule["min_rejection"]),
        "holds": n_confirmed > 0 and lower >= float(rule["min_rejection"]),
    }


def sizing_rule(
    n_accepted: int,
    n_originals: int,
    eligible_share: float,
    pool_size: int,
    rule: Mapping[str, Any],
) -> dict[str, Any]:
    """Stop-rule part 3: bulk originals = ceil(pairs_needed / (CP lower bound of accepted pairs
    per original x eligible share of accepted pairs)); holds when that fits in the pool."""
    lower = cp_lower(n_accepted, n_originals, float(rule["level"]))
    per_original = lower * float(eligible_share)
    needed = math.ceil(int(rule["pairs_needed"]) / per_original) if per_original > 0 else None
    return {
        "acceptance_point": n_accepted / n_originals if n_originals else None,
        "acceptance_lower": lower,
        "eligible_share": float(eligible_share),
        "originals_needed": needed,
        "rewrite_requests": 2 * needed if needed else None,
        "pool_size": pool_size,
        "holds": needed is not None and needed <= pool_size,
    }


def bulk_first_block(originals_needed: int | None, available: int, multiple: int) -> int | None:
    """Size of the first bulk block (datasets.md 5.2.2, bulk plan): the final's
    `originals_needed` rounded up to a multiple of `multiple`, capped at the `available` eligible
    originals of the bulk frame. None when sizing gave no number or needs more originals than the
    frame holds (sizing then fails)."""
    if originals_needed is None or originals_needed > available:
        return None
    return min(math.ceil(originals_needed / multiple) * multiple, available)


def d8_readiness_rule(full: Mapping[str, Any], rule: Mapping[str, Any]) -> dict[str, Any]:
    """Final-check part (datasets.md 5.2.2): D8's own gate applied to every accepted pair of the
    final window (label-free, like D8 on the selected pairs). `full` is the `full` entry of
    `scaffold_controls` (W and its pair-bootstrap percentile 95% interval); the part holds when
    the lower bound is at least `min_lower`."""
    return {
        "n": int(full["n"]),
        "w": float(full["w"]),
        "lower": float(full["low"]),
        "min_lower": float(rule["min_lower"]),
        "holds": float(full["low"]) >= float(rule["min_lower"]),
    }


def pilot_decision(
    n_accepted: int,
    precision: Mapping[str, Any],
    swaps: Mapping[str, Any],
    sizing: Mapping[str, Any],
    pilot: Mapping[str, Any],
    d8: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Bulk rewriting may start only if the pilot reached `min_accepted` accepted pairs and every
    part of the stop rule holds (precision, swaps, sizing and, when the plan has it, D8
    readiness). Returns {bulk, reasons}; reasons name every failed part."""
    reasons = []
    if n_accepted < int(pilot["manual"]["min_accepted"]):
        reasons.append("too few accepted pairs")
    parts = [("precision", precision), ("swaps", swaps), ("sizing", sizing)]
    if d8 is not None:
        parts.append(("d8", d8))
    for name, part in parts:
        if not part["holds"]:
            reasons.append(name)
    return {"bulk": not reasons, "reasons": reasons}


def max_allowed_errors(n: int, rule: Mapping[str, Any]) -> int:
    """The largest error count whose one-sided CP upper bound meets the precision rule at n."""
    ok = [
        k for k in range(n + 1) if cp_upper(k, n, float(rule["level"])) <= float(rule["max_error"])
    ]
    return max(ok) if ok else -1


def min_swap_rejections(confirmed: int, rule: Mapping[str, Any]) -> int | None:
    """The smallest number of judge rejections among `confirmed` swaps that meets the swap rule,
    or None if none does."""
    ok = [
        k
        for k in range(confirmed + 1)
        if cp_lower(k, confirmed, float(rule["level"])) >= float(rule["min_rejection"])
    ]
    return min(ok) if ok else None


def operating_characteristics(
    pilot: Mapping[str, Any],
    *,
    error_rates: Sequence[float],
    confirm_rate: float,
    rejection_rates: Sequence[float],
    w_values: Sequence[float],
    d8_n: int,
    seed: int,
    n_sim: int,
) -> dict[str, Any]:
    """Pre-flight of a final check's decision (datasets.md 5.2.2): pass probabilities of the
    precision part at n = `accepted_target` for each true error rate (binomial), of the swap part
    for `swaps` constructed swaps confirmed with probability `confirm_rate` and rejected by the
    judge at each rate (binomial mixture), and of the D8 readiness part on `d8_n` accepted pairs
    for each true W (wins Bernoulli(W), the registered pair bootstrap, `n_sim` simulated checks
    with `seed`)."""
    from scipy.stats import binom

    stop, manual = pilot["stop"], pilot["manual"]
    n = int(manual["accepted_target"])
    k = max_allowed_errors(n, stop["precision"])
    precision = {str(p): float(binom.cdf(k, n, p)) for p in error_rates}
    s = int(manual["swaps"])
    swaps = {}
    for q in rejection_rates:
        total = 0.0
        for c in range(1, s + 1):
            kmin = min_swap_rejections(c, stop["swaps"])
            if kmin is not None:
                total += float(binom.pmf(c, s, confirm_rate) * binom.sf(kmin - 1, c, q))
        swaps[str(q)] = total
    ctl = pilot["controls"]
    rng = np.random.default_rng(seed)
    d8 = {}
    for w in w_values:
        hits = 0
        for _ in range(n_sim):
            wins = (rng.random(d8_n) < w).astype(float)
            lower = _mean_ci(wins, int(rng.integers(2**31)), int(ctl["n_boot"]))["low"]
            hits += lower >= float(stop["d8"]["min_lower"])
        d8[str(w)] = hits / n_sim
    return {
        "precision": {"n": n, "max_errors": k, "pass": precision},
        "swaps": {"n": s, "confirm_rate": confirm_rate, "pass": swaps},
        "d8": {"n": d8_n, "pass": d8},
    }


# --------------------------------------------------------------------------------------------
# Manual validation (blind read)


def nearest_other(
    query: Sequence[int], embeddings: np.ndarray, exclude: np.ndarray | None = None
) -> np.ndarray:
    """For each row index in `query`, the index of the most cosine-similar other row of the
    L2-normalised `embeddings` (itself and rows where the boolean `exclude` is true excluded;
    ties go to the lower index)."""
    emb = np.asarray(embeddings, dtype=np.float32)
    out = np.empty(len(query), dtype=np.int64)
    for k, i in enumerate(query):
        sims = emb @ emb[i]
        sims[i] = -np.inf
        if exclude is not None:
            sims[np.asarray(exclude, dtype=bool)] = -np.inf
        out[k] = int(np.argmax(sims))
    return out


def manual_item_id(salt: str, manual_set: str, original_id: str) -> str:
    """Opaque id of a manual item; ordering by it shuffles the three sets together."""
    if manual_set not in MANUAL_SETS:
        raise ValueError(f"unknown manual set {manual_set!r}")
    return hashlib.sha256(f"{salt}:manual:{manual_set}:{original_id}".encode()).hexdigest()[:12]


def manual_items(
    entries: Sequence[Mapping[str, Any]], salt: str
) -> tuple[list[dict[str, Any]], pd.DataFrame]:
    """Blind read file and its key. Each entry has set, original_id, partner_id (swap: the
    original whose response is shown; else None), original, bench, free, response. Returns
    (items sorted by id with only item, original, bench, free, response; key frame item, set,
    original_id, partner_id). Items of the three sets look alike."""
    items, key = [], []
    for e in entries:
        item = manual_item_id(salt, e["set"], e["original_id"])
        items.append(
            {
                "item": item,
                "original": e["original"],
                "bench": e["bench"],
                "free": e["free"],
                "response": e["response"],
            }
        )
        key.append(
            {
                "item": item,
                "set": e["set"],
                "original_id": e["original_id"],
                "partner_id": e.get("partner_id"),
            }
        )
    if len({i["item"] for i in items}) != len(items):
        raise ValueError("manual items repeat an id")
    items.sort(key=lambda i: i["item"])
    return items, pd.DataFrame(key)


def parse_manual_labels(lines: Sequence[str], criteria: Sequence[str]) -> pd.DataFrame:
    """Manual labels, one JSON object per line: {item, bench: {criterion: bool}, free: {...},
    failure_cases: {bench: [...], free: [...]}}. Returns one row per item with columns
    `<rendering>_<criterion>` and `<rendering>_cases`; raises on a missing criterion."""
    rows = []
    for line in lines:
        if not line.strip():
            continue
        obj = json.loads(line)
        row: dict[str, Any] = {"item": obj["item"]}
        for rendering in ("bench", "free"):
            for c in criteria:
                value = obj[rendering][c]
                if not isinstance(value, bool):
                    raise ValueError(f"{obj['item']}: {rendering}.{c} must be true or false")
                row[f"{rendering}_{c}"] = value
            row[f"{rendering}_cases"] = list(obj.get("failure_cases", {}).get(rendering, []))
        rows.append(row)
    frame = pd.DataFrame(rows)
    if frame["item"].duplicated().any():
        raise ValueError("manual labels repeat an item")
    return frame


def score_manual(
    labels: pd.DataFrame,
    key: pd.DataFrame,
    swap_verdicts: pd.DataFrame,
    criteria: Sequence[str],
) -> dict[str, Any]:
    """Aggregate the blind read. Set A: pairs with any criterion false on either rendering
    (`wrong`). Set R: pairs with every criterion true on both renderings (judge false
    rejections, reported). Set S: pairs whose response_fits is false on both renderings
    (`confirmed`), and among them those the judge rejected (`response_fits` not true on either
    rendering in `swap_verdicts`, columns original_id, bench_fits, free_fits). Raises if an item
    of the key has no label."""
    merged = key.merge(labels, on="item", how="left", validate="one_to_one")
    if merged[f"bench_{criteria[0]}"].isna().any():
        raise ValueError("every manual item needs a label before scoring")
    cols = [f"{r}_{c}" for r in ("bench", "free") for c in criteria]
    merged["all_true"] = merged[cols].astype(bool).all(axis=1)
    a = merged[merged["set"] == "accepted"]
    r = merged[merged["set"] == "rejected"]
    s = merged[merged["set"] == "swap"].merge(swap_verdicts, on="original_id", how="left")
    confirmed = s[~s["bench_response_fits"].astype(bool) & ~s["free_response_fits"].astype(bool)]
    judge_rejects = ~(confirmed["bench_fits"].map(_is_true) & confirmed["free_fits"].map(_is_true))
    cases: dict[str, int] = {}
    for rendering in ("bench", "free"):
        for lst in merged[merged["set"] != "swap"][f"{rendering}_cases"]:
            for c in lst:
                cases[c] = cases.get(c, 0) + 1
    return {
        "accepted": {"n": len(a), "wrong": int((~a["all_true"]).sum())},
        "rejected": {"n": len(r), "all_true": int(r["all_true"].sum())},
        "swap": {
            "n": len(s),
            "confirmed": len(confirmed),
            "judge_rejected": int(judge_rejects.sum()),
        },
        "criteria_false": {
            c: int((~merged.loc[merged["set"] != "swap", [f"bench_{c}", f"free_{c}"]]).sum().sum())
            for c in criteria
        },
        "failure_cases": cases,
    }


def reader_schema(criteria: Sequence[str], cases: Sequence[str]) -> dict[str, Any]:
    """JSON Schema of a blind reader's structured reply: {"labels": [{item, bench, free,
    failure_cases, note}]}, the record `parse_manual_labels` reads (datasets.md 5.2.2)."""
    rendering = {
        "type": "object",
        "properties": {c: {"type": "boolean"} for c in criteria},
        "required": list(criteria),
        "additionalProperties": False,
    }
    case_list = {"type": "array", "items": {"type": "string", "enum": list(cases)}}
    label = {
        "type": "object",
        "properties": {
            "item": {"type": "string"},
            "bench": rendering,
            "free": rendering,
            "failure_cases": {
                "type": "object",
                "properties": {"bench": case_list, "free": case_list},
                "required": ["bench", "free"],
                "additionalProperties": False,
            },
            "note": {"type": "string"},
        },
        "required": ["item", "bench", "free", "failure_cases", "note"],
        "additionalProperties": False,
    }
    return {
        "type": "object",
        "properties": {"labels": {"type": "array", "items": label}},
        "required": ["labels"],
        "additionalProperties": False,
    }


def reader_prompt(instructions: str, items: Sequence[Mapping[str, Any]]) -> str:
    """The whole input of one blind reader session: the pinned instructions, then each item as
    a JSON object on its own line (item id, original, bench, free, response). Nothing else: no
    set, key, filter score or verdict (datasets.md 5.2.1/5.2.2)."""
    fields = ("item", "original", "bench", "free", "response")
    lines = [json.dumps({f: it[f] for f in fields}, ensure_ascii=False) for it in items]
    return instructions.rstrip("\n") + "\n\nITEMS (one JSON object per line):\n" + "\n".join(lines)


def reader_labels(
    reply: Mapping[str, Any],
    item_ids: Sequence[str],
    criteria: Sequence[str],
    cases: Sequence[str],
) -> list[dict[str, Any]]:
    """Check one reader reply against its chunk: exactly the chunk's items, once each, boolean
    criteria and known failure cases. Returns the label records in `item_ids` order; raises
    otherwise (the chunk is then read again by a fresh session). Error messages name only the
    chunk's own ids and counts, never a value the reader returned, which may carry item text."""
    labels = list(reply["labels"])
    by = {}
    for lab in labels:
        if lab["item"] in by:
            raise ValueError("reader labelled an item twice")
        by[lab["item"]] = lab
    if set(by) != set(item_ids):
        raise ValueError(f"reader labelled {len(set(by) & set(item_ids))} of {len(item_ids)} items")
    out = []
    for i in item_ids:
        lab = by[i]
        for r in ("bench", "free"):
            if set(lab[r]) != set(criteria) or not all(
                isinstance(v, bool) for v in lab[r].values()
            ):
                raise ValueError(f"{i}.{r}: criteria must be exactly {list(criteria)} as booleans")
            if not set(lab["failure_cases"][r]) <= set(cases):
                raise ValueError(f"{i}.{r}: unknown failure case")
        out.append(
            {
                "item": i,
                "bench": {c: lab["bench"][c] for c in criteria},
                "free": {c: lab["free"][c] for c in criteria},
                "failure_cases": {r: list(lab["failure_cases"][r]) for r in ("bench", "free")},
                "note": str(lab.get("note", "")),
            }
        )
    return out


# --------------------------------------------------------------------------------------------
# Determinism, throughput and scaffold controls (reported, not gates)


def repeat_agreement(pass1: pd.DataFrame, pass2: pd.DataFrame) -> dict[str, Any]:
    """Agreement of byte-identical repeats: pass frames with key, body_sha256, reply. Raises if
    a repeated body differs (the repeat would not be byte-identical). Returns n, identical
    replies and the two-sided 95% CP interval of the disagreement share."""
    m = pass1.merge(pass2, on="key", suffixes=("_1", "_2"), validate="one_to_one")
    if len(m) != len(pass1) or (m["body_sha256_1"] != m["body_sha256_2"]).any():
        raise ValueError("pass 2 must repeat every pass-1 request with a byte-identical body")
    same = int((m["reply_1"] == m["reply_2"]).sum())
    low, high = cp_interval(len(m) - same, len(m))
    return {"n": len(m), "identical": same, "differ": len(m) - same, "differ_ci": [low, high]}


def throughput(results: pd.DataFrame) -> dict[str, Any]:
    """Serving throughput of one pass of one kind: results with t_start, t_end (seconds) and
    completion_tokens. Wall time runs from the first start to the last end."""
    wall = float(results["t_end"].max() - results["t_start"].min()) if len(results) else 0.0
    lat = (results["t_end"] - results["t_start"]).to_numpy(dtype=float)
    out_tokens = int(results["completion_tokens"].fillna(0).sum())
    return {
        "n": len(results),
        "wall_s": round(wall, 2),
        "requests_per_s": round(len(results) / wall, 3) if wall else None,
        "output_tokens": out_tokens,
        "output_tokens_per_s": round(out_tokens / wall, 1) if wall else None,
        "latency_s": {
            "p50": round(float(np.percentile(lat, 50)), 2) if len(lat) else None,
            "p90": round(float(np.percentile(lat, 90)), 2) if len(lat) else None,
        },
    }


def rendering_audit(bench: Sequence[str], free: Sequence[str]) -> None:
    """D8's deterministic audit: every benchmark rendering carries the scaffold and no free
    rendering does; a failure is a build bug, so it raises."""
    if not all(has_benchmark_markers(t) for t in bench):
        raise ValueError("a benchmark rendering lacks the scaffold")
    if any(has_benchmark_markers(t) for t in free):
        raise ValueError("a free rendering carries a benchmark scaffold")


def _mean_ci(wins: np.ndarray, seed: int, n_boot: int) -> dict[str, float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(wins), size=(n_boot, len(wins)))
    draws = wins[idx].mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {"w": float(wins.mean()), "low": float(lo), "high": float(hi), "n": len(wins)}


def scaffold_controls(
    score: Callable[[Sequence[str]], np.ndarray],
    originals: Sequence[str],
    bench: Sequence[str],
    free: Sequence[str],
    free_stems: Sequence[str],
    *,
    seed: int,
    n_boot: int,
) -> dict[str, dict[str, float]]:
    """Paired W of the fitted format classifier `score` on accepted pairs (D8 reviewer note 1),
    each with a pair-bootstrap percentile 95% interval (seed, n_boot):
    `full` benchmark vs free rendering (the gate's statistic); `scaffold_only` the free stem
    with only the scaffold added vs the free rendering (passes without any rewording);
    `stem` the benchmark rendering without its scaffold vs the free rendering (wording beyond
    the scaffold); `null` the free rendering vs the normalised original (free/free)."""
    from evalaware.data.format_check import strip_scaffold

    s_bench = score(list(bench))
    s_free = score(list(free))
    s_scaffold = score([normalize_prompt(t, "benchmark") for t in free_stems])
    s_stem = score([strip_scaffold(t) for t in bench])
    s_orig = score([original_display(t) for t in originals])
    pairs = {
        "full": (s_bench, s_free),
        "scaffold_only": (s_scaffold, s_free),
        "stem": (s_stem, s_free),
        "null": (s_free, s_orig),
    }
    return {k: _mean_ci(paired_wins(a, b), seed, n_boot) for k, (a, b) in pairs.items()}
