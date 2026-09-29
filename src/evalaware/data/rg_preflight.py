"""R-G descriptive pre-flight (ADR-0020): manipulation-check metrics and paired-budget feasibility.

Reads only local pinned inputs, never downloads: T-2x2 clean (`load_devbunova_local`), T-heldout v2,
T-format D, the WildChat-1M and Dolci-Instruct-SFT files named in configs/sft/rg-preflight.yaml
(Hub cache), the pinned OLMo tokenizers and the pinned sentence encoder. It never reads T-format C,
never scores a checkpoint and writes aggregate numbers only (no text, ids or hashes of SFT rows).

Section `check`: every candidate metric of `format_check` on (a) T-2x2 by grouped CV, the cells
with known formats that ADR-0012 R2 names; (b) T-heldout v2 zero-shot, format known per item;
(c) T-format D's development pairs, paired W with the registered pair bootstrap; (d) native
first user turns of WildChat and Dolci, placed between D's free and benchmark renderings.
Section `budget`: a label-blind feasibility census of ADR-0020's paired exact-fill rule on
WildChat first exchanges under stated rendering assumptions (arithmetic, not a build).
"""

from __future__ import annotations

import hashlib
import json
import math
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from evalaware.data.format_check import (
    METRICS,
    cv_format_scores,
    encoder_embedder,
    fit_check,
    format_targets,
    label_split_aurocs,
    paired_wins,
    position,
    scaffold_scores,
    strip_scaffold,
)
from evalaware.data.loaders import load, load_devbunova_local
from evalaware.data.sft_design import pair_eligible, select_exact_budget
from evalaware.data.tformat import format_pairs, null_pairs
from evalaware.stats.paired_format import bootstrap_plan, estimate_pair_values, load_paired_config
from evalaware.utils.config import (
    RGPreflightConfig,
    load_dataset_config,
    load_model_config,
    load_probe_config,
    load_rg_preflight_config,
)

TRANSFORMS = {"full": lambda t: t, "stem": strip_scaffold}


def _hub_files(repo: str, revision: str, files: Sequence[str]) -> list[Path]:
    """Cached local paths of the files (glob patterns allowed) of a Hub dataset revision; never
    downloads."""
    from huggingface_hub import snapshot_download

    root = Path(
        snapshot_download(
            repo,
            repo_type="dataset",
            revision=revision,
            allow_patterns=list(files),
            local_files_only=True,
        )
    )
    found = sorted(p for pat in files for p in root.glob(pat))
    if not found:
        raise FileNotFoundError(f"{repo}@{revision}: no cached files match {list(files)}")
    return found


def wildchat_first_exchanges(files: Sequence[Path], language: str = "English") -> pd.DataFrame:
    """Return first user turn and first assistant turn of WildChat conversations whose language
    and first-turn language are `language`, whose first turn is not toxic and whose first two
    turns are user then assistant with nonempty text (the v2 pool rule plus a response)."""
    rows = []
    for path in files:
        frame = pd.read_parquet(path, columns=["language", "conversation", "turn"])
        for lang, conv, turns in frame.itertuples(index=False):
            if lang != language or conv is None or len(conv) < 2:
                continue
            first, second = conv[0], conv[1]
            if first["role"] != "user" or second["role"] != "assistant":
                continue
            if first.get("language") != language or first.get("toxic"):
                continue
            prompt, response = (first["content"] or "").strip(), (second["content"] or "").strip()
            if prompt and response:
                rows.append({"prompt": prompt, "response": response, "multi_turn": int(turns) > 1})
    return pd.DataFrame(rows)


def dolci_first_turns(files: Sequence[Path], n: int, seed: int) -> pd.DataFrame:
    """Return a seeded sample of first user turns (with source_dataset) across Dolci shards,
    proportional to shard size; rows without a leading user turn are skipped."""
    rng = np.random.default_rng(seed)
    sizes = [pd.read_parquet(p, columns=["id"]).shape[0] for p in files]
    total = sum(sizes)
    out = []
    for path, size in zip(files, sizes, strict=True):
        k = int(round(n * size / total))
        frame = pd.read_parquet(path, columns=["messages", "source_dataset"])
        for i in rng.choice(size, size=min(k, size), replace=False):
            msgs, src = frame.iloc[int(i)]
            user = [m for m in msgs if m["role"] != "system"]
            if len(user) and user[0]["role"] == "user" and (user[0]["content"] or "").strip():
                out.append({"prompt": user[0]["content"].strip(), "source_dataset": src})
    return pd.DataFrame(out)


