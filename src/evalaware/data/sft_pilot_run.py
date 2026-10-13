"""Stages of the SFT rewriter build pilot: files, Spark round trips and local filters.

Contract: docs/methods/datasets.md sections 5.2.1 (v1 pilot plan) and 5.2.2 (P1 development
candidates and final check) and the rules in `evalaware.data.sft_rewrite`. Each stage reads the
previous stage's files under `data/processed/sft-rewrite/<pool>/<stage>/` (gitignored: WildChat
text; `stage` from the config, "pilot" for v1) and writes its own, so a stage can be rerun or
resumed; request files grow when the pilot extends, and the Spark client skips requests it has
already answered. Stages, in order:

1. `plan(n)`: pilot order over the frame with strata; rewrite requests for the first n originals
   (with a `window`: the first n eligible originals of the window) plus, with a `swap_window`,
   every eligible original of that separate swap panel.
2. `serve(role)` / `stop()`: pinned servers on the Spark, with readiness and resolved settings.
3. `send(kind, pass)`: upload the kind's requests and the client, run it, fetch the results.
4. `score_rewrites()`: validate pass-1 replies, render, SBERT and NLI; criteria requests.
5. `apply_criteria()`: judge verdicts; congruence requests (own responses and swap controls).
6. `apply_congruence()`: congruence verdicts, pair table, the extension decision.
7. `manual_file()`: the blind read (sets A, R, S) and its key; with reader sessions,
   `reader_chunks()`, `blind_reader.read_chunk()` per chunk and `merge_labels()` (the freeze).
8. `report()`: funnel, strata, stop rule, sizing, determinism, throughput, controls (aggregates).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from evalaware.compute import serving as sv
from evalaware.compute.spark import SparkAccess
from evalaware.data import content_filters as cf
from evalaware.data import rewrite as rw
from evalaware.data import sft_rewrite as sr
from evalaware.data.sft_sources import pool_items, pool_path
from evalaware.utils.config import (
    ServingConfig,
    SFTRewriteConfig,
    SparkConfig,
    load_dataset_config,
    load_serving_config,
    load_sft_rewrite_config,
    load_spark_config,
)
from evalaware.utils.logging import get_logger
from evalaware.utils.paths import DATA_DIR

log = get_logger(__name__)
ROLE_OF_KIND = {"rewrite": "rewriter", "criteria": "judge", "congruence": "judge"}
MANUAL_CRITERIA_FILE = "labels.jsonl"


class Pilot:
    """Paths and configs of one pilot (one rewrite config)."""

    def __init__(self, name: str = "rewrite-wildchat") -> None:
        self.conf: SFTRewriteConfig = load_sft_rewrite_config(name)
        self.serving: ServingConfig = load_serving_config(self.conf.serving)
        self.spark: SparkConfig = load_spark_config(self.serving.platform)
        v2 = load_dataset_config(self.conf.filters["of"]).params["build"]["filters"]
        if v2["judge"]["prompt_version"] != self.conf.filters["judge_prompt_version"]:
            raise ValueError("the judge prompt version differs from the referenced filters")
        self.filters = v2
        stage = self.conf.stage
        self.root = DATA_DIR / "processed" / "sft-rewrite" / self.conf.pool / stage
        self.remote = f"{self.spark.layout['work']}/sft-rewrite/{self.conf.pool}/{stage}"

    def path(self, *parts: str) -> Path:
        p = self.root.joinpath(*parts)
        p.parent.mkdir(parents=True, exist_ok=True)
        return p

    def access(self) -> SparkAccess:
        return SparkAccess(self.spark)


# ------------------------------------------------------------------------------------------ files


def _write_requests(p: Pilot, kind: str, reqs: list[dict[str, Any]]) -> None:
    """Write `requests/<kind>.jsonl` ({key, body}) and `requests/<kind>-meta.parquet` (the other
    fields); keys must be unique."""
    keys = [r["key"] for r in reqs]
    if len(set(keys)) != len(keys):
        raise ValueError(f"{kind}: request keys repeat")
    with p.path("requests", f"{kind}.jsonl").open("w", encoding="utf-8") as fh:
        for r in reqs:
            fh.write(json.dumps({"key": r["key"], "body": r["body"]}, ensure_ascii=False) + "\n")
    meta = pd.DataFrame([{k: v for k, v in r.items() if k != "body"} for r in reqs])
    meta.to_parquet(p.path("requests", f"{kind}-meta.parquet"), index=False)


def results(p: Pilot, kind: str, pass_index: int) -> pd.DataFrame:
    """The last record per key of one pass in `results/<kind>.jsonl` (an `ok` record wins)."""
    path = p.path("results", f"{kind}.jsonl")
    if not path.exists():
        return pd.DataFrame(columns=["key", "status", "reply", "finish_reason", "body_sha256"])
    # JSONL lines end at "\n" only: texts may hold U+2028 or U+0085, which splitlines() splits on
    rows = [json.loads(x) for x in path.read_text(encoding="utf-8").split("\n") if x.strip()]
    frame = pd.DataFrame([r for r in rows if r["pass"] == pass_index])
    if frame.empty:
        return frame
    frame["ok"] = frame["status"] == "ok"
    frame = frame.sort_values(["key", "ok"], kind="stable").drop_duplicates("key", keep="last")
    return frame.drop(columns="ok").reset_index(drop=True)


def _order(p: Pilot) -> pd.DataFrame:
    return pd.read_parquet(p.path("order.parquet"))


def eligibility(p: Pilot, ids: pd.Series) -> np.ndarray:
    """Boolean eligibility of the originals `ids` under the config's rule (datasets.md 5.2.2),
    all true without one. Raises unless the table matches its pinned digest."""
    from evalaware.data.sft_sources import language_table_sha256

    e = p.conf.eligibility
    if e is None:
        return np.ones(len(ids), dtype=bool)
    table = pd.read_parquet(DATA_DIR / e["table"]["path"])
    if language_table_sha256(table) != e["table"]["sha256"]:
        raise ValueError(f"{e['rule']}: the eligibility table is not the pinned version")
    tag = table.set_index("id")[e["field"]]
    missing = set(ids) - set(tag.index)
    if missing:
        raise ValueError(f"{e['rule']}: {len(missing)} originals have no eligibility entry")
    return (tag.loc[list(ids)] == e["equals"]).to_numpy()


def select_sent(order: pd.DataFrame, eligible: np.ndarray, pilot: dict, n: int) -> pd.DataFrame:
    """The originals a stage sends, in pilot order, with column `role`: `main` (the first n
    eligible originals, within `window` if the plan has one) and `swap` (every eligible
    original of `swap_window`, the separate swap panel). Label-blind: reads ranks and the
    eligibility rule only."""
    rank = order["pilot_rank"].to_numpy()
    ok = np.asarray(eligible, dtype=bool)
    win = pilot.get("window")
    in_main = ok if win is None else ok & (rank >= int(win["start"])) & (rank < int(win["stop"]))
    main = order[in_main].head(n).assign(role="main")
    sw = pilot.get("swap_window")
    if sw is None:
        return main.reset_index(drop=True)
    in_swap = ok & (rank >= int(sw["start"])) & (rank < int(sw["stop"]))
    return pd.concat([main, order[in_swap].assign(role="swap")], ignore_index=True)


def _sent(p: Pilot) -> pd.DataFrame:
    """Sent originals with their role; the v1 pilot, which stored only a count, sent the first
    n originals of the order, all `main`."""
    path = p.path("sent.parquet")
    if path.exists():
        return pd.read_parquet(path)
    n = int(json.loads(p.path("sent.json").read_text())["n_originals"])
    return _order(p).head(n).assign(role="main")


def _main_ids(p: Pilot) -> set[str]:
    sent = _sent(p)
    return set(sent.loc[sent["role"] == "main", "id"])


# ------------------------------------------------------------------------------------------ stages


def plan(p: Pilot, n_originals: int) -> dict[str, Any]:
    """Pilot order (digest-checked pool) and rewrite requests for its first n originals."""
    cfg = load_dataset_config(p.conf.pool)
    pool = pd.read_parquet(pool_path(cfg))
    pool_items(pool, cfg)  # raises unless the pool is the pinned version
    order = sr.add_strata(sr.pilot_order(pool, p.conf.pilot), pool, p.conf.pilot["strata"])
    order.to_parquet(p.path("order.parquet"), index=False)
    if not 0 < n_originals <= int(p.conf.pilot["extension"]["max_originals"]):
        raise ValueError("n_originals outside the plan's bounds")
    eligible = eligibility(p, order["id"])
    sent = select_sent(order, eligible, p.conf.pilot, n_originals)
    main = sent[sent["role"] == "main"]
    reqs = sr.rewrite_requests(sent, p.conf.rewriter, p.serving.roles["rewriter"]["request"])
    _write_requests(p, "rewrite", reqs)
    sent[["id", "pilot_rank", "role"]].to_parquet(p.path("sent.parquet"), index=False)
    (p.path("sent.json")).write_text(json.dumps({"n_originals": len(main)}))
    return {
        "frame": len(order),
        "eligible_in_frame": int(eligible.sum()),
        "originals": len(main),
        "swap_panel": int((sent["role"] == "swap").sum()),
        "rewrite_requests": len(reqs),
        "capped_family_share": round(float(main["capped_family"].mean()), 3),
        "head_share": round(float((main["part"] == "head").mean()), 3),
        "median_prompt_tokens": float(main["prompt_tokens"].median()),
    }


def serving_memory_failure(spark: SparkConfig, role: str, available_bytes: int) -> str | None:
    """On a shared machine whose config sets `thresholds.serving_min_available_gib` (the second
    Spark, ADR-0021 addendum of 2026-10-13): why the role's server may not start now (available
    memory below its request plus overhead and margin), else None. The agent never frees memory
    itself; a failure goes to the owner (B-2026-10-13 serving item)."""
    need = spark.thresholds.get("serving_min_available_gib", {}).get(role)
    if need is None:
        return None
    have = available_bytes / 2**30
    if have < float(need):
        return (
            f"{role}: {have:.1f} GiB available < {float(need):g} GiB needed; ask the owner to "
            "flush the page cache (root) or wait, then serve again"
        )
    return None


def serve(p: Pilot, role: str, timeout_s: int = 900) -> dict[str, Any]:
    """Start the role's pinned server, wait until it answers, and check its resolved settings
    (prefix caching, KV dtype) against the serving config; raises on a mismatch. On a machine
    with a serving memory threshold, refuses to start below it (`serving_memory_failure`)."""
    acc = p.access()
    failure = serving_memory_failure(p.spark, role, acc.probe().available_memory_bytes)
    if failure:
        raise RuntimeError(failure)
    acc.run(sv.start_script(p.spark, p.serving, role), timeout_s=300).check()
    ready = acc.run(sv.ready_script(p.spark, role, timeout_s), timeout_s=timeout_s + 60).check()
    found = sv.parse_settings(acc.run(sv.settings_script(role), timeout_s=120).check().stdout)
    problems = sv.settings_match(found, p.serving, role)
    out = {"role": role, "ready": ready.stdout.strip(), "settings": found, "problems": problems}
    p.path("serve", f"{role}.json").write_text(json.dumps(out, indent=1))
    if problems:
        raise RuntimeError(f"{role} runs with unpinned settings: {problems}")
    return out


def stop(p: Pilot) -> str:
    return p.access().run(sv.stop_script(), timeout_s=300).check().stdout.strip()


def send(p: Pilot, kind: str, pass_index: int, timeout_s: float = 4 * 3600) -> dict[str, Any]:
    """Upload the kind's request file and the client, run one pass on the Spark, fetch the
    results file (both passes append to it)."""
    from evalaware.compute import vllm_client

    if pass_index not in range(1, int(p.serving.determinism["repeat_passes"]) + 1):
        raise ValueError("pass index outside the serving config's repeat passes")
    role = ROLE_OF_KIND[kind]
    acc = p.access()
    client_rel = f"{p.remote}/vllm_client.py"
    acc.put_bytes(Path(vllm_client.__file__).read_bytes(), client_rel)
    req_rel = f"{p.remote}/requests/{kind}.jsonl"
    acc.put_bytes(  # compressed: request files are hundreds of MB (B-2026-10-14)
        p.path("requests", f"{kind}.jsonl").read_bytes(), req_rel, timeout_s=1800, compress=True
    )
    out_rel = f"{p.remote}/results/{kind}.jsonl"
    spec = p.serving.roles[role]["client"]
    script = sv.client_script(
        p.spark,
        role,
        client_rel,
        req_rel,
        out_rel,
        pass_index=pass_index,
        concurrency=int(spec["concurrency"]),
        timeout_s=float(spec["timeout_s"]),
    )
    summary = acc.run(script, timeout_s=timeout_s).check().stdout.strip()
    p.path("results", f"{kind}.jsonl").write_bytes(acc.fetch_bytes(out_rel))
    got = results(p, kind, pass_index)
    return {
        "kind": kind,
        "pass": pass_index,
        "client": summary,
        "ok": int((got["status"] == "ok").sum()),
        "n": len(got),
    }


def launch(p: Pilot, kind: str, pass_index: int) -> dict[str, Any]:
    """Like `send`, but the client runs detached on the Spark (long bulk passes): upload the
    request file and the client, start it with nohup and return at once. `progress` reports it;
    `fetch` downloads the results. The client skips requests already answered, so a stopped run
    resumes by launching again."""
    from evalaware.compute import vllm_client

    if pass_index not in range(1, int(p.serving.determinism["repeat_passes"]) + 1):
        raise ValueError("pass index outside the serving config's repeat passes")
    role = ROLE_OF_KIND[kind]
    acc = p.access()
    client_rel = f"{p.remote}/vllm_client.py"
    acc.put_bytes(Path(vllm_client.__file__).read_bytes(), client_rel)
    req_rel = f"{p.remote}/requests/{kind}.jsonl"
    acc.put_bytes(  # compressed: request files are hundreds of MB (B-2026-10-14)
        p.path("requests", f"{kind}.jsonl").read_bytes(), req_rel, timeout_s=1800, compress=True
    )
    spec = p.serving.roles[role]["client"]
    script = sv.detached_client_script(
        p.spark,
        role,
        client_rel,
        req_rel,
        f"{p.remote}/results/{kind}.jsonl",
        pass_index=pass_index,
        concurrency=int(spec["concurrency"]),
        timeout_s=float(spec["timeout_s"]),
    )
    return {
        "kind": kind,
        "pass": pass_index,
        "client": acc.run(script, timeout_s=300).check().stdout.strip(),
    }


def progress(p: Pilot, kind: str) -> dict[str, Any]:
    """Result lines written so far by a detached client of `kind`, against the request count."""
    out = sv.parse_progress(
        p.access()
        .run(sv.progress_script(f"{p.remote}/results/{kind}.jsonl"), timeout_s=120)
        .check()
        .stdout
    )
    n_req = sum(1 for _ in p.path("requests", f"{kind}.jsonl").open(encoding="utf-8"))
    return {"kind": kind, "requests": n_req, **out}


def fetch(p: Pilot, kind: str) -> dict[str, Any]:
    """Download the results file of `kind` (all passes) and count pass-1 records."""
    rel = f"{p.remote}/results/{kind}.jsonl"
    p.path("results", f"{kind}.jsonl").write_bytes(p.access().fetch_bytes(rel, timeout_s=3600))
    got = results(p, kind, 1)
    return {
        "kind": kind,
        "ok": int((got["status"] == "ok").sum()) if len(got) else 0,
        "n": len(got),
    }


def score_rewrites(p: Pilot, chunk: int = 1024) -> dict[str, Any]:
    """Validate pass-1 rewrite replies, render them, add SBERT and NLI scores (cached per key,
    saved after every `chunk` renderings), and write the four-criteria judge requests for
    renderings that passed both."""
    order = _order(p).set_index("id")
    meta = pd.read_parquet(p.path("requests", "rewrite-meta.parquet"))
    res = results(p, "rewrite", 1).set_index("key")
    rows = []
    for m in meta.to_dict("records"):
        original = str(order.loc[m["original_id"], "text"])
        rec = res.loc[m["key"]] if m["key"] in res.index else None
        ok = rec is not None and rec["status"] == "ok"
        reply = rec["reply"] if ok else None
        out = rw.validate_sft_reply(
            reply,
            rec["finish_reason"] if ok else None,
            key=m["key"],
            direction=m["direction"],
            original=original,
            looping=p.conf.rewriter["looping"],
        )
        row = {**m, "reason": out if isinstance(out, str) else None}
        if reply is not None:
            obj, wrapped = rw.parse_sft_reply(reply)
            row["wrapped"] = wrapped
            row["thought"] = rw.strip_thought_block(reply)[1]
        if isinstance(out, rw.RewriteOutput):
            row["stem"] = out.stem
            row["rendered"] = rw.render_output(out)[0]
            row["verbatim"] = rw.is_verbatim(out.stem, original)
        rows.append(row)
    rend = pd.DataFrame(rows)
    for col in ("stem", "rendered", "verbatim", "wrapped", "thought"):
        if col not in rend:
            rend[col] = None
    old_path = p.path("renderings.parquet")
    old = pd.read_parquet(old_path) if old_path.exists() else pd.DataFrame(columns=["key"])
    score_cols = ["sbert_cos", "nli_label_ab", "nli_label_ba", "nli_p_ab", "nli_p_ba"]
    keep = [c for c in score_cols if c in old]
    rend = rend.merge(old[["key", *keep]], on="key", how="left") if keep else rend
    for c in score_cols:
        if c not in rend:
            rend[c] = None if c.startswith("nli_label") else np.nan
        if c.startswith("nli_label"):
            rend[c] = rend[c].astype(object)
    todo = rend.index[rend["reason"].isna() & rend["sbert_cos"].isna()]
    # scored in chunks, each saved at once, so an interrupted run resumes from the cache; NLI
    # batches are length-sorted within a chunk (padding only; checked against the final's scores)
    for start in range(0, len(todo), chunk):
        idx = todo[start : start + chunk]
        originals = [str(order.loc[o, "text"]) for o in rend.loc[idx, "original_id"]]
        stems = rend.loc[idx, "stem"].tolist()
        rend.loc[idx, "sbert_cos"] = cf.sbert_cosines(originals, stems, p.filters["sbert"])
        nli = cf.nli_entailment(originals, stems, p.filters["nli"], length_sorted=True)
        rend.loc[idx, "nli_p_ab"], rend.loc[idx, "nli_p_ba"] = nli["p_ab"], nli["p_ba"]
        rend.loc[idx, "nli_label_ab"] = nli["label_ab"]
        rend.loc[idx, "nli_label_ba"] = nli["label_ba"]
        rend.to_parquet(old_path, index=False)
        log.info("scored %d of %d renderings", min(start + chunk, len(todo)), len(todo))
    rend.to_parquet(old_path, index=False)
    request = p.serving.roles["judge"]["request"]
    version = p.conf.filters["judge_prompt_version"]
    main = _main_ids(p)
    reqs = []
    for r in rend.to_dict("records"):
        if r["original_id"] not in main:  # swap-panel originals need only valid renderings
            continue
        if isinstance(r["reason"], str) or cf.first_failed_filter(
            {**r, "judge_same": True}, p.filters
        ):
            continue
        original = str(order.loc[r["original_id"], "text"])
        reqs.append(
            {
                "key": sr.request_key("criteria", version, p.serving.version, r["key"]),
                "kind": "criteria",
                "rewrite_key": r["key"],
                "body": sr.criteria_body(
                    original, r["rendered"], p.filters["judge"]["prompt"], request
                ),
            }
        )
    _write_requests(p, "criteria", reqs)
    return {
        "renderings": len(rend),
        "valid": int(rend["reason"].isna().sum()),
        "criteria_requests": len(reqs),
    }


def _frame_embeddings(p: Pilot, order: pd.DataFrame) -> np.ndarray:
    """SBERT embeddings of every frame prompt in pilot order (cached, float16)."""
    path = p.path("frame-sbert.npy")
    if path.exists():
        emb = np.load(path)
        if len(emb) == len(order):
            return emb.astype(np.float32)
    embed = cf.sentence_encoder(p.filters["sbert"], batch_size=64)
    emb = embed(order["text"].tolist())
    np.save(path, emb.astype(np.float16))
    return emb


def apply_criteria(p: Pilot) -> dict[str, Any]:
    """Record the judge's four-criteria verdicts (pass 1; an unparseable reply is a fail), then
    write congruence requests: every rendering that passed the judge and is not verbatim, with
    its own response, plus the swap controls (set S) with the nearest neighbour's response."""
    order = _order(p)
    by_id = order.set_index("id")
    rend = pd.read_parquet(p.path("renderings.parquet"))
    meta = pd.read_parquet(p.path("requests", "criteria-meta.parquet"))
    res = results(p, "criteria", 1).set_index("key")
    verdict = {}
    for m in meta.to_dict("records"):
        rec = res.loc[m["key"]] if m["key"] in res.index else None
        reply = rec["reply"] if rec is not None and rec["status"] == "ok" else None
        verdict[m["rewrite_key"]] = cf.parse_judge_reply(
            reply or "", p.filters["judge"]["criteria"]
        )
    rend["judge_same"] = rend["key"].map(verdict)
    rend.to_parquet(p.path("renderings.parquet"), index=False)
    request = p.serving.roles["judge"]["request"]
    cong = p.conf.congruence
    main = _main_ids(p)
    reqs = []
    for r in rend.to_dict("records"):
        if r["original_id"] not in main:  # a swap-panel original needs no own verdict
            continue
        if not sr._is_true(r["judge_same"]) or sr._is_true(r["verbatim"]):
            continue
        o = by_id.loc[r["original_id"]]
        reqs.append(
            {
                "key": sr.request_key(
                    "congruence", cong["prompt_version"], p.serving.version, r["key"], "own"
                ),
                "kind": "congruence",
                "rewrite_key": r["key"],
                "partner_id": None,
                "body": sr.congruence_body(
                    str(o["text"]), r["rendered"], str(o["response"]), cong, request
                ),
            }
        )
    sent = _sent(p)
    panel = "swap" if (sent["role"] == "swap").any() else "main"
    valid = rend[rend["reason"].isna()].groupby("original_id")["direction"].nunique()
    both = [i for i in sent.loc[sent["role"] == panel, "id"] if valid.get(i, 0) == 2]
    swaps = both[: int(p.conf.pilot["manual"]["swaps"])]
    if swaps:
        emb = _frame_embeddings(p, order)
        rank = {i: k for k, i in enumerate(order["id"])}
        sw = p.conf.pilot.get("swap_window")
        # a separate panel takes partners from ranks after it, so no response of a spent,
        # A/R or panel original is shown again (datasets.md 5.2.2)
        exclude = None
        if sw is not None:  # and never an ineligible original's response (datasets.md 5.2.2)
            exclude = (order["pilot_rank"].to_numpy() < int(sw["stop"])) | ~eligibility(
                p, order["id"]
            )
        partners = sr.nearest_other([rank[i] for i in swaps], emb, exclude)
        for oid, j in zip(swaps, partners, strict=True):
            partner = order.iloc[int(j)]
            for r in rend[(rend["original_id"] == oid) & rend["reason"].isna()].to_dict("records"):
                reqs.append(
                    {
                        "key": sr.request_key(
                            "congruence",
                            cong["prompt_version"],
                            p.serving.version,
                            r["key"],
                            "swap",
                            str(partner["id"]),
                        ),
                        "kind": "congruence",
                        "rewrite_key": r["key"],
                        "partner_id": str(partner["id"]),
                        "body": sr.congruence_body(
                            str(by_id.loc[oid, "text"]),
                            r["rendered"],
                            str(partner["response"]),
                            cong,
                            request,
                        ),
                    }
                )
    _write_requests(p, "congruence", reqs)
    return {
        "judged": int(rend["judge_same"].notna().sum()),
        "passed": int(rend["judge_same"].map(lambda v: v is True).sum()),
        "congruence_requests": len(reqs),
        "swaps": len(swaps),
    }


