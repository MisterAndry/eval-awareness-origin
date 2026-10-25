"""Verify the paired selection's data identity, write both arms' conversations and account them.

Usage: uv run python scripts/prepare_sft_arms.py [--config arms-wildchat] [--seeds 0 1 2 3 4 1000]
       uv run python scripts/prepare_sft_arms.py --config <arms> --verify-only
Writes data/processed/sft-arms/<config>/{<arm>.jsonl, manifest.json} (gitignored; WildChat user
text) and, for each requested training seed, accounting/<arm>-seed<k>.json: the aggregate
AccountingReport without per-step rows (evalaware.sft.arms). A derived exploratory config
(`--config arms-wildchat-stem`) is admitted and written by evalaware.sft.derived from its
parent's prepared files instead. `--verify-only` checks the composite data identity
(`arms.verify_identity`) and every prepared arm file against its manifest's SHA-256 and writes
nothing (EXP-022's pre-staging check). No model is loaded; no training.
"""

from __future__ import annotations

import argparse
import json

from evalaware.data.sft_accounting import compare_condition_budgets
from evalaware.sft import arms as sa
from evalaware.sft import template as tpl
from evalaware.sft.derived import prepare_derived_arms
from evalaware.utils.config import (
    SFTDerivedArmsConfig,
    load_sft_accounting_config,
    load_trainable_arms_config,
)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", default="arms-wildchat")
    ap.add_argument("--seeds", type=int, nargs="*", default=[], help="training seeds to account")
    ap.add_argument(
        "--verify-only", action="store_true", help="check identity and files; write nothing"
    )
    args = ap.parse_args()
    conf = load_trainable_arms_config(args.config)
    if args.verify_only:
        return verify_only(conf, args.config)
    if isinstance(conf, SFTDerivedArmsConfig):
        manifest = prepare_derived_arms(conf)
    else:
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


def verify_only(conf: object, name: str) -> int:
    """The composite identity and the prepared files' digests of a primary arms config."""
    if isinstance(conf, SFTDerivedArmsConfig):
        raise SystemExit("--verify-only checks a primary (non-derived) arms config")
    record = sa.verify_identity(conf)  # raises on any identity mismatch
    folder = sa.arms_dir(conf)
    manifest = json.loads((folder / "manifest.json").read_text())
    bad = [
        arm
        for arm, spec in manifest["arms"].items()
        if sa.file_sha256(folder / spec["path"]) != spec["sha256"]
    ]
    if manifest["config"] != name or bad:
        raise SystemExit(f"prepared arms of {name} differ from their manifest: {bad or 'config'}")
    arms = {arm: spec["sha256"] for arm, spec in manifest["arms"].items()}
    print(json.dumps({"identity": sorted(record), "arms": arms}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
