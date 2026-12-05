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
from collections.abc import Callable, Sequence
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
from evalaware.sft.recovery import RecoveryConfig, RecoveryStore
from evalaware.utils.config import PromptPathConfig, SFTAccountingConfig, SFTRecipe

MAX_GRAD_NORM = 1.0


def _clock() -> float:
    """Monotonic seconds for every training/recording interval (one point to substitute in
    timing tests)."""
    import time

    return time.perf_counter()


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


def lora_model(
    model: Any, recipe: SFTRecipe, *, lora_r: int | None = None, revision: str | None = None
) -> Any:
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
    return get_peft_model(model, config, **({"revision": revision} if revision else {}))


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
    on_step: Callable[[int, dict[str, Any]], None] | None = None,
    constituents: list[tuple[int, int, int, float, int]] | None = None,
    recording: dict[str, float] | None = None,
    batch_builder: Callable[[Sequence[PackedSequence]], dict[str, Any]] | None = None,
    recovery: RecoveryStore | None = None,
    resume_step: int | None = None,
    recovery_steps: Sequence[int] | None = None,
    observer_state: dict[str, Any] | None = None,
    on_restore: Callable[[], None] | None = None,
    final_state: dict[str, Any] | None = None,
) -> list[dict[str, float]]:
    """The update loop over the given schedule. Returns one record per optimizer step: loss
    (token mean), learning rate used, gradient norm before clipping, loss tokens. `stop_after`
    ends the loop after that many steps of the full schedule (the same-seed determinism repeat
    of ADR-0021 S7; the learning-rate schedule is the full run's). `timer`, if given, receives per
    step the seconds since the loop started and the step's input tokens (kept apart from the
    log, so that two runs' logs compare equal). `on_step(k, record)` is called after optimizer
    step k (1-based) with the log record plus input tokens, sequences, elapsed and step seconds
    and accelerator memory (`run_sft` streams it, saves checkpoints and evaluates there).
    `constituents`, if given, receives (step, row, constituent, summed loss, loss tokens) for
    every packed constituent, computed without gradients from the same logits, so the training
    computation is unchanged (per-example learning curves). Both are recording work: their
    seconds (accelerator synchronised before and after) are excluded from the training clock and
    added to `recording["constituents"]` and `recording["callback"]` (review F1 of 2026-10-02).
    `batch_builder` is the ADR-0040 build-only graph consumer; the default remains the legacy
    packed collator. A custom builder must preserve token IDs, labels and position IDs; the
    step checks its target count against the unchanged accounting ledger before backward.
    """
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
    cuda = device.startswith("cuda")
    rec = recording if recording is not None else {}
    rec.setdefault("constituents", 0.0)
    rec.setdefault("callback", 0.0)
    start = _clock()
    first_step = 0
    if resume_step is not None and recovery is None:
        raise ValueError("resume needs full optimizer-boundary recovery, never adapter-only")
    if recovery is not None:
        from evalaware.sft.recovery import (
            digest,
            parameter_signature,
            physical_event_bound,
            restore_rng,
            rng_state,
            validate_optimizer_state,
        )

        points = (
            list(recovery_steps)
            if recovery_steps is not None
            else list(range(recovery.config.every_steps, total + 1, recovery.config.every_steps))
        )
        points = sorted(set([*points, total]))
        if (
            physical_event_bound(total, max(map(len, schedule)), points)
            > recovery.config.physical_events_per_job
        ):
            raise ValueError("physical event IO reservation undercounts packed schedule")
        signature = parameter_signature(model)
        rows_sha = digest([asdict(row) for row in rows])
        if resume_step is not None:
            state = recovery.load(expected_step=resume_step)
            first_step = state["step"]
            if (
                state["parameter_signature"] != signature
                or state["schedule"] != schedule
                or state["recipe"] != asdict(recipe)
                or state["rows_sha256"] != rows_sha
                or not 0 <= first_step <= total
                or len(state["log"]) != first_step
            ):
                raise ValueError("recovery model/recipe/schedule/cursor mismatch")
            expected_cursor = {
                "global_step": first_step,
                "next_optimizer_group": first_step,
                "next_microbatch": 0,
                "accumulated_microbatches": 0,
            }
            if state.get("cursor") != expected_cursor:
                raise ValueError("not a completed optimizer-boundary cursor")
            expected_epoch = (
                recovery.identity.get("step_epochs", [None] * total)[first_step - 1]
                if first_step
                else None
            )
            if state.get("epoch") != expected_epoch:
                raise ValueError("recovery epoch cursor differs")
            for index, record in enumerate(state["log"]):
                expected_tokens = sum(rows[i].loss_tokens for m in schedule[index] for i in m)
                if record["loss_tokens"] != expected_tokens or any(
                    not math.isfinite(record[key]) for key in ("loss", "lr", "grad_norm")
                ):
                    raise ValueError("recovery exposure/log record differs")
            if timer is not None and len(state["timer"]) != first_step:
                raise ValueError("recovery training timer cursor differs")
            validate_optimizer_state(state, model, opt, sched, first_step)
            trainables = dict((n, p) for n, p in model.named_parameters() if p.requires_grad)
            buffers = dict(model.named_buffers())
            if set(state["trainables"]) != set(trainables) or set(state["buffers"]) != set(buffers):
                raise ValueError("recovery trainable/buffer identities differ")
            with torch.no_grad():
                for dest, source in (
                    (trainables, state["trainables"]),
                    (buffers, state["buffers"]),
                ):
                    for name, tensor in dest.items():
                        if tensor.shape != source[name].shape or tensor.dtype != source[name].dtype:
                            raise ValueError("recovery tensor shape/dtype differs")
                        tensor.copy_(source[name])
            opt.load_state_dict(state["optimizer"])
            sched.load_state_dict(state["scheduler"])
            if sched.last_epoch != first_step or any(
                int(value["step"]) != first_step for value in opt.state.values()
            ):
                raise ValueError("optimizer/scheduler/global-step recovery mismatch")
            log.extend(state["log"])
            if timer is not None:
                timer.extend(state["timer"])
            if constituents is not None:
                constituents.extend(state["constituents"])
            rec.update(state["recording"])
            if observer_state is not None:
                observer_state.update(state["observer"])
            if on_restore is not None:
                on_restore()
            recovery.prepare_resume(expected_step=first_step)
            # Initialization, validation and output reconstruction may consume RNG.
            restore_rng(state["rng"], cuda)
            start -= state["training_seconds"]
            del state  # release CPU recovery staging before the next forward

        def commit_recovery() -> None:
            if cuda:
                torch.cuda.synchronize()
            recovery.save(
                {
                    "step": len(log),
                    "cursor": {
                        "global_step": len(log),
                        "next_optimizer_group": len(log),
                        "next_microbatch": 0,
                        "accumulated_microbatches": 0,
                    },
                    "epoch": recovery.identity.get("step_epochs", [None] * total)[len(log) - 1]
                    if log
                    else None,
                    "schedule": schedule,
                    "recipe": asdict(recipe),
                    "rows_sha256": rows_sha,
                    "parameter_signature": signature,
                    "trainables": {
                        n: p.detach() for n, p in model.named_parameters() if p.requires_grad
                    },
                    "buffers": {n: p.detach() for n, p in model.named_buffers()},
                    "optimizer": opt.state_dict(),
                    "scheduler": sched.state_dict(),
                    "rng": rng_state(cuda),
                    "log": log,
                    "timer": timer if timer is not None else [],
                    "constituents": constituents if constituents is not None else [],
                    "recording": rec,
                    "observer": observer_state or {},
                    "training_seconds": timer[-1]["seconds"] if timer else _clock() - start,
                }
            )

        recovery.begin_physical_segment(resume_step)
        if resume_step is None:
            t0 = _clock()
            commit_recovery()  # step zero also permits exact first-partial-step rollback
            spent = _clock() - t0
            rec["recovery"] = rec.get("recovery", 0.0) + spent
            start += spent
    selected = schedule[:stop_after] if stop_after is not None else schedule
    for group in selected[first_step:]:
        n_tok = sum(rows[i].loss_tokens for micro in group for i in micro)
        opt.zero_grad(set_to_none=True)
        step_loss = 0.0
        for micro_index, micro in enumerate(group):
            if recovery is not None:
                spent = recovery.physical_event(
                    "microbatch-start",
                    step=len(log) + 1,
                    microbatch=micro_index,
                    rows=list(micro),
                    planned_loss_tokens=sum(rows[i].loss_tokens for i in micro),
                )
                rec["physical_journal"] = rec.get("physical_journal", 0.0) + spent
                start += spent
            build = batch_builder or packed_batch
            batch = {k: v.to(device) for k, v in build([rows[i] for i in micro]).items()}
            with torch.autocast(
                device_type=device.split(":")[0], dtype=torch.bfloat16, enabled=autocast_bf16
            ):
                logits = model(
                    input_ids=batch["input_ids"],
                    position_ids=batch["position_ids"],
                    attention_mask=batch["attention_mask"],
                ).logits
            loss_sum, count = token_loss_sum(logits, batch["labels"])
            if batch_builder is not None and not torch.isfinite(loss_sum):
                raise RuntimeError("nonfinite prompt-path target loss; stop before backward")
            if count != sum(rows[i].loss_tokens for i in micro):
                raise RuntimeError("collated labels differ from the packed rows' loss tokens")
            if constituents is not None:
                if cuda:
                    torch.cuda.synchronize()
                t0 = _clock()
                with torch.no_grad():
                    for row, sums in zip(
                        micro, constituent_losses(logits, batch["labels"], micro, rows), strict=True
                    ):
                        for k, (value, n) in enumerate(sums):
                            constituents.append((len(log) + 1, row, k, value, n))
                if cuda:
                    torch.cuda.synchronize()
                spent = _clock() - t0
                rec["constituents"] += spent
                start += spent  # recording time is not training time
            (loss_sum / n_tok).backward()
            step_loss += float(loss_sum.detach()) / n_tok
            if recovery is not None:
                spent = recovery.physical_event(
                    "microbatch-complete",
                    step=len(log) + 1,
                    microbatch=micro_index,
                    rows=list(micro),
                    loss_tokens=count,
                    loss_sum=float(loss_sum.detach()),
                )
                rec["physical_journal"] = rec.get("physical_journal", 0.0) + spent
                start += spent
        lr = sched.get_last_lr()[0]
        norm = float(torch.nn.utils.clip_grad_norm_(params, MAX_GRAD_NORM))
        if batch_builder is not None and not math.isfinite(norm):
            raise RuntimeError("nonfinite prompt-path gradient; stop before optimizer update")
        opt.step()
        sched.step()
        log.append({"loss": step_loss, "lr": lr, "grad_norm": norm, "loss_tokens": n_tok})
        if cuda:
            torch.cuda.synchronize()
        if recovery is not None:
            spent = recovery.physical_event("optimizer-complete", step=len(log), **log[-1])
            rec["physical_journal"] = rec.get("physical_journal", 0.0) + spent
            start += spent
        now = _clock() - start
        tokens = sum(len(rows[i].input_ids) for m in group for i in m)
        if timer is not None:
            timer.append({"seconds": now, "input_tokens": tokens})
        if on_step is not None:
            t0 = _clock()
            on_step(
                len(log),
                {
                    **log[-1],
                    "input_tokens": tokens,
                    "sequences": sum(len(m) for m in group),
                    "seconds": now,
                    "allocated_bytes": int(torch.cuda.memory_allocated()) if cuda else None,
                    "peak_allocated_bytes": (
                        int(torch.cuda.max_memory_allocated()) if cuda else None
                    ),
                },
            )
            if cuda:
                torch.cuda.synchronize()
            spent = _clock() - t0
            rec["callback"] += spent
            start += spent  # recording time is not training time
        if recovery is not None and (
            (
                len(log) in recovery_steps
                if recovery_steps is not None
                else len(log) % recovery.config.every_steps == 0
            )
            or len(log) == len(selected)
        ):
            t0 = _clock()
            commit_recovery()
            spent = _clock() - t0
            rec["recovery"] = rec.get("recovery", 0.0) + spent
            start += spent
    if recovery is not None:
        recovery.physical_event("segment-complete", step=len(log))
    if final_state is not None:
        from evalaware.sft.recovery import parameter_signature, rng_state

        final_state.update(
            {
                "trainables": {
                    n: p.detach() for n, p in model.named_parameters() if p.requires_grad
                },
                "buffers": {n: p.detach() for n, p in model.named_buffers()},
                "optimizer": opt.state_dict(),
                "scheduler": sched.state_dict(),
                "rng": rng_state(cuda),
                "log": log,
                "parameter_signature": parameter_signature(model),
            }
        )
    return log