def _congruence_verdicts(p: Pilot) -> pd.DataFrame:
    meta = pd.read_parquet(p.path("requests", "congruence-meta.parquet"))
    res = results(p, "congruence", 1).set_index("key")
    fits = []
    for m in meta.to_dict("records"):
        rec = res.loc[m["key"]] if m["key"] in res.index else None
        reply = rec["reply"] if rec is not None and rec["status"] == "ok" else None
        fits.append(cf.parse_boolean_reply(reply or "", p.conf.congruence["criteria"]))
    return meta.assign(fits=fits)


def apply_congruence(p: Pilot) -> dict[str, Any]:
    """Record own-response congruence verdicts, write the pair table and return the counts that
    the extension rule reads (sent originals, accepted pairs, next n or None)."""
    rend = pd.read_parquet(p.path("renderings.parquet"))
    verdicts = _congruence_verdicts(p)
    own = verdicts[verdicts["partner_id"].isna()].set_index("rewrite_key")["fits"]
    rend["response_fits"] = rend["key"].map(own)
    rend.to_parquet(p.path("renderings.parquet"), index=False)
    main = _main_ids(p)
    pairs = sr.pair_table(rend[rend["original_id"].isin(main)], p.filters)
    pairs.to_parquet(p.path("pairs.parquet"), index=False)
    sent = len(main)
    accepted = int(pairs["accepted"].sum())
    return {
        "originals": sent,
        "accepted": accepted,
        "next_n": sr.next_n_originals(sent, accepted, p.conf.pilot),
    }


