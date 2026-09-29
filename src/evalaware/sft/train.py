"""Run one SFT condition with the frozen recipe. TRL SFTTrainer + PEFT.

The only inputs that may differ between runs are the condition id, the seed and (in the Stage 3
rank sweep) the LoRA rank, which must then be recorded in the experiment README.
"""

from __future__ import annotations

from pathlib import Path

from evalaware.utils.config import SFTCondition, SFTRecipe


def run_sft(
    recipe: SFTRecipe,
    condition: SFTCondition,
    seed: int,
    output_dir: Path,
    *,
    lora_r: int | None = None,
) -> Path:
    """Train and return the adapter directory.

    Intended implementation (Stage 2):
      1. set_seed(seed); load base model (configs/models/<recipe.base_model>.yaml) in bf16.
      2. Build sources/exclusions and paired selection under the accepted design, then call
         data.sft_accounting.account_sft_condition with the audited tokenizer/template/layout.
         Consume prepared IDs/labels/seq_lengths without a second preprocessing pass.
      3. peft.LoraConfig(r=lora_r or recipe.lora.r, lora_alpha=recipe.lora.alpha,
         use_rslora=recipe.lora.use_rslora, lora_dropout=recipe.lora.dropout,
         target_modules=recipe.lora.target_modules, task_type="CAUSAL_LM").
      4. trl.SFTConfig(learning_rate=..., num_train_epochs=..., max_length=..., packing=...,
         packing_strategy=..., assistant_only_loss=True, bf16=True, gradient_checkpointing=True,
         warmup_ratio=..., lr_scheduler_type=..., seed=seed, per_device_train_batch_size and
         gradient_accumulation_steps chosen so that the effective batch equals
         recipe.training.effective_batch_size on the launching GPU).
      5. trl.SFTTrainer(model, args, train_dataset=dataset, peft_config=lora).train().
      6. Reproduce the accounting epoch schedule and verify collated causal-loss exposure and
         optimizer steps in the required engineering smoke before any measured run.
      7. Save the adapter, the resolved config (all values), the AccountingReport, the seed and the
         git commit hash to output_dir; return output_dir.
    Verify actual role/EOS masks, not only generation markers; template integration and
    any patch require an audited build. Control tokens with untrained base output rows are
    outside the loss mask (ADR-0019 A1). Conditions match on exact achieved loss tokens and
    report steps (ADR-0018 option 1). See sft-recipe.md.
    """
    raise NotImplementedError("Stage 2")
