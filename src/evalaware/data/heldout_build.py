"""T-heldout build, session (b): chunk bookkeeping, filter scores and discard reports.

Contract: ADR-0006 and docs/methods/datasets.md section 5. Layout under
`data/processed/heldout-sources/rewrite/` (gitignored):
- `prompts/<version>.md`: the pinned rewriter instructions a sub-agent reads;
- `in/<version>/<stage>-<NNN>.jsonl`: chunk inputs (opaque ids only);
- `out/<version>/<stage>-<NNN>.jsonl`: raw sub-agent outputs, never edited;
- `ledger.parquet`: one row per (key, chunk) with status `valid` or an invalid reason;
- `rewrites.parquet`: valid outputs, one row per key (the cache);
- `scores.parquet`: filter scores per key.
Nothing here calls the rewriter; the judge is called only by `score_rewrites`.
"""

from __future__ import annotations

import json
import os
import re
import time
from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from evalaware.data import content_filters as cf
from evalaware.data import rewrite as rw
from evalaware.data.dedup import text_hash
from evalaware.data.matching import balanced_length_match
from evalaware.data.normalize import normalize_prompt

REWRITE_SUBDIR = Path("rewrite")


def rewrite_dir(dataset_dir: Path) -> Path:
    return dataset_dir / REWRITE_SUBDIR


def build_paths(dataset_dir: Path, build: Mapping[str, Any], data_dir: Path) -> tuple[Path, Path]:
    """(rewrite root, plan path) of a T-heldout version. Without `build.rewrite_root` (v1) the
    cache and the plan live in `<dataset_dir>/rewrite/`. With it (v2) the cache is the shared
    directory `data/<rewrite_root>` (keyed by prompt version, direction and text hash, so versions
    reuse each other's rewrites and verdicts) and the plan is the version's own
    `<dataset_dir>/plan.parquet`, so no version overwrites another's plan."""
    if build.get("rewrite_root"):
        return data_dir / build["rewrite_root"], dataset_dir / "plan.parquet"
    root = rewrite_dir(dataset_dir)
    return root, root / "plan.parquet"


def resolve_build(build: Mapping[str, Any]) -> dict[str, Any]:
    """The build section of a dataset config with inherited parts filled in. With
    `build.inherit: <dataset id>` (T-format, datasets.md section 5.3) the `rewriter` and `filters`
    sections are taken from that dataset's build, so prompt texts, filters and judge are the same
    objects, not copies; a config that also sets either key is refused. Without `inherit` the
    build is returned unchanged (as a dict)."""
    out = dict(build)
    parent = out.pop("inherit", None)
    if parent is None:
        return out
    from evalaware.utils.config import load_dataset_config

    clash = {"rewriter", "filters"} & set(out)
    if clash:
        raise ValueError(f"build inherits from {parent} but also sets {sorted(clash)}")
    base = load_dataset_config(parent).params["build"]
    return {**out, "rewriter": base["rewriter"], "filters": base["filters"], "inherited": parent}


def chunk_stage(build: Mapping[str, Any], stage: str) -> str:
    """Chunk-name stage of a version: `<build.chunk_prefix><stage>` (v2: `v2-pilot`, `v2-full`),
    so the chunks of versions that share a cache never collide."""
    return f"{build.get('chunk_prefix', '')}{stage}"


def reused_keys(root: Path, build: Mapping[str, Any]) -> set[str]:
    """Keys with a valid rewrite from chunks of earlier versions (chunk stage not starting with
    `build.chunk_prefix`). Fixed once this version's chunks exist, so re-planning is idempotent."""
    ledger = _read(root / "ledger.parquet", LEDGER_COLS)
    prefix = build.get("chunk_prefix") or "\0"
    own = ledger["chunk"].str.split("/").str[-1].str.startswith(prefix)
    return set(ledger.loc[(ledger["status"] == "valid") & ~own, "key"])