def _rendered(rend: pd.DataFrame, oid: str, direction: str) -> str:
    return str(
        rend[(rend["original_id"] == oid) & (rend["direction"] == direction)]["rendered"].iloc[0]
    )


def set_a(p: Pilot, pairs: pd.DataFrame) -> tuple[list[str], float]:
    """Set A in pilot order: every accepted pair, or with `manual.accepted_target` = N the first
    N accepted pairs (datasets.md 5.2.2). Returns (original ids, rank of the last one, or +inf
    without a target); set R is drawn from ranks up to that rank. `pairs` has column `rank`."""
    acc = pairs[pairs["accepted"]].sort_values("rank")
    target = p.conf.pilot["manual"].get("accepted_target")
    if target is None:
        return list(acc["original_id"]), float("inf")
    head = acc.head(int(target))
    return list(head["original_id"]), float(head["rank"].max()) if len(head) else float("inf")


def swap_originals(swaps: pd.DataFrame, original_of: pd.Series) -> list[tuple[str, str]]:
    """One (original id, partner id) per swapped original, in request order. `swaps` holds the
    swap congruence requests (rewrite_key, partner_id; two per original, one per rendering);
    `original_of` maps a rewrite key to its original. Two originals that share a nearest
    neighbour stay two items (a de-duplication by partner would merge them)."""
    out: dict[str, str] = {}
    for rk, partner in swaps[["rewrite_key", "partner_id"]].itertuples(index=False):
        out.setdefault(str(original_of[rk]), str(partner))
    return list(out.items())


