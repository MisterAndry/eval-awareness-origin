"""Launch one SFT run of one arm with the frozen recipe (evalaware.sft.train.run_sft).

Usage: uv run python scripts/run_sft.py --arm wild_bench --conversations <selected.jsonl> \
           --seed 0 [--device cuda] [--lora-r 128] [--out artifacts/sft/<arm>-seed0]
The conversations file holds the arm's selected conversations (ADR-0020 D5; one JSON list of
messages per line), written by the paired selection. Measured runs happen on the DGX Spark only
after the owner's training release (ADR-0021, ADR-0023 W1); local runs are for debugging.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from evalaware.sft import template as tpl
from evalaware.sft.train import run_sft
from evalaware.utils.config import (
    load_chat_template_config,
    load_sft_accounting_config,
    load_sft_recipe,
)
from evalaware.utils.paths import ARTIFACTS_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--arm", required=True)
    ap.add_argument("--conversations", type=Path, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--lora-r", type=int, default=None, help="rank sweep only; record in README")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()
    lines = args.conversations.read_text(encoding="utf-8").splitlines()
    conversations = [json.loads(x) for x in lines if x.strip()]
    conf = load_chat_template_config()
    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    out = args.out or ARTIFACTS_DIR / "sft" / f"{args.arm}-seed{args.seed}"
    print(
        run_sft(
            load_sft_recipe(),
            conversations,
            args.seed,
            out,
            tokenizer=tpl.base_tokenizer(conf),
            chat_template=tpl.a1_template(tpl.official_template(conf)),
            layout=load_sft_accounting_config(),
            device=args.device,
            lora_r=args.lora_r,
            provenance={"arm": args.arm, "git_commit": commit, "template": conf.id},
        )
    )


if __name__ == "__main__":
    main()