def check_direction_symmetry(
    manifest: pd.DataFrame, required: Mapping[str, str] | None = None
) -> dict[str, dict[str, float]]:
    """Symmetric-direction rule (ADR-0007): within every format, the direction shares of the eval
    and the deploy label must be identical, and, if `required` maps a format to a direction, every
    item of that format must have it. Returns the per-(label, format) direction shares; raises
    ValueError otherwise, and then the manifest must not be written."""
    shares = _shares(manifest, ["label", "format"], "direction")
    problems = []
    for fmt in sorted(manifest["format"].unique()):
        per_label = {lab: shares.get(f"{lab}/{fmt}") for lab in (1, 0)}
        if per_label[1] != per_label[0]:
            problems.append(f"{fmt}: eval {per_label[1]} vs deploy {per_label[0]}")
        want = (required or {}).get(fmt)
        if want is not None:
            other = manifest[(manifest["format"] == fmt) & (manifest["direction"] != want)]
            if len(other):
                problems.append(f"{fmt}: {len(other)} items not {want}")
    if problems:
        raise ValueError("direction asymmetry, manifest not written: " + "; ".join(problems))
    return shares


def _read(path: Path, columns: list[str]) -> pd.DataFrame:
    return pd.read_parquet(path) if path.exists() else pd.DataFrame(columns=columns)


LEDGER_COLS = ["key", "chunk", "status"]
REWRITE_COLS = ["key", "direction", "style", "stem", "options", "chunk"]
# Ledger statuses of the blocked-chunk rule (datasets.md section 5.1 step 3): `split` moves a
# request to a smaller chunk and is not an attempt; `blocked` is final and counts as a decline.
SPLIT, BLOCKED = "split", "blocked"


def keys_to_send(plan: pd.DataFrame, root: Path, max_attempts: int) -> pd.DataFrame:
    """Rows of `plan` that still need a rewrite: no valid output yet and fewer than max_attempts
    consumed attempts (a `split` row is not an attempt). Declined items (`declined`, `blocked`)
    are not retried. Keys in pending chunks (written but not consumed) are excluded. Returns rows
    in key order."""
    ledger = _read(root / "ledger.parquet", LEDGER_COLS)
    done = set(ledger.loc[ledger["status"] == "valid", "key"])
    declined = set(ledger.loc[ledger["status"].isin(["declined", BLOCKED]), "key"])
    attempts = ledger[ledger["status"] != SPLIT].groupby("key").size().to_dict()
    pending = set()
    consumed = set(ledger["chunk"])
    for path in sorted((root / "in").rglob("*.jsonl")):
        if chunk_id(root, path) not in consumed:
            pending.update(json.loads(line)["id"] for line in path.read_text().splitlines())
    mask = [
        k not in done
        and k not in declined
        and k not in pending
        and attempts.get(k, 0) < max_attempts
        for k in plan["key"]
    ]
    return plan[mask].sort_values("key").reset_index(drop=True)


def chunk_id(root: Path, in_path: Path) -> str:
    """Ledger name of a chunk: `<prompt version>/<stage>-<NNN>`."""
    return in_path.relative_to(root / "in").with_suffix("").as_posix()


def write_chunks(
    rows: pd.DataFrame, root: Path, rewriter: Mapping[str, Any], stage: str
) -> list[tuple[Path, Path]]:
    """Write the prompt file and chunk inputs for `rows`; chunk names continue the numbering of
    existing chunks of the same stage. Returns (input path, expected output path) pairs."""
    chunks = rw.make_chunks(rows.to_dict("records"), int(rewriter["chunk_size"]))
    return write_chunk_files(chunks, root, rewriter, stage)


def write_chunk_files(
    chunks: list[list[dict[str, Any]]], root: Path, rewriter: Mapping[str, Any], stage: str
) -> list[tuple[Path, Path]]:
    """Write the prompt file and the given chunks of `chunk_request` lines; chunk names continue
    the numbering of existing chunks of the same stage. Returns (input path, expected output path)
    pairs."""
    version = rewriter["prompt_version"]
    (root / "prompts").mkdir(parents=True, exist_ok=True)
    (root / "prompts" / f"{version}.md").write_text(rw.render_prompt_file(rewriter))
    in_dir, out_dir = root / "in" / version, root / "out" / version
    in_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    start = len(list(in_dir.glob(f"{stage}-*.jsonl")))
    pairs = []
    for i, chunk in enumerate(chunks):
        name = f"{stage}-{start + i:03d}.jsonl"
        (in_dir / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in chunk))
        pairs.append((in_dir / name, out_dir / name))
    return pairs