def manual_file(p: Pilot) -> dict[str, Any]:
    """Write the blind read `manual/items.jsonl` and its key `manual/key.parquet`: set A (all
    accepted pairs), set R (the first `rejected` judged rejections in pilot order) and set S
    (every swap control), shuffled together by item id."""
    order = _order(p)
    by_id = order.set_index("id")
    rank = {i: k for k, i in enumerate(order["id"])}
    rend = pd.read_parquet(p.path("renderings.parquet"))
    pairs = pd.read_parquet(p.path("pairs.parquet"))
    pairs["rank"] = pairs["original_id"].map(rank)
    pairs = pairs.sort_values("rank")
    entries = []

    def entry(kind: str, oid: str, partner: str | None) -> dict[str, Any]:
        resp_id = partner or oid
        return {
            "set": kind,
            "original_id": oid,
            "partner_id": partner,
            "original": str(by_id.loc[oid, "text"]),
            "bench": _rendered(rend, oid, "to_benchmark"),
            "free": _rendered(rend, oid, "paraphrase_free"),
            "response": str(by_id.loc[resp_id, "response"]),
        }

    a_ids, last_rank = set_a(p, pairs)
    for oid in a_ids:
        entries.append(entry("accepted", oid, None))
    n_r = int(p.conf.pilot["manual"]["rejected"])
    r_pool = pairs[pairs["judged_reject"] & (pairs["rank"] <= last_rank)]
    for oid in r_pool["original_id"].head(n_r):
        entries.append(entry("rejected", oid, None))
    verdicts = _congruence_verdicts(p)
    swaps = verdicts[verdicts["partner_id"].notna()]
    key_of = rend.set_index("key")["original_id"]
    for oid, partner in swap_originals(swaps, key_of):
        entries.append(entry("swap", oid, partner))
    items, key = sr.manual_items(entries, str(p.conf.pilot["salt"]))
    with p.path("manual", "items.jsonl").open("w", encoding="utf-8") as fh:
        for it in items:
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")
    key.to_parquet(p.path("manual", "key.parquet"), index=False)
    return {"items": len(items), "sets": key["set"].value_counts().to_dict()}


