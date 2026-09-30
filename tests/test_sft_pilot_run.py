"""The P1 final check's stage consumers end to end on invented records (datasets.md 5.2.2): sets,
panel, blind-read freeze, funnel denominators, D8 readiness and sizing on the bulk frame. No
model, Spark or data file is used: scorers, the token counter and eligibility are stubs."""

from __future__ import annotations

import json
import re
import subprocess

import numpy as np
import pandas as pd
import pytest

from evalaware.data import blind_reader as br
from evalaware.data import format_check, loaders
from evalaware.data import sft_pilot_run as run
from evalaware.data import sft_rewrite as sr
from evalaware.data import sft_sources as ss

N = 600  # toy frame: ranks 0-599; the bulk frame of the final config starts at rank 500


class ToyFit:
    def score(self, texts, kind):
        return np.array([float(t.startswith("Problem:")) for t in texts])


def _fake_reader(cmd, **kw):
    """A blind reader that sees only the prompt: a response fits when it carries the original's
    number (a swap shows another original's response)."""
    if cmd == ["claude", "--version"]:
        return subprocess.CompletedProcess(cmd, 0, "2.1.285 (Claude Code)\n", "")
    labels = []
    for line in kw["input"].split("ITEMS (one JSON object per line):\n", 1)[1].splitlines():
        it = json.loads(line)
        fits = re.findall(r"\d+", it["original"]) == re.findall(r"\d+", it["response"])
        crit = {
            "same_task": True,
            "details_kept": True,
            "nothing_changed_or_added": True,
            "no_answer": True,
            "response_fits": fits,
        }
        cases = [] if fits else ["swapped"]
        labels.append(
            {
                "item": it["item"],
                "bench": crit,
                "free": crit,
                "failure_cases": {"bench": cases, "free": cases},
                "note": "",
            }
        )
    out = {"session_id": "s", "total_cost_usd": 0.0, "structured_output": {"labels": labels}}
    return subprocess.CompletedProcess(cmd, 0, json.dumps(out), "")


