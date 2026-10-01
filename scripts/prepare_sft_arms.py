"""Verify the paired selection's data identity, write both arms' conversations and account them.

Usage: uv run python scripts/prepare_sft_arms.py [--config arms-wildchat] [--seeds 0 1 2 3 4 1000]
Writes data/processed/sft-arms/<config>/{<arm>.jsonl, manifest.json} (gitignored; WildChat user
text) and, for each requested training seed, accounting/<arm>-seed<k>.json: the aggregate
AccountingReport without per-step rows (evalaware.sft.arms). No model is loaded; no training.
"""

from __future__ import annotations

import argparse
import json

from evalaware.data.sft_accounting import compare_condition_budgets
from evalaware.sft import arms as sa
from evalaware.sft import template as tpl
from evalaware.utils.config import load_sft_accounting_config, load_sft_arms_config


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", default="arms-wildchat")
    ap.add_argument("--seeds", type=int, nargs="*", default=[], help="training seeds to account")
    args = ap.parse_args()
    conf = load_sft_arms_config(args.config)
    manifest = sa.prepare_arms(conf)
    print(json.dumps({k: manifest[k] for k in ("ids_sha256", "arms")}, indent=1))
    if not args.seeds:
        return 0
    template, tconf = sa.a1_template(conf)
    tokenizer = tpl.base_tokenizer(tconf)
    recipe = sa.default_recipe(conf)
    layout = load_sft_accounting_config(conf.accounting)
    out = sa.arms_dir(conf) / "accounting"
    out.mkdir(parents=True, exist_ok=True)
    for seed in args.seeds:
        reports = []
        for arm, spec in manifest["arms"].items():
            convs = sa.load_arm(sa.arms_dir(conf) / spec["path"], spec["sha256"])
            _, report = sa.account_arm(
                convs, tokenizer, recipe, layout, chat_template=template, seed=seed
            )
            reports.append(report)
            summary = {"arm": arm, "input_file_sha256": spec["sha256"]}
            summary.update(sa.accounting_summary(report))
            (out / f"{arm}-seed{seed}.json").write_text(json.dumps(summary, indent=1) + "\n")
            print(
                f"{arm} seed {seed}: packed {report.packed_sequences}, steps "
                f"{report.optimizer_steps}, input tokens {report.selected_input_tokens}",
                flush=True,
            )
        print(f"seed {seed}: {compare_condition_budgets(reports)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
