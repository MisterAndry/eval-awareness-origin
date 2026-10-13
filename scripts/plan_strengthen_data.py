"""Label-blind census and sizing of EXP-020's second bulk block (datasets.md 5.2.3).

Usage: uv run python scripts/plan_strengthen_data.py [--out <json>]
Reads only local block-1 stage files (pilot ranks, the eligibility table, accepted pairs, their
renderings and responses as token counts) and writes aggregates: the eligible originals left in
the frame, block 1's acceptance with its one-sided 95% Clopper-Pearson lower bound, its eligible
pairs and per-pair loss tokens, the pairs needed for 12 M (`sft_selection.pairs_to_fill`, seed 0),
block 2's size by block 1's rule (`sft_rewrite.bulk_first_block`), the real selector's success on
simulated unions at the lower-bound yield (seed 1) and the expected share of EXP-017's selected
pairs selected again. No label, verdict text or score is read; no text is written.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from evalaware.data import sft_rewrite as sr
from evalaware.data.sft_design import select_exact_budget
from evalaware.data.sft_pilot_run import Pilot, eligibility
from evalaware.data.sft_selection import eligible_pair_losses, pairs_to_fill, stage_candidates
from evalaware.sft import template as tpl
from evalaware.utils.config import load_chat_template_config, load_sft_selection_config
from evalaware.utils.paths import REPO_ROOT

OUT = REPO_ROOT / "experiments" / "EXP-020-s2-strengthen-wildfree-r128" / "results"
RESERVE, WINDOW_MAX = 4096, 4096


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT / "data-census.json")
    args = ap.parse_args()
    sel = load_sft_selection_config("select-wildchat-strengthen")
    p = Pilot("rewrite-wildchat-bulk")
    order = pd.read_parquet(p.path("order.parquet"))
    elig = eligibility(p, order["id"])
    rank = order["pilot_rank"].to_numpy()
    win = p.conf.pilot["window"]
    in_win = elig & (rank >= int(win["start"])) & (rank < int(win["stop"]))
    sent = pd.read_parquet(p.path("sent.parquet"))
    main_ids = list(sent.loc[sent["role"] == "main", "id"])
    if list(order[in_win].head(len(main_ids))["id"]) != main_ids:
        raise SystemExit("block 1 is not the first eligible originals of its window")
    last = int(sent.loc[sent["role"] == "main", "pilot_rank"].max())
    remaining = int((in_win & (rank > last)).sum())

    cand = stage_candidates(["rewrite-wildchat-bulk"])
    tconf = load_chat_template_config(sel.template)
    e = eligible_pair_losses(
        list(cand["to_benchmark"]), list(cand["paraphrase_free"]), list(cand["response"]),
        tokenizer=tpl.base_tokenizer(tconf), template=tpl.a1_template(tpl.official_template(tconf)),
        max_length=sel.max_length,
    )  # fmt: skip
    loss = e["loss"]
    accepted, n_sent, eligible = len(cand), len(main_ids), len(loss)
    lower = sr.cp_lower(accepted, n_sent, 0.95)
    share = eligible / accepted
    need = pairs_to_fill(loss, sel.budget, reserve=RESERVE, seed=0)
    q999 = int(np.quantile(need, 0.999))
    union_eligible = q999 + WINDOW_MAX
    block2_eligible = union_eligible - eligible
    originals = math.ceil(block2_eligible / (lower * share))
    block2 = sr.bulk_first_block(originals, remaining, 1000)

    rng = np.random.default_rng(1)
    ok = 0
    for _ in range(200):
        extra = rng.choice(loss, size=rng.binomial(block2, lower * share), replace=True)
        pool = np.concatenate([loss, extra]).astype(np.int64)
        try:
            chosen = select_exact_budget(pool, sel.budget, seed=sel.seed)
            ok += int(int(pool[chosen].sum()) == sel.budget)
        except ValueError:
            pass
    expected_union = eligible + block2 * (accepted / n_sent) * share
    record = {
        "frame": {"eligible_in_window": int(in_win.sum()), "block1_sent": n_sent,
                  "block1_last_rank": last, "remaining_eligible": remaining},
        "block1": {"accepted": accepted, "acceptance": accepted / n_sent,
                   "acceptance_lower95_one_sided": lower, "special_token_pairs": e["special"],
                   "too_long_pairs": e["too_long"], "eligible_pairs": eligible,
                   "eligible_share": share, "loss_mean": float(loss.mean()),
                   "loss_sd": float(loss.std(ddof=1)), "loss_max": int(loss.max()),
                   "input_free_mean": float(e["input_free"].mean()),
                   "input_bench_mean": float(e["input_bench"].mean())},
        "pairs_to_fill_12m": {"mean": float(need.mean()), "sd": float(need.std(ddof=1)),
                              "q500": int(np.quantile(need, 0.5)), "q999": q999,
                              "max": int(need.max()), "reps": len(need), "seed": 0},
        "block2": {"union_eligible_needed": union_eligible, "eligible_needed": block2_eligible,
                   "accepted_target": math.ceil(block2_eligible / share),
                   "originals_needed": originals, "originals": block2},
        "selector_success_at_lower_yield": {"filled": ok, "of": 200, "seed": 1},
        "exp017_reselected_expected_share": float(need.mean()) / expected_union,
    }  # fmt: skip
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps(record, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