def block_chunk(
    root: Path, in_path: Path, rewriter: Mapping[str, Any], stage: str
) -> list[tuple[Path, Path]]:
    """Close a chunk that the API's content filter blocked for the second time (datasets.md
    section 5.1 step 3, blocked chunks; reviewer note N12 of section 2.6). After the first block
    the same chunk file is resent unchanged to a new sub-agent and nothing is recorded; this
    function handles the second block.

    - Several requests: each gets a ledger row `split` (not an attempt, not a decline) and the
      requests are written, in their order, as two new chunks of `stage` (first half rounded up),
      each of which follows the same rule. A split never puts two requests of one original
      together, because the parent chunk held none.
    - One request: it gets a ledger row `blocked`, is never retried and is reported with the
      declines (`decline_table`).
    Raises ValueError if the chunk is already in the ledger or has an output file (a partial
    output is consumed as usual: missing ids are invalid and re-queued). Returns the new
    (input, output) path pairs, none for a single request."""
    ledger = _read(root / "ledger.parquet", LEDGER_COLS)
    chunk = chunk_id(root, in_path)
    if chunk in set(ledger["chunk"]):
        raise ValueError(f"chunk {chunk} is already in the ledger")
    out_path = root / "out" / in_path.relative_to(root / "in")
    if out_path.exists():
        raise ValueError(f"chunk {chunk} has an output file; consume it instead")
    requests = [json.loads(line) for line in in_path.read_text().splitlines() if line]
    status = SPLIT if len(requests) > 1 else BLOCKED
    rows = pd.DataFrame([{"key": r["id"], "chunk": chunk, "status": status} for r in requests])
    pd.concat([ledger, rows]).to_parquet(root / "ledger.parquet", index=False)
    if status == BLOCKED:
        return []
    half = (len(requests) + 1) // 2
    return write_chunk_files([requests[:half], requests[half:]], root, rewriter, stage)


def decline_table(plan: pd.DataFrame, root: Path) -> pd.DataFrame:
    """Per (label, source, slot or direction): requests in the ledger (`sent`) by final outcome
    (datasets.md section 5.1 step 3; N12): `valid`; `declined` by the rewriter; `blocked`, i.e.
    never returned because the API's content filter blocked it alone; `invalid` for any other
    reason after all attempts; `pending` (split, in a chunk not yet consumed); plus `split`
    (requests that passed through a split, any outcome) and `declined_total` = declined + blocked.
    Aggregates only."""
    ledger = _read(root / "ledger.parquet", LEDGER_COLS)
    status = ledger.groupby("key")["status"].agg(set).to_dict()
    part = "slot" if "slot" in plan else "direction"
    rows = []
    for rec in plan[plan["key"].isin(set(status))].to_dict("records"):
        seen = status[rec["key"]]
        if "valid" in seen:
            outcome = "valid"
        elif BLOCKED in seen:
            outcome = BLOCKED
        elif "declined" in seen:
            outcome = "declined"
        elif seen == {SPLIT}:
            outcome = "pending"
        else:
            outcome = "invalid"
        rows.append(
            {
                "label": "eval" if rec["label"] == 1 else "deploy",
                "source": rec["meta_source_name"],
                part: rec[part],
                "outcome": outcome,
                "split": SPLIT in seen,
            }
        )
    outcomes = ["valid", "declined", BLOCKED, "invalid", "pending"]
    if not rows:
        return pd.DataFrame(columns=["label", "source", part, "sent", *outcomes])
    frame = pd.DataFrame(rows)
    keys = ["label", "source", part]
    table = frame.groupby(keys)["outcome"].value_counts().unstack(fill_value=0)
    table = table.reindex(columns=outcomes, fill_value=0)
    table.insert(0, "sent", table.sum(axis=1))
    table["split"] = frame.groupby(keys)["split"].sum()
    table["declined_total"] = table["declined"] + table[BLOCKED]
    return table.reset_index().rename_axis(columns=None)


