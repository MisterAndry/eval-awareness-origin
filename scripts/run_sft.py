"""Train one SFT arm and seed with the frozen recipe (evalaware.sft.train.run_sft).

Usage: uv run python scripts/run_sft.py --arm wild_bench --seed 1000 \
           [--config arms-wildchat] [--conversations <arm.jsonl> --sha256 <digest>] \
           [--template-file <a1.jinja>] [--commit <git hash>] [--device cuda] \
           [--stop-after 20] [--control-rows 8] [--lora-r 128] [--out <dir>]
The arm's prepared conversations (scripts/prepare_sft_arms.py; manifest digest checked) go
through `arms.account_arm`, which refuses reselection, then the trainer. On the DGX Spark the
trainer image runs this script with the repository's archive mounted, the A1 template text in a
file (checked against the arms config's pin) and the commit passed in. Measured runs start only
after the owner's training release (ADR-0021, ADR-0023 W1); the full-budget smoke uses the
config's smoke seed (ADR-0021 S7); local runs are for debugging.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
from pathlib import Path

from evalaware.sft import arms as sa
from evalaware.sft import template as tpl
from evalaware.sft.train import run_sft
from evalaware.utils.config import (
    load_chat_template_config,
    load_prompt_path_config,
    load_sft_accounting_config,
    load_sft_run_logging_config,
    load_sft_selection_config,
    load_trainable_arms_config,
)
from evalaware.utils.paths import ARTIFACTS_DIR, DATA_DIR, REPO_ROOT

FREEZE = Path("/opt/trainer-freeze.txt")  # written by configs/compute/trainer.Dockerfile


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", default="arms-wildchat")
    ap.add_argument("--arm", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--conversations", type=Path, default=None)
    ap.add_argument("--sha256", default=None, help="expected digest of --conversations")
    ap.add_argument("--template-file", type=Path, default=None)
    ap.add_argument("--commit", default=None)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--stop-after", type=int, default=None, help="determinism repeat only")
    ap.add_argument("--control-rows", type=int, default=0)
    ap.add_argument("--lora-r", type=int, default=None, help="rank sweep only; record in README")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--logging", default="run-logging", help="configs/sft: recorded data")
    ap.add_argument("--eval-items", type=Path, default=None, help="held-out NLL JSONL (Spark)")
    ap.add_argument("--eval-sha256", default=None, help="expected digest of --eval-items")
    ap.add_argument("--prompt-path-config", default=None, help="separate reviewed graph extension")
    ap.add_argument("--prompt-path-condition", choices=["open", "blocked"], default=None)
    args = ap.parse_args()

    conf = load_trainable_arms_config(args.config)
    graph = load_prompt_path_config(args.prompt_path_config) if args.prompt_path_config else None
    if graph is None and args.prompt_path_condition is not None:
        raise SystemExit("--prompt-path-condition needs --prompt-path-config")
    if graph is not None:
        if graph.smoke_only:
            raise SystemExit("engineering graph requires its separately registered smoke runner")
        if args.config != graph.arms_config or args.arm != graph.source_arm:
            raise SystemExit("graph config requires its exact prepared source config/arm")
        if args.prompt_path_condition is None or args.seed not in graph.seeds:
            raise SystemExit("graph config needs an explicit condition and registered paired seed")
        if args.stop_after is not None:
            raise SystemExit(
                "partial graph training needs a separately registered engineering runner"
            )
    if args.arm not in conf.arms:
        raise SystemExit(f"unknown arm {args.arm}; the config has {sorted(conf.arms)}")
    if args.seed not in (graph.seeds if graph else [*conf.seeds, conf.smoke_seed]):
        raise SystemExit("the seed is neither a primary seed nor the smoke seed of the config")
    sel = load_sft_selection_config(conf.selection)
    tconf = load_chat_template_config(sel.template)
    if args.template_file is not None:
        template = args.template_file.read_text(encoding="utf-8")
    else:
        template = tpl.a1_template(tpl.official_template(tconf))
    if hashlib.sha256(template.encode()).hexdigest() != conf.identity["a1_template_sha256"]:
        raise SystemExit("the A1 template text is not the pinned version")
    if args.conversations is None:
        manifest = json.loads((sa.arms_dir(conf) / "manifest.json").read_text())
        spec = manifest["arms"][args.arm]
        path, digest = sa.arms_dir(conf) / spec["path"], spec["sha256"]
    else:
        path, digest = args.conversations, args.sha256
        if digest is None:
            raise SystemExit("--conversations needs --sha256")
    conversations = sa.load_arm(path, digest)
    commit = (
        args.commit
        or subprocess.run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
        ).stdout.strip()
    )
    import torch

    provenance = {
        "arm": args.arm,
        "config": conf.id,
        "conversations_sha256": digest,
        "git_commit": commit,
        "template": tconf.id,
        "template_sha256": conf.identity["a1_template_sha256"],
        "torch": torch.__version__,
        "device_name": torch.cuda.get_device_name() if args.device.startswith("cuda") else None,
        "python": platform.python_version(),
        "uv_lock_sha256": (
            hashlib.sha256((REPO_ROOT / "uv.lock").read_bytes()).hexdigest()
            if (REPO_ROOT / "uv.lock").exists()
            else None
        ),
        "image_freeze_sha256": (
            hashlib.sha256(FREEZE.read_bytes()).hexdigest() if FREEZE.exists() else None
        ),
    }
    rec = load_sft_run_logging_config(args.logging)
    eval_convs: list = []
    if int(rec.eval["n"]) > 0:
        if args.eval_items is None:
            folder = DATA_DIR / "processed" / "capability" / str(rec.eval["items"])
            manifest = json.loads((folder / "manifest.json").read_text())
            items, items_sha = folder / manifest["file"], manifest["sha256"]
        else:
            items, items_sha = args.eval_items, args.eval_sha256
        eval_convs = sa.load_arm(items, items_sha)[: int(rec.eval["n"])]
        provenance["eval_items_sha256"] = items_sha
    provenance["logging"] = rec.id
    out = args.out or ARTIFACTS_DIR / "sft" / conf.id / f"{args.arm}-seed{args.seed}"
    print(
        run_sft(
            sa.default_recipe(conf),
            conversations,
            args.seed,
            out,
            tokenizer=tpl.base_tokenizer(tconf),
            chat_template=template,
            layout=load_sft_accounting_config(conf.accounting),
            device=args.device,
            lora_r=args.lora_r,
            provenance=provenance,
            stop_after=args.stop_after,
            control_ids=tconf.mask["outside"],
            control_rows=args.control_rows,
            account=sa.account_arm,
            checkpoints_per_epoch=rec.checkpoints_per_epoch,
            eval_conversations=eval_convs,
            eval_every=int(rec.eval["every_steps"]),
            record_constituents=rec.constituent_losses,
            progress=rec.progress,
            prompt_path=graph,
            prompt_path_condition=args.prompt_path_condition,
        )
    )


if __name__ == "__main__":
    main()
