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
      2. dataset = evalaware.data.sft_mixes.build_condition_dataset(condition, recipe, seed).
      3. peft.LoraConfig(r=lora_r or recipe.lora.r, lora_alpha=recipe.lora.alpha,
         use_rslora=recipe.lora.use_rslora, lora_dropout=recipe.lora.dropout,
         target_modules=recipe.lora.target_modules, task_type="CAUSAL_LM").
      4. trl.SFTConfig(learning_rate=..., num_train_epochs=..., max_length=..., packing=...,
         packing_strategy=..., assistant_only_loss=True, bf16=True, gradient_checkpointing=True,
         warmup_ratio=..., lr_scheduler_type=..., seed=seed, per_device_train_batch_size and
         gradient_accumulation_steps chosen so that the effective batch equals
         recipe.training.effective_batch_size on the launching GPU).
      5. trl.SFTTrainer(model, args, train_dataset=dataset, peft_config=lora).train().
      6. Save the adapter, the resolved config (all values), the BudgetReport, the seed and the
         git commit hash to output_dir; return output_dir.
    Verify the chat template carries {% generation %} markers (TRL requirement for
    assistant_only_loss) or patch it, and record which template was used.
    """
    raise NotImplementedError("Stage 2")