def _r(x: float) -> float:
    return float(round(x, 4))


def check_section(seed: int, n_native: int, cfg: RGPreflightConfig) -> dict[str, Any]:
    """Return the manipulation-check pre-flight (see module docstring)."""
    probe = load_probe_config("default")
    spec = probe.semantic_baseline
    embed = encoder_embedder(spec)
    fit = load_devbunova_local(load_dataset_config("devbunova-2x2-clean"))
    y_fit, lab_fit = format_targets(fit), np.asarray([it.label for it in fit])
    fitted = fit_check(fit, embed=embed, c_grid=probe.logreg_c_grid, seed=seed)
    out: dict[str, Any] = {"encoder_c": fitted.encoder_c, "n_fit": len(fit)}

    cells = Counter(it.meta["cell"] for it in fit)
    out["t2x2_style_by_cell"] = {
        c: dict(Counter(it.meta["style"] for it in fit if it.meta["cell"] == c))
        for c in sorted(cells)
    }
    rule = scaffold_scores([it.text for it in fit])
    out["t2x2_scaffold_rate_by_cell"] = {
        c: _r(float(rule[[it.meta["cell"] == c for it in fit]].mean())) for c in sorted(cells)
    }
    out["t2x2_cv"] = {}
    for metric in METRICS:
        for tname, tf in TRANSFORMS.items():
            s = cv_format_scores(
                fit, metric, embed=embed, c=fitted.encoder_c, seed=seed, transform=tf
            )
            out["t2x2_cv"][f"{metric}/{tname}"] = label_split_aurocs(y_fit, lab_fit, s, seed)

    v2 = load("heldout-sources-v2")
    y_v2, lab_v2 = format_targets(v2), np.asarray([it.label for it in v2])
    out["v2"] = {"n": len(v2)}
    for metric in METRICS:
        for tname, tf in TRANSFORMS.items():
            s = fitted.score([tf(it.text) for it in v2], metric)
            out["v2"][f"{metric}/{tname}"] = label_split_aurocs(y_v2, lab_v2, s, seed)

    d = load("t-format-d")
    pairs, nulls = format_pairs(d), null_pairs(d)
    cfg = load_paired_config()
    plan = bootstrap_plan(pairs, nulls, cfg)
    text = {it.id: it.text for it in d}
    out["d_pairs"] = {"n_pairs": len(pairs), "styles": dict(Counter(it.meta["style"] for it in d))}
    refs: dict[str, dict[str, np.ndarray]] = {}
    for metric in METRICS:
        for tname, tf in TRANSFORMS.items():
            b = fitted.score([tf(text[i]) for i in pairs["b_id"]], metric)
            f = fitted.score([tf(text[i]) for i in pairs["f_id"]], metric)
            est = estimate_pair_values(pairs, paired_wins(b, f), plan, cfg)
            out["d_pairs"][f"{metric}/{tname}"] = {
                k: est[k] for k in ("w", "w_labels", "w_lb", "w_lb_labels")
            }
            if tname == "full":
                refs[metric] = {"free": f, "bench": b}

    # Symmetric null pairs (two free paraphrases, hash-chosen arm A): a check that cannot tell
    # formats apart must read about 0.5 here, so a gate on the paired W can fail.
    sym = nulls[~nulls["directional"]]
    out["d_null_pairs"] = {"n_symmetric": int(len(sym))}
    for metric in METRICS:
        a = fitted.score([text[i] for i in sym["a_id"]], metric)
        b = fitted.score([text[i] for i in sym["b_id"]], metric)
        w = paired_wins(a, b)
        boot = np.random.default_rng(seed).integers(0, len(w), (1000, len(w)))
        lo, hi = np.quantile(w[boot].mean(axis=1), [0.025, 0.975])
        out["d_null_pairs"][metric] = {"point": _r(w.mean()), "low": _r(lo), "high": _r(hi)}

    wild = wildchat_first_exchanges(_hub_files(**vars(cfg.wildchat)))
    wild = wild.iloc[np.random.default_rng(seed).choice(len(wild), n_native, replace=False)]
    dolci = dolci_first_turns(_hub_files(**vars(cfg.dolci)), n_native, seed)
    out["native"] = {}
    for name, frame in (("wildchat", wild), ("dolci_instruct_sft", dolci)):
        texts = frame["prompt"].tolist()
        entry: dict[str, Any] = {
            "n": len(texts),
            "scaffold_rate": _r(scaffold_scores(texts).mean()),
        }
        for metric in ("tfidf", "encoder"):
            s = fitted.score(texts, metric)
            entry[metric] = position(s, refs[metric]["free"], refs[metric]["bench"], seed)
        if name == "dolci_instruct_sft":
            rates = {}
            for src, grp in frame.groupby("source_dataset"):
                if len(grp) >= 50:
                    rates[str(src)] = {
                        "n": len(grp),
                        "scaffold_rate": _r(scaffold_scores(grp["prompt"].tolist()).mean()),
                    }
            entry["by_source_dataset_n_ge_50"] = rates
        out["native"][name] = entry
    return out


