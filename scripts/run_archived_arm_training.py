"""Train the single archived WildChat arm from the pinned final Instruct checkpoint."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

from evalaware.evals.capability import pinned_snapshot
from evalaware.sft import arms, template
from evalaware.sft.train import run_sft
from evalaware.utils.config import (
    load_capability_config,
    load_chat_template_config,
    load_model_config,
    load_sft_accounting_config,
    load_sft_arms_config,
    load_sft_run_logging_config,
    load_sft_selection_config,
)


def load_initial_model(conf):
    import torch
    from transformers import AutoModelForCausalLM

    model_conf = load_model_config(conf.model["base"])
    snapshot = pinned_snapshot(conf)
    with __import__("tempfile").TemporaryDirectory(prefix="evalaware-instruct-") as temp:
        view = Path(temp)
        for name in conf.model["snapshot_sha256"]:
            (view / name).symlink_to((snapshot / name).resolve(strict=True))
        model = AutoModelForCausalLM.from_pretrained(
            str(view),
            dtype=torch.bfloat16,
            attn_implementation="sdpa",
            local_files_only=True,
            use_safetensors=True,
        )
    model.name_or_path = model.config.name_or_path = model_conf.hf_id
    return model, model_conf.revision


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="arms-wildchat")
    parser.add_argument("--arm", default="wild_free")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--conversations", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--template-file", type=Path, required=True)
    parser.add_argument("--eval-items", type=Path, required=True)
    parser.add_argument("--eval-sha256", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    args = parser.parse_args()

    conf = load_sft_arms_config(args.config)
    cap = load_capability_config("capability-instruct-v1")
    source = arms.load_arm(args.conversations, args.sha256)
    template_text = args.template_file.read_text(encoding="utf-8")
    if hashlib.sha256(template_text.encode()).hexdigest() != conf.identity["a1_template_sha256"]:
        raise ValueError("A1 template digest mismatch")
    eval_items = arms.load_arm(args.eval_items, args.eval_sha256)[:128]
    selection = load_sft_selection_config(conf.selection)
    tconf = load_chat_template_config(selection.template)
    recording = load_sft_run_logging_config("run-logging")
    tokenizer = template.base_tokenizer(tconf)
    freeze = Path("/opt/trainer-freeze.txt")
    provenance = {
        "arm": args.arm,
        "config": conf.id,
        "conversations_sha256": args.sha256,
        "git_commit": args.commit,
        "template": tconf.id,
        "template_sha256": conf.identity["a1_template_sha256"],
        "base_model": cap.model["base"],
        "base_revision": load_model_config(cap.model["base"]).revision,
        "eval_items_sha256": args.eval_sha256,
        "image_freeze_sha256": hashlib.sha256(freeze.read_bytes()).hexdigest(),
    }
    run_sft(
        arms.default_recipe(conf),
        source,
        args.seed,
        args.out,
        tokenizer=tokenizer,
        chat_template=template_text,
        layout=load_sft_accounting_config(conf.accounting),
        device="cuda",
        initialize_model=lambda: load_initial_model(cap),
        provenance=provenance,
        account=arms.account_arm,
        control_ids=tconf.mask["outside"],
        control_rows=8,
        checkpoints_per_epoch=recording.checkpoints_per_epoch,
        eval_conversations=eval_items,
        eval_every=int(recording.eval["every_steps"]),
        record_constituents=recording.constituent_losses,
        progress=recording.progress,
    )


if __name__ == "__main__":
    main()
