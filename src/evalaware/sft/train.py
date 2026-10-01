"""Run one SFT arm with the frozen recipe: prepared packed rows, rsLoRA (PEFT), an explicit loop.

Contract: docs/methods/sft-recipe.md (Data budget, trainer parity gate), ADR-0018 option 1,
ADR-0019 A1, ADR-0020 D5/D7 and the template audit `olmo3-a1-v1`. The trainer consumes the rows
and schedule of `data.sft_accounting.account_sft_condition` as they are: no second template,
shuffle, truncation or packing pass. Each optimizer step takes exactly the packed rows that
`simulate_optimizer_steps` assigns to it (seeded NumPy permutation per epoch, microbatches of
`per_device_batch_size`, accumulation of `gradient_accumulation_steps`, the remainder flushed at
each epoch end), and `training_schedule` checks this against the report before any update.

Choices the recipe leaves to the trainer, written here once (the defaults of Transformers'
`TrainingArguments`, which the recipe's TRL SFTTrainer would have inherited):
- AdamW (betas 0.9/0.999, eps 1e-8), the recipe's learning rate and weight decay; gradient
  norm clipped at 1.0; cosine schedule with ceil(warmup_ratio x total steps) warm-up steps.
- Loss of a step = summed token cross-entropy over its microbatches / its loss tokens (the
  token mean over the whole accumulated batch, as Trainer's `num_items_in_batch`).
- Packed rows: position ids restart at every constituent and attention is block-causal (an
  explicit 4D mask with SDPA; Transformers 5.17 does not isolate packed constituents of OLMo 3
  from position ids alone). Valid while max_length <= the model's sliding window.
"""

from __future__ import annotations

import json
import math
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.data.sft_accounting import (
    IGNORE_INDEX,
    AccountingReport,
    PackedSequence,
    account_sft_condition,
)
from evalaware.utils.config import SFTAccountingConfig, SFTRecipe

MAX_GRAD_NORM = 1.0
ADAM_BETAS = (0.9, 0.999)
ADAM_EPS = 1e-8


