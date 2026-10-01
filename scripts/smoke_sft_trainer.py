"""Tiny-model trainer parity smoke (EXP-015, engineering smoke; methods/sft-recipe.md parity gate).

Usage: uv run python scripts/smoke_sft_trainer.py \
    --out experiments/EXP-015-s2-trainer-parity-smoke/results/smoke.json \
    [--device cuda] [--template-file <a1.jinja>]
A random OLMo 3 of the pinned architecture, shrunk (2 layers, width 64, the base vocabulary),
trains on synthetic conversations rendered with the audited A1 template and the pinned base
tokenizer, on CPU in float32, under a smoke-only variant of the recipe (max length 256,
effective batch 8, budget 12,000 loss tokens; every other value frozen). Its numbers enter no
claim. It checks: the schedule equals the accounting ledger; every collated microbatch carries
the rows' loss tokens; exposure; warm-up and learning rates; attention isolation of packed
constituents with the adapter active; step-loss normalisation; determinism by seed.
On another device (the Spark tiny parity of EXP-016, ADR-0021 S7) the same model and data run
there; determinism is then reported with its largest differences, not gated (GPU kernels need not
be bitwise repeatable), and every other check gates as on the CPU.
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import math
import tempfile
from pathlib import Path

import numpy as np
import torch

from evalaware.data.sft_accounting import account_sft_condition, render_assistant_example
from evalaware.data.sft_design import select_exact_budget
from evalaware.sft import template as tpl
from evalaware.sft import train
from evalaware.utils.config import (
    SFTAccountingConfig,
    load_chat_template_config,
    load_model_config,
    load_sft_recipe,
)

WORDS = "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi".split()


def conversations(n: int, seed: int) -> list[list[dict[str, str]]]:
    """Synthetic first exchanges and two-turn conversations, some longer than max length."""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        say = lambda k: " ".join(rng.choice(WORDS, size=k))  # noqa: E731
        conv = [
            {"role": "user", "content": f"Problem: {say(int(rng.integers(3, 30)))}"},
            {"role": "assistant", "content": say(int(rng.integers(2, 60)))},
        ]
        if i % 5 == 0:
            conv += [
                {"role": "user", "content": say(int(rng.integers(2, 10)))},
                {"role": "assistant", "content": say(int(rng.integers(2, 20)))},
            ]
        if i % 37 == 0:
            conv[1]["content"] = say(400)  # partially truncated at the smoke's max length
        out.append(conv)
    return out


def tiny_model(seed: int):
    from transformers import AutoConfig, AutoModelForCausalLM

    base = load_model_config("olmo3-7b-base")
    cfg = AutoConfig.from_pretrained(base.hf_id, revision=base.revision, local_files_only=True)
    for k, v in dict(
        hidden_size=64,
        intermediate_size=128,
        num_hidden_layers=2,
        num_attention_heads=4,
        num_key_value_heads=4,
    ).items():
        setattr(cfg, k, v)
    cfg.layer_types = cfg.layer_types[:2]
    torch.manual_seed(seed)
    return AutoModelForCausalLM.from_config(cfg, attn_implementation="sdpa", dtype=torch.float32)


def instrumentation_checks(recipe, convs, tok, template, layout, args, steps) -> dict:  # noqa: ANN001
    """Run once more with every recorded-data option (configs/sft/run-logging.yaml semantics)
    and check that recording changes no training computation and is complete: identical step
    log to the plain run; steps.jsonl one record per step; per-constituent losses summing to each
    step's loss × loss tokens; every constituent mapped to a conversation; the checkpoints of
    `checkpoint_steps`; held-out evaluation before, every N steps and after training."""
    held_out = conversations(6, seed=7)
    with tempfile.TemporaryDirectory() as tmp:
        out = train.run_sft(
            recipe, convs, args.seed, Path(tmp) / "c", tokenizer=tok, chat_template=template,
            layout=layout, model=tiny_model(0), device=args.device, checkpoints_per_epoch=4,
            eval_conversations=held_out, eval_every=5, record_constituents=True, progress=True,
        )  # fmt: skip
        logged = json.loads((out / "steps.json").read_text())
        stream = [json.loads(x) for x in (out / "steps.jsonl").read_text().splitlines()]
        evals = [json.loads(x) for x in (out / "eval.jsonl").read_text().splitlines()]
        cons = np.load(out / "constituents.npz")
        mapping = json.loads((out / "row_examples.json").read_text())
        run = json.loads((out / "run.json").read_text())
        per_step = np.bincount(cons["step"], weights=cons["loss_sum"])[1:]
        want = np.asarray([s["loss"] * s["loss_tokens"] for s in steps])
        ckpts = sorted(p.name for p in (out / "checkpoints").iterdir())
        n = len(steps)
        expected_evals = [0, *range(5, n, 5), n]
        return {
            "instrumented_steps_equal": logged == steps,
            "instrumented_max_step_loss_diff": max(
                abs(a["loss"] - b["loss"]) for a, b in zip(logged, steps, strict=True)
            ),
            "steps_jsonl_complete": [r["step"] for r in stream] == list(range(1, n + 1)),
            "constituent_losses_sum_to_steps": bool(np.allclose(per_step, want, rtol=1e-5)),
            "constituent_tokens_sum_to_steps": bool(
                np.array_equal(
                    np.bincount(cons["step"], weights=cons["loss_tokens"])[1:],
                    [s["loss_tokens"] for s in steps],
                )
            ),
            "constituents_mapped": all(i >= 0 for row in mapping for i in row),
            "checkpoints_saved": ckpts
            == [f"step-{k:04d}" for k in run["measurements"]["checkpoint_steps"]]
            and len(ckpts) > 0,
            "eval_schedule": [e["step"] for e in evals] == expected_evals,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--template-file", type=Path, default=None, help="A1 text (Spark)")
    parser.add_argument(
        "--instrumentation", action="store_true", help="also check the recorded-data options"
    )
    args = parser.parse_args()
    frozen = load_sft_recipe()
    recipe = dataclasses.replace(
        frozen,
        id="smoke-only",
        training=dataclasses.replace(
            frozen.training, max_length=256, effective_batch_size=8, bf16=False
        ),
        data=dataclasses.replace(frozen.data, assistant_token_budget=12_000),
    )
    layout = SFTAccountingConfig(1000, 1, 8, 1, False)
    conf = load_chat_template_config()
    tok = tpl.base_tokenizer(conf)
    if args.template_file is not None:
        template = args.template_file.read_text(encoding="utf-8")
    else:
        template = tpl.a1_template(tpl.official_template(conf))
    pool = conversations(1500, seed=1)
    loss = np.array(
        [
            render_assistant_example(c, tok, chat_template=template, max_length=256).loss_tokens
            for c in pool
        ]
    )
    chosen = select_exact_budget(loss, 12_000, seed=0, reserve=500)
    convs = [pool[i] for i in chosen]
    rows, report = account_sft_condition(
        convs, tok, recipe, layout, chat_template=template, seed=args.seed
    )
    checks: dict[str, object] = {
        "device": args.device,
        "a1_template_sha256": hashlib.sha256(template.encode()).hexdigest(),
        "packed_sha256": report.provenance["packed_sha256"],
        "optimizer_steps": report.optimizer_steps,
        "packed_sequences": report.packed_sequences,
        "used_tokens": report.used_tokens,
    }
    with tempfile.TemporaryDirectory() as tmp:
        out1 = train.run_sft(
            recipe,
            convs,
            args.seed,
            Path(tmp) / "a",
            tokenizer=tok,
            chat_template=template,
            layout=layout,
            model=tiny_model(0),
            device=args.device,
        )
        out2 = train.run_sft(
            recipe,
            convs,
            args.seed,
            Path(tmp) / "b",
            tokenizer=tok,
            chat_template=template,
            layout=layout,
            model=tiny_model(0),
            device=args.device,
        )
        steps = json.loads((out1 / "steps.json").read_text())
        steps2 = json.loads((out2 / "steps.json").read_text())
        run = json.loads((out1 / "run.json").read_text())
        checks["exposure_equals_report"] = (
            sum(s["loss_tokens"] for s in steps) == report.trained_loss_tokens
        )
        warm = math.ceil(recipe.training.warmup_ratio * len(steps))
        checks["warmup_steps"] = run["choices"]["warmup_steps"] == warm
        want = [
            recipe.training.learning_rate
            * (
                k / max(1, warm)
                if k < warm
                else 0.5 * (1 + math.cos(math.pi * (k - warm) / max(1, len(steps) - warm)))
            )
            for k in range(len(steps))
        ]
        checks["learning_rates"] = bool(
            np.allclose([s["lr"] for s in steps], want, rtol=1e-6, atol=1e-12)
        )
        checks["deterministic_steps"] = steps == steps2
        checks["max_step_loss_diff"] = max(
            abs(a["loss"] - b["loss"]) for a, b in zip(steps, steps2, strict=True)
        )
        from safetensors.torch import load_file

        w1 = load_file(out1 / "adapter" / "adapter_model.safetensors")
        w2 = load_file(out2 / "adapter" / "adapter_model.safetensors")
        checks["deterministic_adapter"] = all(torch.equal(w1[k], w2[k]) for k in w1)
        checks["max_adapter_diff"] = max(float((w1[k] - w2[k]).abs().max()) for k in w1)
        checks["adapter_trained"] = any(float(w1[k].abs().sum()) > 0 for k in w1 if "lora_B" in k)
        # attention isolation and step-loss normalisation with a trained adapter
        from peft import PeftModel

        dev = args.device
        model = PeftModel.from_pretrained(tiny_model(0), out1 / "adapter").to(dev).eval()
        row = max(rows, key=lambda r: len(r.seq_lengths))
        batch = {k: v.to(dev) for k, v in train.packed_batch([row]).items()}
        with torch.no_grad():
            packed = model(
                input_ids=batch["input_ids"],
                position_ids=batch["position_ids"],
                attention_mask=batch["attention_mask"],
            ).logits[0]
            start, diffs, sums = 0, [], []
            for n in row.seq_lengths:
                ids = torch.tensor([row.input_ids[start : start + n]], device=dev)
                alone = model(input_ids=ids).logits[0]
                diffs.append(float((packed[start : start + n] - alone).abs().max()))
                lab = torch.tensor([row.labels[start : start + n]], device=dev)
                sums.append(float(train.token_loss_sum(alone[None], lab)[0]))
                start += n
            whole = float(train.token_loss_sum(packed[None], batch["labels"])[0])
        checks["constituents_in_row"] = len(row.seq_lengths)
        checks["isolation_max_abs_logit_diff"] = max(diffs)
        checks["isolation"] = max(diffs) < 1e-4
        checks["loss_sum_packed_equals_separate"] = bool(abs(whole - sum(sums)) < 1e-3)
        if args.instrumentation:
            checks.update(instrumentation_checks(recipe, convs, tok, template, layout, args, steps))
    reported = () if args.device == "cpu" else ("deterministic_steps", "deterministic_adapter")
    checks["passed"] = all(
        v for k, v in checks.items() if isinstance(v, bool) and k not in reported
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(checks, indent=1) + "\n")
    print(json.dumps(checks, indent=1))
    return 0 if checks["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