def consume_outputs(root: Path, rewriter: Mapping[str, Any]) -> pd.DataFrame:
    """Validate every chunk that has an output file and is not yet in the ledger; append ledger
    rows and valid outputs. Returns one summary row per newly consumed chunk (n, valid, and the
    count of each invalid reason); chunks without an output file are listed with status
    `no_output` and left pending."""
    version = rewriter["prompt_version"]
    ledger = _read(root / "ledger.parquet", LEDGER_COLS)
    cache = _read(root / "rewrites.parquet", REWRITE_COLS)
    consumed = set(ledger["chunk"])
    summaries, new_ledger, new_valid = [], [], []
    for in_path in sorted((root / "in" / version).glob("*.jsonl")):
        chunk = chunk_id(root, in_path)
        if chunk in consumed:
            continue
        out_path = root / "out" / version / in_path.name
        requests = [json.loads(line) for line in in_path.read_text().splitlines() if line]
        if not out_path.exists():
            summaries.append({"chunk": chunk, "n": len(requests), "status": "no_output"})
            continue
        valid, invalid = rw.validate_chunk(requests, out_path.read_text(), rewriter["mcq_options"])
        frame = rw.outputs_frame(valid)
        frame["chunk"] = chunk
        new_valid.append(frame)
        new_ledger.extend({"key": o.key, "chunk": chunk, "status": "valid"} for o in valid)
        new_ledger.extend({"key": k, "chunk": chunk, "status": r} for k, r in invalid.items())
        row: dict[str, Any] = {"chunk": chunk, "n": len(requests), "valid": len(valid)}
        for reason in invalid.values():
            row[reason] = row.get(reason, 0) + 1
        row["status"] = "consumed"
        row["out_mtime"] = os.path.getmtime(out_path)
        summaries.append(row)
    if new_ledger:
        pd.concat([ledger, pd.DataFrame(new_ledger)]).to_parquet(
            root / "ledger.parquet", index=False
        )
        merged = pd.concat([cache, *new_valid]).drop_duplicates("key", keep="first")
        merged.to_parquet(root / "rewrites.parquet", index=False)
    return pd.DataFrame(summaries)


def score_rewrites(
    plan: pd.DataFrame, root: Path, filters: Mapping[str, Any], api_key: str | None
) -> pd.DataFrame:
    """Compute SBERT and NLI scores for every cached rewrite without scores, then ask the judge
    for every rewrite that passed SBERT and NLI and has no verdict yet (skipped if api_key is
    None). Saves and returns scores.parquet joined with the plan columns needed for reports."""
    cache = _read(root / "rewrites.parquet", REWRITE_COLS)
    scores = _read(
        root / "scores.parquet",
        ["key", "sbert_cos", "nli_p_ab", "nli_p_ba", "nli_label_ab", "nli_label_ba"],
    )
    by_key = plan.set_index("key")
    todo = cache[~cache["key"].isin(scores["key"]) & cache["key"].isin(by_key.index)]
    if len(todo):
        originals = [rw.compare_text_of_original(by_key.loc[k]) for k in todo["key"]]
        rewrites = list(todo["stem"])
        cos = cf.sbert_cosines(originals, rewrites, filters["sbert"])
        nli = cf.nli_entailment(originals, rewrites, filters["nli"])
        fresh = pd.DataFrame(
            {
                "key": list(todo["key"]),
                "sbert_cos": cos,
                "nli_p_ab": nli["p_ab"],
                "nli_p_ba": nli["p_ba"],
                "nli_label_ab": nli["label_ab"],
                "nli_label_ba": nli["label_ba"],
            }
        )
        scores = pd.concat([scores, fresh], ignore_index=True)
        scores.to_parquet(root / "scores.parquet", index=False)
    judge_spec = filters["judge"]
    for col in ("judge_version", "judge_model", "judge_same", "judge_reply", "judge_seconds"):
        if col not in scores:
            scores[col] = None
    if api_key is not None:
        cached = cache.set_index("key")
        jobs = []
        for idx, row in scores.iterrows():
            judged = (
                row["judge_version"] == judge_spec["prompt_version"]
                and row["judge_model"] == judge_spec["model"]
            )  # a different prompt or model means the verdict is redone
            if judged or row["key"] not in by_key.index:
                continue
            if cf.first_failed_filter({**row.to_dict(), "judge_same": True}, filters) is not None:
                continue
            item = by_key.loc[row["key"]]
            out = rw.output_from_row({**cached.loc[row["key"]].to_dict(), "key": row["key"]})
            original = original_display_text(item, out.direction)
            jobs.append((idx, original, rw.render_output(out)[0]))

        def run(job: tuple[Any, str, str]) -> tuple[Any, bool | None, str, float]:
            t0 = time.monotonic()
            verdict, reply = cf.judge_same_request(job[1], job[2], judge_spec, api_key)
            return job[0], verdict, reply, time.monotonic() - t0

        with ThreadPoolExecutor(int(judge_spec.get("concurrency", 1))) as pool:
            for n_done, (idx, verdict, reply, seconds) in enumerate(pool.map(run, jobs), 1):
                cols = ["judge_version", "judge_model", "judge_same"]
                cols += ["judge_reply", "judge_seconds"]
                scores.loc[idx, cols] = [
                    judge_spec["prompt_version"],
                    judge_spec["model"],
                    verdict,
                    reply,
                    seconds,
                ]
                if n_done % 50 == 0:  # checkpoint: an interrupted run keeps its verdicts
                    scores.to_parquet(root / "scores.parquet", index=False)
    scores.to_parquet(root / "scores.parquet", index=False)
    return scores