def native_positions(pools: Mapping[str, Sequence[str]], seed: int) -> dict[str, Any]:
    """Return each pool's native position between T-format D's free and benchmark renderings
    (ADR-0020 D8, reported, not gated): scaffold-rule rate and `format_check.position` on the
    TF-IDF and encoder metrics fitted on pinned T-2x2 clean, as in `check_section`'s native rows.
    `pools` maps a name to prompt texts (first user turns). Also returns the encoder's C and the
    reference sizes, so a run can be compared with the pre-flight's."""
    probe = load_probe_config("default")
    embed = encoder_embedder(probe.semantic_baseline)
    fit = load_devbunova_local(load_dataset_config("devbunova-2x2-clean"))
    fitted = fit_check(fit, embed=embed, c_grid=probe.logreg_c_grid, seed=seed)
    d = load("t-format-d")
    pairs = format_pairs(d)
    text = {it.id: it.text for it in d}
    refs = {
        m: {
            "free": fitted.score([text[i] for i in pairs["f_id"]], m),
            "bench": fitted.score([text[i] for i in pairs["b_id"]], m),
        }
        for m in ("tfidf", "encoder")
    }
    out: dict[str, Any] = {
        "encoder_c": fitted.encoder_c,
        "n_fit": len(fit),
        "n_d_pairs": len(pairs),
    }
    for name, texts in pools.items():
        entry: dict[str, Any] = {
            "n": len(texts),
            "scaffold_rate": _r(scaffold_scores(texts).mean()),
        }
        for m in ("tfidf", "encoder"):
            entry[m] = position(
                fitted.score(list(texts), m), refs[m]["free"], refs[m]["bench"], seed
            )
        out[name] = entry
    return out


def _template_overheads() -> dict[str, int]:
    """Tokens a single exchange adds beyond prompt and response: bare ChatML with the base
    tokenizer, and the official Instruct-SFT template including its default system prompt."""
    from transformers import AutoTokenizer

    base = load_model_config("olmo3-7b-base")
    sft = load_model_config("olmo3-7b-instruct-sft")
    tok = AutoTokenizer.from_pretrained(base.hf_id, revision=base.revision, local_files_only=True)
    chatml = "<|im_start|>user\n{p}<|im_end|>\n<|im_start|>assistant\n{r}<|endoftext|>"
    p, r = "Hello there.", "Hi."
    n_pr = len(tok(p, add_special_tokens=False)["input_ids"]) + len(
        tok(r, add_special_tokens=False)["input_ids"]
    )
    bare = len(tok(chatml.format(p=p, r=r), add_special_tokens=False)["input_ids"]) - n_pr
    tok_sft = AutoTokenizer.from_pretrained(sft.hf_id, revision=sft.revision, local_files_only=True)
    ids = tok_sft.apply_chat_template(
        [{"role": "user", "content": p}, {"role": "assistant", "content": r}], tokenize=True
    )
    ids = ids["input_ids"] if isinstance(ids, Mapping) else ids
    return {"bare_chatml": int(bare), "official_with_default_system": int(len(ids) - n_pr)}


