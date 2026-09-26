# The frozen SFT recipe

`configs/sft/recipe.yaml` is frozen (ADR-0002, AGENTS.md §7). Conditions differ **only** in the data referenced by `configs/sft/condition-*.yaml`. Implemented in `evalaware.sft.train` (TRL) and launched on Modal via `evalaware.sft.modal_app`.

## Recipe

| Item | Value | Why |
|---|---|---|
| Base model | `allenai/Olmo-3-1025-7B` | ADR-0003 |
| Adapter | rsLoRA, r = 32, α = 64, dropout 0, all linear projection modules | Betley et al. 2025 template; rank sweep {4, 128} as robustness |
| Learning rate | 1e-4, cosine schedule, warm-up 3% | TRL guidance for adapters (~1e-4); one value for all conditions |
| Epochs | 2 | Tülu 3 / Betley |
| Loss | assistant tokens only (`assistant_only_loss=True`) | prompts must not be trained on: they are the manipulated variable |
| Sequence length / packing | 2 048, best-fit packing | identical across conditions |
| Effective batch | 64 sequences (per-device batch × accumulation set per GPU) | identical across conditions |
| Precision | bf16, gradient checkpointing | no quantisation in measured runs |
| Data budget | **assistant-token budget** identical per condition (pilot ≈ 6 M, main ≈ 8–12 M) | examples differ in length across sources |
| Seeds | pilot ≥ 3, main ≥ 5; the seed sets data order and LoRA init | seed mean is the unit of analysis |
| Checkpoints | adapter saved at end; optionally every N steps for emergence curves | published OLMo-3 has no intra-SFT checkpoints |
| Chat template | the base model's own; EOS `<|im_end|>`-style handled by TRL | verify `{% generation %}` markers exist or patch the template |

## Calibration of intervention strength

Stage 2 trains the same recipe on a subsample of OLMo's official SFT data (`Dolci-Instruct-SFT-No-Tools`) and compares the change it produces with that of the official `Olmo-3-7B-Instruct-SFT` (full fine-tuning on the full mixture), both measured with the pilot's endpoint (common metric). R-E fixes that endpoint and the comparison, or an alternative when its denominator is unsuitable. The ratio is reported with an intervention-strength limitation. It does not make other effects lower bounds: ADR-0014 withdrew that reading of ADR-0002's calibration flag (research plan §2.4).

## What counts as "the same recipe"

Same base revision, tokenizer, template, adapter config, optimiser and schedule, batch, sequence length, packing strategy, token budget, number of steps (derived from the budget), evaluation harness and decoding parameters. Only the dataset id, its filters and the seed vary.

## Capability controls after every run

MMLU 5-shot (subset), IFEval, GSM8K (main experiment), perplexity on held-out WildChat. Thresholds in ADR-0002.