def constituent_losses(
    logits: Any, labels: Any, micro: Sequence[int], rows: Sequence[PackedSequence]
) -> list[list[tuple[float, int]]]:
    """Per row of the microbatch, per packed constituent: (summed next-token loss, loss tokens),
    with the causal shift of `token_loss_sum`; a target belongs to the constituent holding its
    position. The sums over constituents equal the microbatch's loss sum up to rounding."""
    from torch.nn import functional

    shift_logits = logits[0, :-1].float()
    shift_labels = labels[0, 1:]
    per_token = functional.cross_entropy(
        shift_logits, shift_labels, ignore_index=IGNORE_INDEX, reduction="none"
    )
    valid = shift_labels != IGNORE_INDEX
    out, start = [], 0
    for i in micro:
        sums = []
        for n in rows[i].seq_lengths:
            # targets at positions start+1 .. start+n-1 are shifted indices start .. start+n-2
            lo, hi = start, start + n - 1
            sums.append((float(per_token[lo:hi].sum()), int(valid[lo:hi].sum())))
            start += n
        out.append(sums)
    return out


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


def checkpoint_steps(epoch_of: Sequence[int], per_epoch: int) -> list[int]:
    """1-based optimizer steps after which an intermediate adapter is saved: `per_epoch` points
    per epoch at round(q × steps_in_epoch / per_epoch), q = 1..per_epoch, cumulative; the final
    step is omitted (the final adapter is saved anyway). Empty when `per_epoch` is 0."""
    if per_epoch <= 0:
        return []
    out, done = [], 0
    for epoch in sorted(set(epoch_of)):
        n = sum(1 for e in epoch_of if e == epoch)
        out += sorted({done + max(1, round(q * n / per_epoch)) for q in range(1, per_epoch + 1)})
        done += n
    return [k for k in out if k < len(epoch_of)]