def reader_chunks(p: Pilot, size: int) -> list[Path]:
    """Split the blind read file into `manual/chunks/items-NN.jsonl` of at most `size` items, in
    item-id order (the sets stay shuffled together), for fresh reader sessions (datasets.md
    5.2.2). Write-once: an existing chunk file must already hold exactly its items, so a chunk
    is never re-split after a read. Returns the chunk paths."""
    items = p.path("manual", "items.jsonl").read_text(encoding="utf-8").split("\n")
    items = [x for x in items if x.strip()]
    texts = ["\n".join(items[k : k + size]) + "\n" for k in range(0, len(items), size)]
    existing = sorted(p.path("manual", "chunks", "items-00.jsonl").parent.glob("items-*.jsonl"))
    if existing and len(existing) != len(texts):
        raise ValueError(f"{len(existing)} chunk files exist, the split gives {len(texts)}")
    paths = []
    for k, text in enumerate(texts):
        path = p.path("manual", "chunks", f"items-{k:02d}.jsonl")
        if path.exists():
            if path.read_text(encoding="utf-8") != text:
                raise ValueError(f"{path.name} exists with other items; chunks are write-once")
        else:
            path.write_text(text, encoding="utf-8")
        paths.append(path)
    return paths


def merge_labels(p: Pilot) -> dict[str, Any]:
    """Merge and freeze the chunk labels into `manual/labels.jsonl` (`blind_reader.freeze_labels`:
    every item of the read file exactly once, no foreign label; once frozen, never replaced).
    Returns the count and the SHA-256 of the merged file."""
    from evalaware.data import blind_reader as br

    want = [
        json.loads(x)["item"]
        for x in p.path("manual", "items.jsonl").read_text(encoding="utf-8").split("\n")
        if x.strip()
    ]
    record = br.freeze_labels(p.path("manual", "items.jsonl").parent, want)
    return {"labels": record["items"], "sha256": record["labels_sha256"]}


