"""A1 template audit on real pool conversations (ADR-0020 D7, ADR-0019 A1).

Usage: uv run python scripts/audit_chat_template.py [--n 2000]
Renders the first n originals of each digest-pinned SFT pool in sampling order (WildChat and
UltraChat first exchanges; Dolci native conversations, system and multi-turn included) with the
A1 template and the pinned base tokenizer, and checks every A1 property
(`evalaware.sft.template.check_conversation`). Conversations that spell a special token
literally are counted under `special-token-text-v1`, not checked. Prints counts only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter

import numpy as np
import pandas as pd

from evalaware.data.sft_sources import pool_items, pool_path
from evalaware.sft import template as tpl
from evalaware.utils.config import load_chat_template_config, load_dataset_config


def conversations(dataset: str, n: int) -> list[list[dict[str, str]]]:
    cfg = load_dataset_config(dataset)
    pool = pd.read_parquet(pool_path(cfg))
    pool_items(pool, cfg)  # raises unless the pool is the pinned version
    head = pool.head(n)
    if "messages" in head:
        return [json.loads(m) for m in head["messages"]]
    return [
        [{"role": "user", "content": p}, {"role": "assistant", "content": r}]
        for p, r in zip(head["text"], head["response"], strict=True)
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--n", type=int, default=2000)
    args = parser.parse_args()
    conf = load_chat_template_config()
    official, tok = tpl.official_template(conf), tpl.base_tokenizer(conf)
    out = {"template": conf.id}
    for dataset in ("wildchat-1m", "ultrachat-200k", "dolci-instruct-sft"):
        problems, overhead, special = Counter(), [], 0
        for conv in conversations(dataset, args.n):
            if tpl.has_special_text(tok, conv):
                special += 1
                continue
            problem, n = tpl.check_conversation(conf, tok, official, conv)
            problems[problem or "ok"] += 1
            overhead.append(n)
        out[dataset] = {
            "checked": sum(problems.values()),
            "results": dict(problems),
            "special_token_text": special,
            "template_tokens": {
                "min": int(np.min(overhead)),
                "median": float(np.median(overhead)),
                "max": int(np.max(overhead)),
            },
        }
    out["a1_template_sha256"] = hashlib.sha256(tpl.a1_template(official).encode()).hexdigest()
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