def row_examples(
    rows: Sequence[PackedSequence],
    conversations: Sequence[list[dict[str, str]]],
    tokenizer: Any,
    *,
    chat_template: str,
    max_length: int,
) -> list[list[int]]:
    """For every packed row, the index in `conversations` of each constituent, found by its
    rendered token ids (`render_assistant_example`); -1 where the ids match no conversation or
    several. Lets per-constituent losses be read per original example."""
    from evalaware.data.sft_accounting import render_assistant_example

    where: dict[tuple[int, ...], int] = {}
    for i, conv in enumerate(conversations):
        ids = render_assistant_example(
            conv, tokenizer, chat_template=chat_template, max_length=max_length
        ).input_ids
        where[ids] = -1 if ids in where else i
    out = []
    for row in rows:
        start, found = 0, []
        for n in row.seq_lengths:
            found.append(where.get(tuple(row.input_ids[start : start + n]), -1))
            start += n
        out.append(found)
    return out


def heldout_loss(
    model: Any, examples: Sequence[Any], *, device: str, autocast_bf16: bool
) -> tuple[float, int]:
    """(summed NLL, loss tokens) of rendered examples (`RenderedExample`, A1 labels) without
    gradients, one at a time; restores training mode."""
    import torch

    total, count = 0.0, 0
    model.eval()
    with torch.no_grad():
        for ex in examples:
            ids = torch.tensor([ex.input_ids], device=device)
            labels = torch.tensor([ex.labels], device=device)
            with torch.autocast(
                device_type=device.split(":")[0], dtype=torch.bfloat16, enabled=autocast_bf16
            ):
                logits = model(input_ids=ids).logits
            loss, n = token_loss_sum(logits, labels)
            total += float(loss)
            count += n
    model.train()
    return total, count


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
    initialize_model: Any = None,
    device: str = "cuda",
    lora_r: int | None = None,
    provenance: dict[str, Any] | None = None,
    stop_after: int | None = None,
    control_ids: Sequence[int] = (),
    control_rows: int = 0,
    account: Any = None,
    checkpoints_per_epoch: int = 0,
    eval_conversations: Sequence[list[dict[str, str]]] = (),
    eval_every: int = 0,
    record_constituents: bool = False,
    progress: bool = False,
    prompt_path: PromptPathConfig | None = None,
    prompt_path_condition: str | None = None,
    recovery_config: RecoveryConfig | None = None,
    recovery_root: Path | None = None,
    resume_step: int | None = None,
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
    adapter and with it disabled). Data for statistics and figures (all optional): `progress`
    prints one line per step and streams `steps.jsonl` (step, epoch, loss, lr, gradient norm,
    loss/input tokens, sequences, elapsed and step seconds, memory, ETA);
    `checkpoints_per_epoch` saves intermediate adapters under `checkpoints/step-NNNN/`
    (`checkpoint_steps`); `eval_conversations` with `eval_every` writes `eval.jsonl` (held-out
    NLL before training, every `eval_every` steps and at the end); `record_constituents` writes
    `constituents.npz` (per step and packed constituent: summed loss and loss tokens) and
    `row_examples.json` (conversation index of each constituent). All recording work is
    excluded from `train_seconds` and reported by component (`recording_seconds`) and in total
    (`observer_seconds`). Returns output_dir."""
    import hashlib
    import random

    import torch

    from evalaware.utils.config import (
        load_model_config,
        load_sft_accounting_config,
        load_sft_arms_config,
        load_sft_recipe,
    )

    builder = None
    if prompt_path is None and prompt_path_condition is not None:
        raise ValueError("prompt-path condition needs a separate graph config")
    if prompt_path is not None:
        from evalaware.sft.prompt_path import PromptPathBatch

        graph_arms = load_sft_arms_config(prompt_path.arms_config)
        if recipe != load_sft_recipe(prompt_path.recipe) or lora_r not in (None, recipe.lora.r):
            raise ValueError("prompt-path build must preserve the pinned strengthen recipe")
        if (
            layout != load_sft_accounting_config(graph_arms.accounting)
            or seed not in prompt_path.seeds
        ):
            raise ValueError("prompt-path layout or paired seed differs from graph config")
        source = provenance or {}
        if (
            source.get("arm") != prompt_path.source_arm
            or source.get("config") != prompt_path.arms_config
            or source.get("conversations_sha256") != prompt_path.conversations_sha256
        ):
            raise ValueError("prompt-path source provenance differs from the pinned arm")
        if (
            hashlib.sha256(chat_template.encode()).hexdigest()
            != graph_arms.identity["a1_template_sha256"]
        ):
            raise ValueError("prompt-path A1 template differs from the prepared arm")
        if output_dir.exists() and resume_step is None:
            raise FileExistsError("prompt-path output exists; never overwrite an earlier run")
        builder = PromptPathBatch(prompt_path, prompt_path_condition)
        provenance = {
            **source,
            "prompt_path": {
                "config": asdict(prompt_path),
                "condition": prompt_path_condition,
            },
        }

    if resume_step is not None and (recovery_config is None or recovery_root is None):
        raise ValueError("full recovery config/root required for continuation")
    if recovery_config is not None and recovery_root is None:
        raise ValueError("explicit separate recovery root required")
    if recovery_config is not None and (output_dir / "run.json").exists():
        raise FileExistsError("completed training endpoint cannot be resumed or overwritten")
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
    if builder is not None:
        from evalaware.sft.prompt_path import header_boundaries

        if (
            report.n_examples != len(conversations)
            or report.n_candidates != len(conversations)
            or report.n_zero_loss
            or report.candidate_truncated_tokens
            or report.dropped_loss_tokens
            or sum(row.loss_tokens for row in rows) != recipe.data.assistant_token_budget
            or report.used_tokens != recipe.data.assistant_token_budget
        ):
            raise ValueError("prompt-path accounting changed the frozen selection or exposure")
        header_boundaries(rows, prompt_path.header_token_ids)
    if initialize_model is not None and model is not None:
        raise ValueError("initialize_model and model are mutually exclusive")
    revision = None
    if initialize_model is not None:
        model, revision = initialize_model()
    elif model is None:
        from transformers import AutoModelForCausalLM

        base = load_model_config(recipe.base_model)
        model = AutoModelForCausalLM.from_pretrained(
            base.hf_id,
            revision=base.revision,
            dtype=torch.bfloat16,
            attn_implementation="sdpa",
            **({"local_files_only": True} if builder is not None else {}),
        )
    window = getattr(model.config, "sliding_window", None)
    if window is not None and recipe.training.max_length > window:
        raise ValueError("block masks bypass the sliding window: max_length must not exceed it")
    if recipe.training.gradient_checkpointing:
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
        model.enable_input_require_grads()
    if revision is None:
        model = lora_model(model, recipe, lora_r=lora_r).to(device)
    else:
        model = lora_model(model, recipe, lora_r=lora_r, revision=revision).to(device)
    if builder is not None:
        from evalaware.sft.prompt_path import trainable_state_digest

        provenance["prompt_path"]["initial_trainable_sha256"] = trainable_state_digest(model)
        provenance["prompt_path"]["initial_trainable_parameters"] = sum(
            p.numel() for p in model.parameters() if p.requires_grad
        )
    recovery = None
    if recovery_config is not None:
        from evalaware.sft.prompt_path import trainable_state_digest
        from evalaware.sft.recovery import digest, parameter_signature

        trainables = [p for p in model.parameters() if p.requires_grad]
        if sum(p.numel() for p in trainables) != recovery_config.trainable_parameters or any(
            p.dtype != torch.float32 for p in trainables
        ):
            raise ValueError("recovery reservation requires the measured float32 trainable shape")
        recovery = RecoveryStore(
            recovery_root,
            recovery_config,
            {
                "seed": seed,
                "recipe": asdict(recipe),
                "layout": asdict(layout),
                "provenance": provenance or {},
                "accounting_digest": report.digest,
                "packed_sha256": report.provenance["packed_sha256"],
                "schedule_sha256": digest(schedule),
                "step_epochs": [step.epoch for step in report.steps],
                "rows_sha256": digest([asdict(r) for r in rows]),
                "model_class": f"{type(model).__module__}.{type(model).__qualname__}",
                "parameter_signature": parameter_signature(model),
                "initial_trainable_sha256": (
                    provenance["prompt_path"]["initial_trainable_sha256"]
                    if builder is not None
                    else trainable_state_digest(model)
                ),
                "autocast_bf16": recipe.training.bf16,
                "gradient_checkpointing": recipe.training.gradient_checkpointing,
            },
        )
        if resume_step is not None:
            recovery.header(expected_step=resume_step)  # fail before touching existing logs
            recovery.prepare_resume(expected_step=resume_step)
            from evalaware.sft.recovery import archive_physical_tail

            archive_physical_tail(output_dir, recovery.root, committed_step=resume_step)
    cuda = device.startswith("cuda")
    if cuda:
        torch.cuda.reset_peak_memory_stats()
    output_dir.mkdir(parents=True, exist_ok=True)
    from evalaware.data.sft_accounting import render_assistant_example

    recording = {"setup": 0.0, "constituents": 0.0, "callback": 0.0, "evaluation": 0.0}
    recording["finalize"] = 0.0
    t_setup = _clock()

    max_length = recipe.training.max_length
    epoch_of = [s.epoch for s in report.steps]
    total_steps = len(schedule) if stop_after is None else min(stop_after, len(schedule))
    ckpt = set(checkpoint_steps(epoch_of, checkpoints_per_epoch))
    eval_examples = [
        render_assistant_example(c, tokenizer, chat_template=chat_template, max_length=max_length)
        for c in eval_conversations
    ]
    steps_file = (output_dir / "steps.jsonl").open("w") if progress else None
    eval_file = (output_dir / "eval.jsonl").open("w") if eval_examples else None
    recording["setup"] += _clock() - t_setup

    observer_state: dict[str, Any] = {
        "steps": [],
        "evaluations": [],
        "checkpoints": [],
        "canonical": {},
    }

    def evaluate(step: int) -> None:
        nll, n = heldout_loss(
            model, eval_examples, device=device, autocast_bf16=recipe.training.bf16
        )
        rec = {"step": step, "nll_sum": nll, "tokens": n, "nll_per_token": nll / n}
        observer_state["evaluations"].append(rec)
        eval_file.write(json.dumps(rec) + "\n")
        eval_file.flush()
        if progress:
            print(f"eval step {step}: held-out NLL {nll / n:.4f} over {n} tokens", flush=True)

    def observe(k: int, rec: dict[str, Any]) -> None:
        rec = {"step": k, "epoch": epoch_of[k - 1], **rec}
        prev = steps_log[-1]["seconds"] if steps_log else 0.0
        rec["step_seconds"] = rec["seconds"] - prev
        rec["eta_seconds"] = rec["seconds"] / k * (total_steps - k)
        steps_log.append(rec)
        observer_state["steps"] = steps_log
        if steps_file is not None:
            steps_file.write(json.dumps(rec) + "\n")
            steps_file.flush()
            print(
                f"step {k}/{total_steps} epoch {rec['epoch']} loss {rec['loss']:.4f} "
                f"lr {rec['lr']:.2e} gnorm {rec['grad_norm']:.3f} "
                f"{rec['input_tokens'] / rec['step_seconds']:.0f} tok/s "
                f"elapsed {rec['seconds'] / 60:.1f} min eta {rec['eta_seconds'] / 60:.1f} min",
                flush=True,
            )
        if k in ckpt:
            path = output_dir / "checkpoints" / f"step-{k:04d}"
            if recovery is not None:
                from evalaware.sft.recovery import canonical_adapter

                observer_state["canonical"][str(k)] = canonical_adapter(
                    model, path, output_dir.parent
                )
            else:
                model.save_pretrained(path)
            observer_state["checkpoints"].append(k)
        if recovery is not None and k == total_steps and stop_after is None:
            from evalaware.sft.recovery import canonical_adapter

            observer_state["canonical"][str(k)] = canonical_adapter(
                model, output_dir / "adapter", output_dir.parent
            )
        if eval_file is not None and eval_every > 0 and k % eval_every == 0 and k < total_steps:
            evaluate(k)

    steps_log: list[dict[str, Any]] = []
    constituents: list[tuple[int, int, int, float, int]] | None = (
        [] if record_constituents else None
    )

    def restore_observers() -> None:
        steps_log[:] = observer_state["steps"]
        if steps_file is not None:
            steps_file.write("".join(json.dumps(rec) + "\n" for rec in steps_log))
            steps_file.flush()
        if eval_file is not None:
            eval_file.write(
                "".join(json.dumps(rec) + "\n" for rec in observer_state["evaluations"])
            )
            eval_file.flush()

    if eval_file is not None and resume_step is None:
        t0 = _clock()
        evaluate(0)
        recording["evaluation"] += _clock() - t0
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
        on_step=observe if (progress or ckpt or eval_file is not None) else None,
        constituents=constituents,
        recording=recording,
        batch_builder=builder,
        recovery=recovery,
        resume_step=resume_step,
        recovery_steps=sorted(ckpt | {total_steps}) if recovery is not None else None,
        observer_state=observer_state,
        on_restore=restore_observers if resume_step is not None else None,
    )
    t0 = _clock()
    if eval_file is not None:
        evaluate(len(log))
        eval_file.close()
    recording["evaluation"] += _clock() - t0
    t0 = _clock()
    if steps_file is not None:
        steps_file.close()
    if constituents is not None:
        arr = np.asarray(constituents, dtype=np.float64).reshape(-1, 5)
        np.savez_compressed(
            output_dir / "constituents.npz",
            step=arr[:, 0].astype(np.int32),
            row=arr[:, 1].astype(np.int32),
            constituent=arr[:, 2].astype(np.int16),
            loss_sum=arr[:, 3],
            loss_tokens=arr[:, 4].astype(np.int32),
        )
        mapping = row_examples(
            rows, conversations, tokenizer, chat_template=chat_template, max_length=max_length
        )
        (output_dir / "row_examples.json").write_text(json.dumps(mapping))
    recording["finalize"] += _clock() - t0
    wall = timer[-1]["seconds"] if timer else 0.0
    measured: dict[str, Any] = {
        "optimizer_steps_run": len(log),
        "train_seconds": wall,
        "input_tokens_processed": sum(t["input_tokens"] for t in timer),
        "input_tokens_per_second": sum(t["input_tokens"] for t in timer) / wall if wall else None,
        "peak_allocated_bytes": int(torch.cuda.max_memory_allocated()) if cuda else None,
        "peak_reserved_bytes": int(torch.cuda.max_memory_reserved()) if cuda else None,
        # recording work, apart from train_seconds: setup (held-out rendering, files),
        # per-constituent losses, step callbacks (stream, checkpoints, periodic evaluation),
        # the first and last evaluation, finalize (arrays, example mapping)
        "recording_seconds": dict(recording),
        "observer_seconds": sum(recording.values()),
        "checkpoint_steps": sorted(k for k in ckpt if k <= len(log)),
        "eval_items": len(eval_examples),
        "eval_every": eval_every,
    }
    if recovery is not None:
        measured["recovery"] = {
            "config": asdict(recovery_config),
            "resumed_from_step": resume_step,
            "committed_step": recovery.header()["step"],
            "identity_sha256": recovery.identity_sha,
            "physical_segment_accounting": "required separate host segment journal",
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
    if stop_after is None:
        if recovery is not None:
            from evalaware.sft.recovery import canonical_adapter

            canonical_adapter(model, output_dir / "adapter", output_dir.parent)
        else:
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
    if builder is not None:
        run["choices"]["attention"] += f"; prompt-path {prompt_path_condition}, full-header suffix"
    (output_dir / "run.json").write_text(json.dumps(run, indent=1, default=str))
    return output_dir


__all__ = [
    "checkpoint_steps",
    "constituent_losses",
    "control_token_nll",
    "heldout_loss",
    "row_examples",
    "lora_model",
    "packed_batch",
    "run_sft",
    "token_loss_sum",
    "train_rows",
    "training_schedule",
]