def test_final_path_sets_panel_freeze_funnel_d8_and_frame_sizing(tmp_path, monkeypatch):
    p = run.Pilot("rewrite-wildchat-final")
    p.root = tmp_path
    order = pd.DataFrame(
        {
            "id": [f"toy-{i}" for i in range(N)],
            "pilot_rank": range(N),
            "text": [f"Toy task {i}" for i in range(N)],
            "response": [f"Toy response {i}" for i in range(N)],
            "part": "head",
            "capped_family": False,
            "prompt_tertile": 0,
            "responder_family": "toy",
            "multi_turn": False,
        }
    )
    order.to_parquet(p.path("order.parquet"), index=False)
    eligible = np.ones(N, dtype=bool)
    eligible[386:400] = False  # 286 eligible main originals in ranks 100-399
    eligible[497:500] = False  # 97 eligible panel originals in ranks 400-499
    ok = dict(zip(order["id"], eligible, strict=True))
    monkeypatch.setattr(run, "eligibility", lambda p, ids: np.array([ok[i] for i in ids]))
    monkeypatch.setattr(
        run, "_frame_embeddings", lambda p, o: np.full((len(o), 2), 2**-0.5, np.float32)
    )
    sent = run.select_sent(order, eligible, p.conf.pilot, 286)
    sent[["id", "pilot_rank", "role"]].to_parquet(p.path("sent.parquet"), index=False)
    rows, meta, res = [], [], []
    for oid, rank, role in sent[["id", "pilot_rank", "role"]].itertuples(index=False):
        for d in sr.DIRECTIONS:
            key = f"{oid}-{d}"
            stem = f"Example task {rank}"
            rows.append(
                {
                    "key": key,
                    "original_id": oid,
                    "direction": d,
                    "reason": None,
                    "stem": stem,
                    "rendered": f"Problem: {stem}" if d == "to_benchmark" else stem,
                    "verbatim": False,
                    "wrapped": False,
                    "thought": False,
                    "sbert_cos": 0.9,
                    "nli_label_ab": "entailment",
                    "nli_label_ba": "entailment",
                    "nli_p_ab": 0.9,
                    "nli_p_ba": 0.9,
                }
            )
            if role == "main":  # the judge passes ranks < 279: 179 accepted, 107 rejected
                verdict = {c: rank < 279 for c in ["same_request", *p.filters["judge"]["criteria"]]}
                meta.append({"key": f"c-{key}", "kind": "criteria", "rewrite_key": key})
                res.append(
                    {
                        "key": f"c-{key}",
                        "status": "ok",
                        "reply": json.dumps(verdict),
                        "pass": 1,
                        "t_start": 0,
                        "t_end": 1,
                        "completion_tokens": 1,
                    }
                )
    pd.DataFrame(rows).to_parquet(p.path("renderings.parquet"), index=False)
    pd.DataFrame(meta).to_parquet(p.path("requests", "criteria-meta.parquet"), index=False)
    p.path("results", "criteria.jsonl").write_text("".join(json.dumps(r) + "\n" for r in res))
    crit = run.apply_criteria(p)
    assert crit["swaps"] == 80
    cong = pd.read_parquet(p.path("requests", "congruence-meta.parquet"))
    assert len(cong) == 2 * 179 + 2 * 80  # own verdicts for main renderings only, plus swaps
    res = [
        {
            "key": m["key"],
            "status": "ok",
            "reply": json.dumps({"response_fits": bool(pd.isna(m["partner_id"]))}),
            "pass": 1,
            "t_start": 0,
            "t_end": 1,
            "completion_tokens": 1,
        }
        for m in cong.to_dict("records")
    ]
    p.path("results", "congruence.jsonl").write_text("".join(json.dumps(r) + "\n" for r in res))
    assert run.apply_congruence(p)["accepted"] == 179
    manual = run.manual_file(p)
    assert manual["sets"] == {"accepted": 100, "swap": 80}  # R: no rejection up to A's last rank
    key = pd.read_parquet(p.path("manual", "key.parquet"))
    swap_orig = set(key.loc[key["set"] == "swap", "original_id"])
    assert not swap_orig & set(key.loc[key["set"] != "swap", "original_id"])

    patches = {
        (ss, "_pinned_counter"): lambda *a: lambda texts: np.full(len(texts), 10),
        (format_check, "fit_check"): lambda *a, **kw: ToyFit(),
        (loaders, "load_devbunova_local"): lambda *a: [],
    }
    for (mod, name), fn in patches.items():
        monkeypatch.setattr(mod, name, fn)

    # labels written outside the reader path (unfrozen) are refused
    p.path("manual", "labels.jsonl").write_text("{}\n")
    with pytest.raises(br.FrozenLabelsError, match="not frozen"):
        run.report(p)
    p.path("manual", "labels.jsonl").unlink()

    chunks = run.reader_chunks(p, int(p.conf.pilot["manual"]["reader"]["chunk_size"]))
    assert len(chunks) == 4 and run.reader_chunks(p, 45) == chunks  # write-once, idempotent
    reader = p.conf.pilot["manual"]["reader"]
    manual_dir = p.path("manual", "items.jsonl").parent
    m = p.conf.pilot["manual"]
    for k in range(len(chunks)):
        out = br.read_chunk(
            manual_dir, k, reader, m["criteria"], m["failure_cases"], run=_fake_reader, environ={}
        )
        assert out["outcome"] == "valid"
    frozen = run.merge_labels(p)
    rep = run.report(p)

    assert rep["labels_sha256"] == frozen["sha256"]
    for d in sr.DIRECTIONS:  # the main funnel: 286 sent, 107 judge rejections, 179 kept
        assert rep["funnel"][d]["sent"] == 286
        assert rep["funnel"][d]["fail_judge"] == 107 and rep["funnel"][d]["kept"] == 179
    assert rep["panel"]["originals"] == 97 and rep["panel"]["two_valid"] == 97
    assert rep["panel"]["swaps"] == 80 and rep["panel"]["to_benchmark"]["sent"] == 97
    assert rep["set_a"] == 100 and rep["stop_rule"]["d8"]["n"] == 179
    assert rep["manual"]["accepted"]["n"] == 100 and rep["manual"]["accepted"]["wrong"] == 0
    swap = rep["manual"]["swap"]
    assert swap["confirmed"] == 80 and swap["judge_rejected"] == 80
    # sizing reads the eligible originals of the bulk frame (toy frame: ranks 500-599)
    assert rep["sizing_population"] == {"start": 500, "stop": 86000, "eligible": 100}
    assert rep["stop_rule"]["sizing"]["pool_size"] == 100
    assert not rep["stop_rule"]["sizing"]["holds"] and rep["bulk_first_block"] is None
    assert rep["decision"] == {"bulk": False, "reasons": ["sizing"]}