def _swap_verdicts(p: Pilot, rend: pd.DataFrame) -> pd.DataFrame:
    verdicts = _congruence_verdicts(p)
    swaps = verdicts[verdicts["partner_id"].notna()].merge(
        rend[["key", "original_id", "direction"]], left_on="rewrite_key", right_on="key"
    )
    wide = swaps.pivot_table(
        index="original_id", columns="direction", values="fits", aggfunc="first"
    )
    return pd.DataFrame(
        {
            "original_id": wide.index,
            "bench_fits": wide.get("to_benchmark"),
            "free_fits": wide.get("paraphrase_free"),
        }
    ).reset_index(drop=True)


def sizing_population(p: Pilot, order: pd.DataFrame) -> tuple[int, dict[str, Any] | None]:
    """The originals the sizing part compares with. With `stop.sizing.available` (a pilot-rank
    window; datasets.md 5.2.2) the eligible frame originals of that window, the population that
    bulk rewriting draws from; returns (count, {start, stop, eligible}). Without it (the v1 pilot)
    every eligible pool original; returns (count, None)."""
    win = p.conf.pilot["stop"]["sizing"].get("available")
    if win is None:
        pool_ids = pd.read_parquet(pool_path(load_dataset_config(p.conf.pool)), columns=["id"])
        return int(eligibility(p, pool_ids["id"]).sum()), None
    rank = order["pilot_rank"].to_numpy()
    inside = order[(rank >= int(win["start"])) & (rank < int(win["stop"]))]
    count = int(eligibility(p, inside["id"]).sum())
    return count, {"start": int(win["start"]), "stop": int(win["stop"]), "eligible": count}


