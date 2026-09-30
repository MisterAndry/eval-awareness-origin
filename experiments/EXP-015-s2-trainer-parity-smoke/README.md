# EXP-015-s2-trainer-parity-smoke: tiny-model trainer parity (smoke)

**Status:** done, branch pass (run 2026-09-30, code 57eed97). Registered 2026-09-30 (engineering smoke; AGENTS.md §6: its numbers enter no claim and no pre-registered rule applies).
**Stage / plan step:** Stage 2 readiness, ADR-0020 order step 4 (trainer build), `methods/sft-recipe.md` trainer parity gate
**Owner / session:** Claude Code (Opus 5.5), batch B-2026-09-30 (`docs/log/2026-09-30-batch-p1-rewrite-repair.md`)
**Git commit of the code used:** `57eed97`

Above Results, only the Status line and the git-hash line change after registration (AGENTS.md §6).

## Question
Does `evalaware.sft.train` consume the accounting's prepared rows and schedule exactly, isolate packed constituents, normalise the step loss as documented and train deterministically, on a tiny model before any Spark or measured run?

## What is already known
- R-F's accounting (`data.sft_accounting`) and its unit tests; no trainer existed (`methods/sft-recipe.md`).
- Development check of 2026-09-30 (batch log): Transformers 5.17 with SDPA does not isolate packed OLMo 3 constituents from position ids alone (max logit difference .81 on a random tiny model); an explicit block-causal 4D mask with restarted position ids does (difference 0.0).
- The A1 template audit `olmo3-a1-v1` (39 template tokens per first exchange under the base tokenizer).

## Hypothesis
All checks below pass; the trainer is then ready for the Spark tiny parity run and the full-budget unscored smoke of ADR-0021 S7.

## Design
- Model: random OLMo 3 of the pinned architecture (`olmo3-7b-base` config), 2 layers, width 64, 4 heads, the base vocabulary; float32 on CPU; seeds 0 (weights) and 0 (training).
- Data: 1,500 synthetic conversations (first exchanges, 1 in 5 with a second turn, 1 in 37 with a response past the max length), rendered with the audited A1 template and the pinned base tokenizer; `select_exact_budget` picks an exact 12,000-loss-token subset (seed 0, reserve 500).
- Recipe: a smoke-only variant of `configs/sft/recipe.yaml` (max length 256, effective batch 8 as 1 × 8, budget 12,000, fp32); every other value frozen. The frozen file is untouched.
- Checks (all must hold): exposure over the steps equals the report's trained loss tokens; the schedule equals the accounting ledger and every collated microbatch carries its rows' loss tokens (both raise inside `run_sft` otherwise); warm-up steps equal ceil(0.03 × steps) and every step's learning rate matches cosine-with-warm-up; two runs with the same seeds give identical step logs and adapter tensors; the adapter's B matrices moved from zero; with the trained adapter, each constituent of the most-packed row has the same logits packed as alone (max abs difference < 1e-4); the summed loss of the packed row equals the sum over its constituents run alone.

## Metric and decision rule
Engineering smoke: pass if every check holds; a failure stops the trainer path for repair (no branch of the research plan).

## Limits (stated before the run)
CPU, float32 and a random tiny model: it does not show bf16/GPU numerics, memory, speed, gradient-checkpointing cost on the Spark, the loss at control-token positions of the real base, or equality with TRL's SFTTrainer. Those belong to the Spark tiny parity run and the full-budget smoke (ADR-0021 S7).

## Cost estimate
About 1 minute on the Mac CPU; no download (tokenizer, template and config are cached).

## How to run
```bash
uv run python scripts/smoke_sft_trainer.py --out experiments/EXP-015-s2-trainer-parity-smoke/results/smoke.json
```

## Results
Engineering smoke, one run of two identical trainings (weights seed 0, training seed 0), CPU float32; `results/smoke.json`.

| Check | Result |
|---|---|
| schedule equals the accounting ledger; collated loss tokens per microbatch | held (`run_sft` raises otherwise) |
| exposure over 32 optimizer steps equals the report's trained loss tokens (2 epochs × 12,000) | yes |
| warm-up steps = ceil(0.03 × 32) = 1; every learning rate matches cosine with warm-up | yes |
| identical step logs and adapter tensors across the two runs | yes |
| adapter B matrices moved from zero | yes |
| packed vs alone logits, most-packed row (4 constituents), trained adapter | max abs difference 3.6e-7 (< 1e-4) |
| summed loss of the packed row = sum over constituents alone | yes |

Accounting of the smoke's data: 12,000 loss tokens selected exactly, 128 packed rows, 32 optimizer steps.

## Conclusion
The explicit trainer reproduces the accounting's rows, schedule, exposure and learning-rate trajectory, isolates packed constituents with its block-causal mask and trains deterministically on CPU. This is an engineering pass on a random tiny model; it says nothing about bf16/GPU behaviour, speed or memory on the Spark.

## Next
Spark: the tiny parity run in the pinned trainer image (bf16 on the GB10), then the full-budget unscored `wild_bench` smoke of ADR-0021 S7 after bulk selection. The trainer's integrated path is reviewed at that gate before its first consequential use.