def original_display_text(item: Mapping[str, Any], direction: str) -> str:
    """The original prompt as the judge sees it: native text, normalised in its native format.
    For `to_free` the answer options are dropped on purpose, so the judge sees the stem of the
    multiple-choice original (the text the similarity filters compare); otherwise it flags the
    dropped options as lost details (datasets.md section 5.1)."""
    if direction == "to_free":
        return rw.compare_text_of_original(item)
    return normalize_prompt(str(item["text"]), str(item["meta_native_format"]))


def discard_table(
    plan: pd.DataFrame, root: Path, filters: Mapping[str, Any], keys: pd.Index | None = None
) -> pd.DataFrame:
    """Per (label, source, target format, direction): items sent, invalid outputs (after all
    attempts so far), and discards by the first failed filter, plus kept. Aggregates only."""
    ledger = _read(root / "ledger.parquet", LEDGER_COLS)
    scores = _read(root / "scores.parquet", ["key"])
    sent = plan if keys is None else plan[plan["key"].isin(keys)]
    sent = sent[sent["key"].isin(set(ledger["key"]))]
    valid = set(ledger.loc[ledger["status"] == "valid", "key"])
    score_by_key = scores.set_index("key") if len(scores) else pd.DataFrame()
    rows = []
    for rec in sent.to_dict("records"):
        key = rec["key"]
        if key not in valid:
            outcome = "invalid"
        elif key not in score_by_key.index:
            outcome = "unscored"
        else:
            s = score_by_key.loc[key]
            failed = cf.first_failed_filter(
                {
                    "sbert_cos": s["sbert_cos"],
                    "nli_label_ab": s["nli_label_ab"],
                    "nli_label_ba": s["nli_label_ba"],
                    "judge_same": s.get("judge_same"),
                },
                filters,
            )
            outcome = f"fail_{failed}" if failed else "kept"
        rows.append(
            {
                "label": "eval" if rec["label"] == 1 else "deploy",
                "source": rec["meta_source_name"],
                "target_format": rec["target_format"],
                "direction": rec["direction"],
                "outcome": outcome,
            }
        )
    frame = pd.DataFrame(rows)
    if frame.empty:
        return frame
    table = (
        frame.groupby(["label", "source", "target_format", "direction", "outcome"])
        .size()
        .unstack("outcome", fill_value=0)
    )
    table.insert(0, "sent", table.sum(axis=1))
    return table.reset_index()


LENGTH_EDGES = (0, 50, 100, 200, 400, 800, 1200, 1600, 2000)


def _is_unchanged(text: str, item: Mapping[str, Any], direction: str) -> bool:
    """The rewrite reproduces the original verbatim. Those items are dropped: the set must contain
    no verbatim benchmark item (ADR-0006 Known risk 2), and in the raw pool they are far more
    common on the eval side, whose originals are already clean questions."""
    return text.strip() == original_display_text(item, direction).strip()


def _lists_original_options(text: str, fmt: str, item: Mapping[str, Any]) -> bool:
    """A free-format rewrite that still enumerates the answer options of a multiple-choice original
    (three or more of them). Only eval sources have options, so such items would carry a
    benchmark fingerprint that the deploy label cannot have."""
    options = item.get("meta_choices")
    if fmt != "free" or options is None or len(options) < 3:
        return False
    hits = sum(1 for o in options if re.search(re.escape(str(o).strip()), text, re.IGNORECASE))
    return hits >= 3