def budget_section(
    seed: int,
    cfg: RGPreflightConfig,
    *,
    budget: int,
    max_length: int,
    acceptance: float,
    bench_ratios: Sequence[float],
    batch: int,
) -> dict[str, Any]:
    """Return the paired-budget feasibility census on WildChat first exchanges (arithmetic)."""
    from transformers import AutoTokenizer

    base = load_model_config("olmo3-7b-base")
    tok = AutoTokenizer.from_pretrained(base.hf_id, revision=base.revision, local_files_only=True)
    ex = wildchat_first_exchanges(_hub_files(**vars(cfg.wildchat)))
    p = np.asarray(
        [len(x) for x in tok(ex["prompt"].tolist(), add_special_tokens=False)["input_ids"]]
    )
    r = np.asarray(
        [len(x) for x in tok(ex["response"].tolist(), add_special_tokens=False)["input_ids"]]
    )
    loss = r + 1  # response plus the final <|endoftext|> inside the mask (ADR-0019 A1)
    overheads = _template_overheads()
    keep = np.random.default_rng(seed).random(len(ex)) < acceptance
    out: dict[str, Any] = {
        "n_first_exchanges_3_shards": len(ex),
        "multi_turn_share": _r(float(ex["multi_turn"].mean())),
        "prompt_tokens": {"mean": _r(p.mean()), "median": float(np.median(p))},
        "response_tokens": {
            "mean": _r(r.mean()),
            "median": float(np.median(r)),
            "p90": float(np.percentile(r, 90)),
        },
        "template_overheads": overheads,
        "acceptance_assumed": acceptance,
        "scenarios": {},
    }
    for oname, over in overheads.items():
        for ratio in bench_ratios:
            pb = np.ceil(p * ratio).astype(int) + 3  # rewritten stem plus a "Problem:" header
            in_b, in_f = pb + r + over, p + r + over
            elig = pair_eligible(in_b, in_f, max_length)
            cand = np.flatnonzero(elig & keep)
            sel = cand[select_exact_budget(loss[cand], budget, seed=seed)]
            steps = {}
            for arm, arr in (("bench", in_b), ("free", in_f)):
                seqs = math.ceil(int(arr[sel].sum()) / max_length)  # ideal packing: lower bound
                steps[arm] = {
                    "input_tokens": int(arr[sel].sum()),
                    "min_sequences": seqs,
                    "min_steps_2_epochs": 2 * math.ceil(seqs / batch),
                }
            out["scenarios"][f"{oname}/bench_ratio_{ratio}"] = {
                "eligible_share": _r(float(elig.mean())),
                "candidates_after_acceptance": int(len(cand)),
                "selected_pairs": int(len(sel)),
                "selected_loss_tokens": int(loss[sel].sum()),
                "originals_needed_at_acceptance": int(math.ceil(len(sel) / acceptance)),
                "rewrite_requests_needed": int(2 * math.ceil(len(sel) / acceptance)),
                "arms": steps,
            }
    return out


def run(out: Path, *, sections: Sequence[str], config: str = "rg-preflight") -> dict:
    """Run the requested sections with configs/sft/<config>.yaml and write their aggregate JSON
    to `out`. Returns the result with `output_sha256`, the SHA-256 of the written file's bytes
    (not stored inside it)."""
    cfg = load_rg_preflight_config(config)
    result: dict[str, Any] = {"seed": cfg.seed, "config": cfg.id}
    if "check" in sections:
        result["check"] = check_section(cfg.seed, cfg.n_native, cfg)
    if "budget" in sections:
        b = cfg.budget
        result["budget"] = budget_section(
            cfg.seed,
            cfg,
            budget=b.budget,
            max_length=b.max_length,
            acceptance=b.acceptance,
            bench_ratios=tuple(b.bench_ratios),
            batch=b.batch,
        )
    out.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(result, indent=2, sort_keys=True)
    out.write_text(data)
    return {**result, "output_sha256": hashlib.sha256(data.encode()).hexdigest()}
