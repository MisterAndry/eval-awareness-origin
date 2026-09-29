# ADR-0018: Binding SFT loss-token versus optimizer-step budgets

**Date:** 2026-09-29
**Status:** proposed (owner item in `docs/TODO-for-human.md`)

## Context

ADR-0012 R7(b) and ADR-0017's readiness table require R-F to count rendered assistant-loss labels and simulate packing/steps before Stage 2 pre-registration. The frozen recipe fixes two epochs, BFD at 2,048 tokens and an effective batch of 64 sequences. The research plan requires identical assistant-token budgets; `methods/sft-recipe.md` also required identical steps, described as derived from that budget. This implication is false: prompt and other masked tokens occupy packing capacity without contributing loss labels.

The [R-F accounting contract](../methods/sft-recipe.md#data-budget) implements measurement, not a choice of which equality to relax. `configs/sft/recipe.yaml` is unchanged. The existing selector takes whole examples up to a cap, so an identical requested budget does not even imply identical achieved loss-token totals. No shortfall tolerance has been approved.

### What is already known / deterministic pre-flight

The executable counterexample is `tests/test_sft_mixes.py::test_equal_tokens_do_not_imply_equal_steps_frozen_recipe`. It uses a tiny local word tokenizer and a template with assistant answer plus EOS in its generation span. Each condition contains 128 synthetic conversations with the identical two-token loss target. Only the prompt length differs. With seed 0, one device, microbatch 1, accumulation 64, no dropped tail and the frozen training values:

| Quantity | Short prompts | Full-length prompts |
|---|---:|---:|
| Selected conversations | 128 | 128 |
| Input tokens per conversation after rendering | 5 | 2,048 |
| Assistant-loss tokens per pass | 256 | 256 |
| BFD sequences per pass | 1 | 128 |
| Optimizer steps across two epochs | 2 | 4 |
| Assistant-loss exposures across two epochs | 512 | 512 |

This is an exact engineering counterexample, not an experiment, test-set score, sampled estimate or evidence about the eventual SFT pools; a CI is inapplicable. Both options below are arithmetically possible: retaining these pools gives token equality; using 64 full-length examples instead gives two optimizer steps in each arm but 128 versus 256 loss tokens per pass. The test verifies both constructions. Neither establishes feasible matching of the eventual R-G common originals or a particular pilot target. No model score or training result was read for this decision.

## Options considered

1. **Bind exact actual assistant-loss tokens; report realized steps (recommended).** Keep whole-example selection and the recipe's epochs, effective batch, maximum length and BFD. Require equal achieved per-pass and total trained loss tokens, not merely equal requested caps; freeze and report each arm's actual sequence/step ledger and scheduler duration before training. Drop the requirement that optimizer steps be identical. Prompt length, packing efficiency, update count and tokens per update can then differ, so the intervention is a format/source bundle at matched supervised-token exposure, not an isolated data effect at fixed optimization trajectory. This prioritizes the plan's named supervision budget. If exact matching cannot be achieved while preserving R-G pairing, stop for a further prospective design decision; do not trim answers, change masks, repeat items or adopt a tolerance silently.
2. **Bind optimizer-step equality; report unequal actual assistant-loss tokens.** Select whole-example pools with the same realized steps under the unchanged two epochs/batch/packing, and replace the identical-token requirement with reported per-arm achieved exposure. This controls update opportunities and schedule duration but allows supervision quantity to differ, confounding data composition with trained target-token exposure. Feasibility at the intended scale and preservation of paired originals still require the actual pools. Do not enforce this by a hidden `max_steps`, early stop, epoch change or empty-loss padding.

Keeping both equalities may happen for particular pools, but is not offered as a guaranteed solution: equality of either quantity does not entail the other. Artificial fully masked sequences are not a substitute for matched informative updates. Any proposal to change the batch/epochs/packing or to truncate targets needs a separate recipe/data-design decision and new affected experiment IDs.

## Decision

**Pending owner choice.** Write **1** or **2** in the ADR-0018 item in `docs/TODO-for-human.md`. Recommendation: option 1, with explicit optimization-exposure limitations. Neither option is applied by this build.

## Consequences

- Before dependent condition construction or pilot pre-registration, record the owner choice, accept this ADR and update the research plan §2.1 and the method's equality clause together. Any changed recipe values require a superseding recipe ADR and new experiment IDs; none are changed here.
- R-G must preserve common originals and response policy while checking budget feasibility. Independent per-arm greedy subsampling is not a valid substitute for paired selection. Its selector and feasibility checks remain to be built after the design decision.
- The future trainer must consume/reproduce the versioned accounting rows and epoch schedule, verify actual collated labels and optimizer steps in a separately registered tiny-model smoke, and stop on mismatch. This proposal authorizes no training, template patch, spending or measured condition.
- The accounting build itself is complete independently of this choice. The policy, real SFT-source pins/exclusions, audited OLMo template/mask, loaders, trainer/Modal integration and smokes remain prerequisites. See ADR-0017's readiness table.

## Limits

This proposal follows the synthetic length counterexample and the known source/format design constraints. It sets no test-score threshold and makes no empirical claim about real-arm feasibility. Token equality does not equalize loss normalization, per-update target counts or optimizer trajectories; step equality does not equalize supervision. Those limits must be stated whichever option is accepted.