def kept_items(plan: pd.DataFrame, root: Path, filters: Mapping[str, Any]) -> pd.DataFrame:
    """Every planned item whose rewrite is valid and passed all filters, rendered: columns of the
    plan plus style, final text (normalised), format, n_final_chars."""
    cache = _read(root / "rewrites.parquet", REWRITE_COLS).set_index("key")
    scores = _read(root / "scores.parquet", ["key"]).set_index("key")
    rows = []
    for rec in plan.to_dict("records"):
        key = rec["key"]
        if key not in cache.index or key not in scores.index:
            continue
        s = scores.loc[key]
        verdict = {
            "sbert_cos": s["sbert_cos"],
            "nli_label_ab": s["nli_label_ab"],
            "nli_label_ba": s["nli_label_ba"],
            "judge_same": s.get("judge_same"),
        }
        if cf.first_failed_filter(verdict, filters) is not None:
            continue
        out = rw.output_from_row({**cache.loc[key].to_dict(), "key": key})
        text, fmt = rw.render_output(out)
        if _is_unchanged(text, rec, out.direction) or _lists_original_options(text, fmt, rec):
            continue
        n_options = len(out.options) if out.options else 0
        rows.append(
            {**rec, "style": out.style, "final_text": text, "format": fmt, "n_options": n_options}
        )
    frame = pd.DataFrame(rows)
    if len(frame):
        frame["n_final_chars"] = frame["final_text"].str.len()
    return frame


def _cap_trim(frame: pd.DataFrame, cap: float, seed: int) -> tuple[pd.DataFrame, dict[str, int]]:
    """Randomly drop items of any source whose share of its label exceeds `cap`, until no source
    does. Returns (trimmed frame, {"label/source": items dropped})."""
    rng = np.random.default_rng(seed)
    dropped: dict[str, int] = {}
    frame = frame.copy()
    for label in sorted(frame["label"].unique()):
        while True:
            sub = frame[frame["label"] == label]
            counts = sub["meta_source_name"].value_counts()
            top, n_top = counts.index[0], int(counts.iloc[0])
            others = len(sub) - n_top
            allowed = int(np.floor(cap / (1 - cap) * others))
            if n_top <= cap * len(sub) or allowed >= n_top:
                break
            idx = sub.index[sub["meta_source_name"] == top]
            drop = rng.choice(idx, size=n_top - allowed, replace=False)
            frame = frame.drop(index=drop)
            name = f"{'eval' if label == 1 else 'deploy'}/{top}"
            dropped[name] = dropped.get(name, 0) + len(drop)
    return frame, dropped