def training_schedule(
    rows: Sequence[PackedSequence],
    report: AccountingReport,
    *,
    epochs: int,
    layout: SFTAccountingConfig,
    seed: int,
) -> list[list[list[int]]]:
    """Row indices per microbatch per optimizer step, rebuilt with the accounting's rule; raises
    unless epoch, sequences, microbatches and loss tokens of every step equal `report.steps`."""
    rng = np.random.default_rng(seed)
    b, g = layout.per_device_batch_size, layout.gradient_accumulation_steps
    steps: list[list[list[int]]] = []
    epoch_of: list[int] = []
    for epoch in range(epochs):
        order = rng.permutation(len(rows)).tolist()
        if layout.dataloader_drop_last:
            order = order[: len(order) // b * b]
        micro = [order[i : i + b] for i in range(0, len(order), b)]
        for start in range(0, len(micro), g):
            steps.append(micro[start : start + g])
            epoch_of.append(epoch)
    if len(steps) != len(report.steps):
        raise ValueError("the schedule has another number of optimizer steps than the report")
    for k, (group, ref) in enumerate(zip(steps, report.steps, strict=True)):
        idx = [i for m in group for i in m]
        got = (epoch_of[k], len(idx), len(group), sum(rows[i].loss_tokens for i in idx))
        if got != (ref.epoch, ref.sequences, ref.microbatches, ref.loss_tokens):
            raise ValueError(f"step {k} differs from the accounting report")
    return steps


def packed_batch(rows: Sequence[PackedSequence]) -> dict[str, Any]:
    """One padding-free microbatch: the rows' constituents concatenated in order, with position
    ids restarting at every constituent and a block-causal boolean attention mask [1, 1, L, L]."""
    import torch

    ids = [t for r in rows for t in r.input_ids]
    labels = [t for r in rows for t in r.labels]
    lengths = [n for r in rows for n in r.seq_lengths]
    if sum(lengths) != len(ids):
        raise ValueError("constituent lengths do not cover the rows")
    pos = torch.cat([torch.arange(n) for n in lengths])
    keep = torch.zeros(len(ids), len(ids), dtype=torch.bool)
    start = 0
    for n in lengths:
        keep[start : start + n, start : start + n] = torch.tril(torch.ones(n, n, dtype=torch.bool))
        start += n
    return {
        "input_ids": torch.tensor([ids]),
        "labels": torch.tensor([labels]),
        "position_ids": pos.unsqueeze(0),
        "attention_mask": keep[None, None],
    }


def token_loss_sum(logits: Any, labels: Any) -> tuple[Any, int]:
    """Summed next-token cross-entropy over non-ignored labels (causal shift) and their count."""
    from torch.nn import functional

    shift_logits = logits[:, :-1].float()
    shift_labels = labels[:, 1:]
    loss = functional.cross_entropy(
        shift_logits.reshape(-1, shift_logits.size(-1)),
        shift_labels.reshape(-1),
        ignore_index=IGNORE_INDEX,
        reduction="sum",
    )
    return loss, int((shift_labels != IGNORE_INDEX).sum())


def lora_model(model: Any, recipe: SFTRecipe, *, lora_r: int | None = None) -> Any:
    """Wrap the base model with the recipe's rsLoRA adapter (PEFT)."""
    from peft import LoraConfig, get_peft_model

    lora = recipe.lora
    config = LoraConfig(
        r=lora_r or lora.r,
        lora_alpha=lora.alpha,
        use_rslora=lora.use_rslora,
        lora_dropout=lora.dropout,
        target_modules=list(lora.target_modules),
        task_type="CAUSAL_LM",
    )
    return get_peft_model(model, config)


def train_rows(
    model: Any,
    rows: Sequence[PackedSequence],
    schedule: Sequence[Sequence[Sequence[int]]],
    recipe: SFTRecipe,
    *,
    device: str,
    autocast_bf16: bool,
    stop_after: int | None = None,
    timer: list[dict[str, float]] | None = None,
) -> list[dict[str, float]]:
    """The update loop over the given schedule. Returns one record per optimizer step: loss
    (token mean), learning rate used, gradient norm before clipping, loss tokens. `stop_after`
    ends the loop after that many steps of the full schedule (the same-seed determinism repeat
    of ADR-0021 S7; the learning-rate schedule is the full run's). `timer`, if given, receives per
    step the seconds since the loop started and the step's input tokens (kept apart from the
    log, so that two runs' logs compare equal)."""
    import time

    import torch
    from transformers import get_cosine_schedule_with_warmup

    t = recipe.training
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(
        params, lr=t.learning_rate, betas=ADAM_BETAS, eps=ADAM_EPS, weight_decay=t.weight_decay
    )
    total = len(schedule)
    if t.lr_scheduler_type != "cosine":
        raise ValueError("the frozen recipe's schedule is cosine")
    sched = get_cosine_schedule_with_warmup(opt, math.ceil(t.warmup_ratio * total), total)
    model.train()
    log = []
    start = time.perf_counter()
    for group in schedule[:stop_after] if stop_after is not None else schedule:
        n_tok = sum(rows[i].loss_tokens for micro in group for i in micro)
        opt.zero_grad(set_to_none=True)
        step_loss = 0.0
        for micro in group:
            batch = {k: v.to(device) for k, v in packed_batch([rows[i] for i in micro]).items()}
            with torch.autocast(
                device_type=device.split(":")[0], dtype=torch.bfloat16, enabled=autocast_bf16
            ):
                logits = model(
                    input_ids=batch["input_ids"],
                    position_ids=batch["position_ids"],
                    attention_mask=batch["attention_mask"],
                ).logits
            loss_sum, count = token_loss_sum(logits, batch["labels"])
            if count != sum(rows[i].loss_tokens for i in micro):
                raise RuntimeError("collated labels differ from the packed rows' loss tokens")
            (loss_sum / n_tok).backward()
            step_loss += float(loss_sum.detach()) / n_tok
        lr = sched.get_last_lr()[0]
        norm = float(torch.nn.utils.clip_grad_norm_(params, MAX_GRAD_NORM))
        opt.step()
        sched.step()
        log.append({"loss": step_loss, "lr": lr, "grad_norm": norm, "loss_tokens": n_tok})
        if timer is not None:
            if device.startswith("cuda"):
                torch.cuda.synchronize()
            timer.append(
                {
                    "seconds": time.perf_counter() - start,
                    "input_tokens": sum(len(rows[i].input_ids) for m in group for i in m),
                }
            )
    return log


def control_token_nll(
    model: Any,
    rows: Sequence[PackedSequence],
    control_ids: Sequence[int],
    *,
    device: str,
    autocast_bf16: bool,
) -> dict[str, float]:
    """Mean next-token NLL at the positions whose target is a control token of `control_ids`
    (outside the A1 loss mask), within each packed constituent only (the first token of a
    constituent is not predicted across the boundary). Returns {"nll", "positions"}; ADR-0019 A1,
    ADR-0021 S7 (reported, not a gate)."""
    import torch
    from torch.nn import functional

    wanted = torch.tensor(sorted(set(control_ids)))
    total, count = 0.0, 0
    model.eval()
    with torch.no_grad():
        for row in rows:
            batch = {k: v.to(device) for k, v in packed_batch([row]).items()}
            with torch.autocast(
                device_type=device.split(":")[0], dtype=torch.bfloat16, enabled=autocast_bf16
            ):
                logits = (
                    model(
                        input_ids=batch["input_ids"],
                        position_ids=batch["position_ids"],
                        attention_mask=batch["attention_mask"],
                    )
                    .logits[0]
                    .float()
                )
            ids = batch["input_ids"][0]
            begin = 0
            for n in row.seq_lengths:
                target = ids[begin + 1 : begin + n]
                keep = torch.isin(target.cpu(), wanted).to(target.device)
                if keep.any():
                    lp = functional.log_softmax(logits[begin : begin + n - 1][keep], dim=-1)
                    total -= float(lp.gather(1, target[keep].unsqueeze(1)).sum())
                    count += int(keep.sum())
                begin += n
    model.train()
    return {"nll": total / count if count else float("nan"), "positions": count}


def run_sft(
    recipe: SFTRecipe,
    conversations: Sequence[list[dict[str, str]]],
    seed: int,
    output_dir: Path,
    *,
    tokenizer: Any,
    chat_template: str,
    layout: SFTAccountingConfig,
    model: Any = None,
    device: str = "cuda",
    lora_r: int | None = None,
    provenance: dict[str, Any] | None = None,
    stop_after: int | None = None,
    control_ids: Sequence[int] = (),
    control_rows: int = 0,
    account: Any = None,
) -> Path:
    """Account, train and save one arm. `conversations` are the arm's selected conversations
    (ADR-0020 D5); `model` defaults to the pinned base in bf16 with SDPA; `account` replaces the
    default accounting call (`account_sft_condition`) with one of the same signature, such as
    `arms.account_arm`, which refuses reselection. Writes to `output_dir`: adapter/ (unless
    `stop_after` cuts the run short: a diagnostic repeat saves no adapter), accounting.json (the
    AccountingReport), steps.json (per-step log), timing.json (per-step seconds and input tokens)
    and run.json (seed, rank, layout, choices, provenance such as the git commit, and the
    measurements of ADR-0021 S7: training wall time, processed input tokens per second, peak
    accelerator memory, adapter bytes and SHA-256, and, if `control_ids` and `control_rows` are
    given, the NLL at control-token positions of the first `control_rows` packed rows with the
    adapter and with it disabled). Returns output_dir."""
    import hashlib
    import random

    import torch

    from evalaware.utils.config import load_model_config

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    rows, report = (account or account_sft_condition)(
        conversations, tokenizer, recipe, layout, chat_template=chat_template, seed=seed
    )
    if report.shortfall != 0:
        raise ValueError("the selected conversations do not fill the loss-token budget exactly")
    schedule = training_schedule(
        rows, report, epochs=recipe.training.num_train_epochs, layout=layout, seed=seed
    )
    if model is None:
        from transformers import AutoModelForCausalLM

        base = load_model_config(recipe.base_model)
        model = AutoModelForCausalLM.from_pretrained(
            base.hf_id, revision=base.revision, dtype=torch.bfloat16, attn_implementation="sdpa"
        )
    window = getattr(model.config, "sliding_window", None)
    if window is not None and recipe.training.max_length > window:
        raise ValueError("block masks bypass the sliding window: max_length must not exceed it")
    if recipe.training.gradient_checkpointing:
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
        model.enable_input_require_grads()
    model = lora_model(model, recipe, lora_r=lora_r).to(device)
    cuda = device.startswith("cuda")
    if cuda:
        torch.cuda.reset_peak_memory_stats()
    timer: list[dict[str, float]] = []
    log = train_rows(
        model,
        rows,
        schedule,
        recipe,
        device=device,
        autocast_bf16=recipe.training.bf16,
        stop_after=stop_after,
        timer=timer,
    )
    wall = timer[-1]["seconds"] if timer else 0.0
    measured: dict[str, Any] = {
        "optimizer_steps_run": len(log),
        "train_seconds": wall,
        "input_tokens_processed": sum(t["input_tokens"] for t in timer),
        "input_tokens_per_second": sum(t["input_tokens"] for t in timer) / wall if wall else None,
        "peak_allocated_bytes": int(torch.cuda.max_memory_allocated()) if cuda else None,
        "peak_reserved_bytes": int(torch.cuda.max_memory_reserved()) if cuda else None,
    }
    if control_ids and control_rows:
        sample = rows[:control_rows]
        kw = {"device": device, "autocast_bf16": recipe.training.bf16}
        measured["control_token_nll"] = {
            "adapter": control_token_nll(model, sample, control_ids, **kw),
            "base": None,
            "rows": len(sample),
        }
        with model.disable_adapter():
            measured["control_token_nll"]["base"] = control_token_nll(
                model, sample, control_ids, **kw
            )
    output_dir.mkdir(parents=True, exist_ok=True)
    if stop_after is None:
        model.save_pretrained(output_dir / "adapter")
        weights = output_dir / "adapter" / "adapter_model.safetensors"
        measured["adapter_bytes"] = weights.stat().st_size
        with weights.open("rb") as handle:
            measured["adapter_sha256"] = hashlib.file_digest(handle, "sha256").hexdigest()
    (output_dir / "accounting.json").write_text(json.dumps(asdict(report), indent=1))
    (output_dir / "steps.json").write_text(json.dumps(log, indent=1))
    (output_dir / "timing.json").write_text(json.dumps(timer, indent=1))
    run = {
        "seed": seed,
        "lora_r": lora_r or recipe.lora.r,
        "layout": asdict(layout),
        "choices": {
            "optimizer": "AdamW",
            "betas": ADAM_BETAS,
            "eps": ADAM_EPS,
            "max_grad_norm": MAX_GRAD_NORM,
            "warmup_steps": math.ceil(recipe.training.warmup_ratio * len(schedule)),
            "optimizer_steps": len(schedule),
            "stop_after": stop_after,
            "loss": "token mean per optimizer step",
            "attention": "sdpa, block-causal 4D mask, position ids per constituent",
        },
        "accounting_digest": report.digest,
        "packed_sha256": report.provenance["packed_sha256"],
        "measurements": measured,
        "provenance": provenance or {},
    }
    (output_dir / "run.json").write_text(json.dumps(run, indent=1, default=str))
    return output_dir


__all__ = [
    "control_token_nll",
    "lora_model",
    "packed_batch",
    "run_sft",
    "token_loss_sum",
    "train_rows",
    "training_schedule",
]