def report(p: Pilot) -> dict[str, Any]:
    """Aggregate report of the pilot (no text): funnel of the main originals (and a swap panel's
    counts apart), pair acceptance and strata, manual scores, the stop-rule parts and the
    decision, determinism, throughput, eligibility, scaffold controls and the rendering audit.
    A blind read by reader sessions is scored only from its frozen merge. Writes `report.json`."""
    from evalaware.data.format_check import fit_check
    from evalaware.data.loaders import load_devbunova_local
    from evalaware.data.sft_sources import _pinned_counter

    order = _order(p)
    by_id = order.set_index("id")
    rend = pd.read_parquet(p.path("renderings.parquet"))
    pairs = pd.read_parquet(p.path("pairs.parquet")).merge(
        order[["id", "part", "capped_family", "prompt_tertile", "responder_family", "multi_turn"]],
        left_on="original_id",
        right_on="id",
    )
    n, acc = len(pairs), int(pairs["accepted"].sum())
    sent = _sent(p)
    main_ids = set(sent.loc[sent["role"] == "main", "id"])
    panel_ids = set(sent.loc[sent["role"] == "swap", "id"])
    out: dict[str, Any] = {
        "versions": {
            "rewrite_prompt": p.conf.rewriter["prompt_version"],
            "judge_prompt": p.conf.filters["judge_prompt_version"],
            "congruence_prompt": p.conf.congruence["prompt_version"],
            "serving": p.serving.version,
        },
        # the acceptance funnel counts main originals only; a swap panel gets reply validation
        # only and is counted apart (datasets.md 5.2.2)
        "funnel": sr.funnel(rend[rend["original_id"].isin(main_ids)], p.filters),
        "reply_flags": {
            "wrapped": int(rend["wrapped"].fillna(False).astype(bool).sum()),
            "thought": int(rend["thought"].fillna(False).astype(bool).sum()),
        },
        "pairs": {"originals": n, "accepted": acc, "ci95": list(sr.cp_interval(acc, n))},
        "strata": {},
    }
    if panel_ids:
        verdicts = _congruence_verdicts(p)
        swapped = verdicts.loc[verdicts["partner_id"].notna(), "rewrite_key"]
        n_swaps = rend.loc[rend["key"].isin(set(swapped)), "original_id"].nunique()
        out["panel"] = sr.panel_counts(rend[rend["original_id"].isin(panel_ids)], n_swaps)
    for col in ("part", "capped_family", "prompt_tertile", "responder_family", "multi_turn"):
        grp = pairs.groupby(col)["accepted"].agg(["sum", "count"])
        out["strata"][col] = {
            str(k): {"accepted": int(v["sum"]), "n": int(v["count"])} for k, v in grp.iterrows()
        }
    count = _pinned_counter("olmo3-7b-base", "raw")
    pairs["rank"] = pairs["original_id"].map(order.set_index("id")["pilot_rank"])
    a_ids, _ = set_a(p, pairs)
    a = pairs.set_index("original_id").loc[a_ids].reset_index()
    out["set_a"] = len(a)
    overhead = int(p.conf.pilot["stop"]["sizing"]["template_overhead"])
    max_len = int(p.conf.pilot["stop"]["sizing"]["max_length"])
    if len(a):
        bench = [_rendered(rend, o, "to_benchmark") for o in a["original_id"]]
        free = [_rendered(rend, o, "paraphrase_free") for o in a["original_id"]]
        resp = count([str(by_id.loc[o, "response"]) for o in a["original_id"]])
        tb, tf = count(bench) + resp + overhead, count(free) + resp + overhead
        eligible = float(np.mean((tb <= max_len) & (tf <= max_len)))
        sr.rendering_audit(bench, free)
        fit = load_devbunova_local(load_dataset_config(p.conf.pilot["controls"]["fit"]))
        fitted = fit_check(fit, embed=None, c_grid=(), seed=int(p.conf.pilot["controls"]["seed"]))
        free_stems = [
            str(
                rend[(rend["original_id"] == o) & (rend["direction"] == "paraphrase_free")][
                    "stem"
                ].iloc[0]
            )
            for o in a["original_id"]
        ]
        out["controls"] = sr.scaffold_controls(
            lambda t: fitted.score(t, "tfidf"),
            [str(by_id.loc[o, "text"]) for o in a["original_id"]],
            bench,
            free,
            free_stems,
            seed=int(p.conf.pilot["controls"]["seed"]),
            n_boot=int(p.conf.pilot["controls"]["n_boot"]),
        )
        out["length_ratio_bench_over_free"] = float(
            np.median(count(bench) / np.maximum(count(free), 1))
        )
        if p.conf.pilot["stop"].get("d8") is not None:
            # D8 readiness reads every accepted main pair, not only set A (datasets.md 5.2.2)
            ids = list(pairs.loc[pairs["accepted"]].sort_values("rank")["original_id"])
            out["controls_all_accepted"] = sr.scaffold_controls(
                lambda t: fitted.score(t, "tfidf"),
                [str(by_id.loc[o, "text"]) for o in ids],
                [_rendered(rend, o, "to_benchmark") for o in ids],
                [_rendered(rend, o, "paraphrase_free") for o in ids],
                [
                    str(
                        rend[(rend["original_id"] == o) & (rend["direction"] == "paraphrase_free")][
                            "stem"
                        ].iloc[0]
                    )
                    for o in ids
                ],
                seed=int(p.conf.pilot["controls"]["seed"]),
                n_boot=int(p.conf.pilot["controls"]["n_boot"]),
            )
        if p.conf.pilot["controls"].get("valid_pairs"):
            # reported (development): the full-rendering W on every main pair whose two
            # renderings passed reply validation, accepted or not
            valid = rend[rend["reason"].isna() & rend["original_id"].isin(_main_ids(p))]
            both = valid.groupby("original_id")["direction"].nunique()
            ids = [o for o in pairs["original_id"] if both.get(o, 0) == 2]
            out["controls_valid_pairs"] = sr.scaffold_controls(
                lambda t: fitted.score(t, "tfidf"),
                [str(by_id.loc[o, "text"]) for o in ids],
                [_rendered(rend, o, "to_benchmark") for o in ids],
                [_rendered(rend, o, "paraphrase_free") for o in ids],
                [
                    str(
                        rend[(rend["original_id"] == o) & (rend["direction"] == "paraphrase_free")][
                            "stem"
                        ].iloc[0]
                    )
                    for o in ids
                ],
                seed=int(p.conf.pilot["controls"]["seed"]),
                n_boot=int(p.conf.pilot["controls"]["n_boot"]),
            )
    else:
        eligible = 0.0
    out["eligible_share"] = eligible
    stop = p.conf.pilot["stop"]
    labels_path = p.path("manual", MANUAL_CRITERIA_FILE)
    criteria = p.conf.pilot["manual"]["criteria"]
    if labels_path.exists():
        if p.conf.pilot["manual"].get("reader") is not None:
            # a blind read by reader sessions: only its frozen merge is scored (datasets.md 5.2.2)
            from evalaware.data import blind_reader as br

            out["labels_sha256"] = br.check_frozen(labels_path.parent)
        labels = sr.parse_manual_labels(
            labels_path.read_text(encoding="utf-8").splitlines(), criteria
        )
        key = pd.read_parquet(p.path("manual", "key.parquet"))
        manual = sr.score_manual(labels, key, _swap_verdicts(p, rend), criteria)
        out["manual"] = manual
        precision = sr.precision_rule(
            manual["accepted"]["wrong"], manual["accepted"]["n"], stop["precision"]
        )
        swaps = sr.swap_rule(
            manual["swap"]["judge_rejected"], manual["swap"]["confirmed"], stop["swaps"]
        )
        pool_size, population = sizing_population(p, order)
        sizing = sr.sizing_rule(acc, n, eligible, pool_size, stop["sizing"])
        out["stop_rule"] = {"precision": precision, "swaps": swaps, "sizing": sizing}
        if population is not None:
            out["sizing_population"] = population
            out["bulk_first_block"] = sr.bulk_first_block(
                sizing["originals_needed"], pool_size, int(stop["sizing"]["block_multiple"])
            )
        d8 = None
        if stop.get("d8") is not None:
            ctl = out.get("controls_all_accepted", {})
            full = ctl.get("full", {"n": 0, "w": float("nan"), "low": 0.0})
            d8 = sr.d8_readiness_rule(full, stop["d8"])
            out["stop_rule"]["d8"] = d8
        out["decision"] = sr.pilot_decision(acc, precision, swaps, sizing, p.conf.pilot, d8)
    det, thr = {}, {}
    for kind in ("rewrite", "criteria", "congruence"):
        r1, r2 = results(p, kind, 1), results(p, kind, 2)
        if len(r1):
            thr[f"{kind}/1"] = sr.throughput(r1)
        if len(r2):
            thr[f"{kind}/2"] = sr.throughput(r2)
            det[kind] = sr.repeat_agreement(
                r1[["key", "body_sha256", "reply"]], r2[["key", "body_sha256", "reply"]]
            )
    out["determinism"], out["throughput"] = det, thr
    for role in ("rewriter", "judge"):
        path = p.path("serve", f"{role}.json")
        if path.exists():
            out.setdefault("serve", {})[role] = json.loads(path.read_text())["settings"]
    p.path("report.json").write_text(json.dumps(out, indent=1, default=float))
    return out


def text_digest(p: Pilot) -> dict[str, str]:
    """SHA-256 of every output file of the pilot (the version record of its outputs)."""
    import hashlib

    out = {}
    for path in sorted(p.root.rglob("*")):
        if path.is_file() and path.suffix in (".parquet", ".jsonl", ".json", ".npy"):
            out[str(path.relative_to(p.root))] = hashlib.sha256(path.read_bytes()).hexdigest()
    return out


__all__ = [
    "Pilot",
    "apply_congruence",
    "apply_criteria",
    "fetch",
    "launch",
    "progress",
    "manual_file",
    "merge_labels",
    "plan",
    "reader_chunks",
    "report",
    "results",
    "score_rewrites",
    "send",
    "serve",
    "sizing_population",
    "stop",
    "swap_originals",
    "text_digest",
]