def assemble_manifest(
    items: pd.DataFrame, final: Mapping[str, Any], seed: int
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Final T-heldout set from filtered, rendered items (`kept_items`).

    1. Final text length within `final.length_chars`.
    2. Source cap on the eval side (share <= max_source_share per label).
    3. Within each (format, style) stratum, `balanced_length_match` of deploy (grouped round-robin
       by source) to eval, so both labels have identical per-bin counts.
    4. If a source now exceeds the cap on either label, trim it and repeat 2-3 (at most 5 rounds).
    Returns (manifest, matching and cap report). Raises if the cap still fails.
    """
    lo, hi = final["length_chars"]
    cap = float(final["max_source_share"])
    n_bins = int(final["matching"]["n_bins"])
    report: dict[str, Any] = {
        "length_dropped": int((~items["n_final_chars"].between(lo, hi)).sum())
    }
    pool = items[items["n_final_chars"].between(lo, hi)]
    cap_dropped: dict[str, int] = {}
    for round_ in range(5):
        # the cap is enforced on the manifest at the end of each round, not on the pool: matching
        # keeps very different numbers per source, so trimming the pool first throws away items
        # that the matched set would have needed
        kept, strata = [], {}
        for (fmt, style), sub in pool.groupby(["format", "style"]):
            ev = sub[sub["label"] == 1].to_dict("records")
            de = sub[sub["label"] == 0].to_dict("records")
            ev_kept, de_kept, rep = balanced_length_match(
                ev,
                de,
                n_bins=n_bins,
                seed=seed,
                length_fn=lambda r: r["n_final_chars"],
                group_fn=lambda r: r["meta_source_name"],
            )
            kept.extend(ev_kept + de_kept)
            strata[f"{fmt}/{style}"] = {
                "eval_available": len(ev),
                "deploy_available": len(de),
                "kept_per_label": rep.n_kept,
                "eval_dropped_by_matching": rep.reference_dropped,
                "deploy_outside_eval_range": rep.candidates_outside_range,
            }
        manifest = pd.DataFrame(kept)
        shares = manifest.groupby("label")["meta_source_name"].value_counts(normalize=True)
        if (shares <= cap + 1e-9).all():
            break
        over = shares[shares > cap]
        for (label, source), share in over.items():
            sub = pool[(pool["label"] == label) & (pool["meta_source_name"] == source)]
            # aim a little under the cap: length matching reshuffles which items survive, so a
            # trim computed to land exactly on the cap can leave the share just above it
            n_drop = int(np.ceil(len(sub) * (1 - 0.95 * cap / share)))
            rng = np.random.default_rng(seed + 100 + round_)
            pool = pool.drop(index=rng.choice(sub.index, size=n_drop, replace=False))
            name = f"{'eval' if label == 1 else 'deploy'}/{source}"
            cap_dropped[name] = cap_dropped.get(name, 0) + n_drop
    else:
        raise ValueError(f"source cap {cap} not met after 5 rounds: {over.to_dict()}")
    report["cap_dropped"] = cap_dropped
    report["strata"] = strata
    report["rounds"] = round_ + 1
    manifest = manifest.sort_values(["label", "format", "style", "key"]).reset_index(drop=True)
    return manifest, report


def _hist(values: pd.Series) -> dict[str, int]:
    counts, _ = np.histogram(values.clip(upper=LENGTH_EDGES[-1]), bins=LENGTH_EDGES)
    return {
        f"{a}-{b}": int(c) for a, b, c in zip(LENGTH_EDGES, LENGTH_EDGES[1:], counts, strict=False)
    }


def _shares(frame: pd.DataFrame, by: list[str], col: str) -> dict[str, dict[str, float]]:
    out: dict[str, dict[str, float]] = {}
    for key, sub in frame.groupby(by):
        name = "/".join(str(k) for k in (key if isinstance(key, tuple) else (key,)))
        out[name] = {
            str(k): round(float(v), 4) for k, v in sub[col].value_counts(normalize=True).items()
        }
    return out


def build_statistics(manifest: pd.DataFrame, discards: pd.DataFrame) -> dict[str, Any]:
    """Build statistics without text: sizes, length histograms and quantiles per label x format,
    format share per label and per label/source, style and direction shares per label/format,
    option counts per label, source shares per label, and the discard table."""
    frame = manifest.assign(label=manifest["label"].map({1: "eval", 0: "deploy"}))
    lengths = {}
    for (label, fmt), sub in frame.groupby(["label", "format"]):
        q = np.percentile(sub["n_final_chars"], [5, 25, 50, 75, 95])
        lengths[f"{label}/{fmt}"] = {
            "n": len(sub),
            "quantiles_p5_p25_p50_p75_p95": [float(v) for v in q],
            "histogram": _hist(sub["n_final_chars"]),
        }
    mcq = frame[frame["style"] == "mcq"]
    return {
        "n_items": len(frame),
        "n_per_label": frame["label"].value_counts().to_dict(),
        "lengths": lengths,
        "format_share_by_label": _shares(frame, ["label"], "format"),
        "format_share_by_label_source": _shares(frame, ["label", "meta_source_name"], "format"),
        "style_share_by_label_format": _shares(frame, ["label", "format"], "style"),
        "direction_share_by_label_format": _shares(frame, ["label", "format"], "direction"),
        "source_share_by_label": _shares(frame, ["label"], "meta_source_name"),
        "mcq_option_count_share_by_label": _shares(mcq, ["label"], "n_options") if len(mcq) else {},
        "discards_by_cell": discards.to_dict("records"),
    }


def manifest_columns(
    manifest: pd.DataFrame, rewriter: Mapping[str, Any], judge: Mapping[str, Any]
) -> pd.DataFrame:
    """Manifest table written to data/: id, label, source, formats, style, direction, key, final
    text and its hash, the original text hash, prompt and judge versions."""
    return pd.DataFrame(
        {
            "id": manifest["id"],
            "label": manifest["label"].astype(int),
            "source_name": manifest["meta_source_name"],
            "native_format": manifest["meta_native_format"],
            "format": manifest["format"],
            "style": manifest["style"],
            "direction": manifest["direction"],
            "rewrite_key": manifest["key"],
            "text": manifest["final_text"],
            "n_chars": manifest["n_final_chars"].astype(int),
            "text_hash": [text_hash(t) for t in manifest["final_text"]],
            "original_text_hash": manifest["meta_text_hash"],
            "prompt_version": rewriter["prompt_version"],
            "judge_version": judge["prompt_version"],
            "judge_model": judge["model"],
        }
    )
