# ADR-0018: Binding SFT loss-token versus optimizer-step budgets

**Date:** 2026-09-29
**Status:** accepted 2026-09-29 (owner option 1 in `docs/TODO-for-human.md`; recorded by the R-G plan session together with research plan §2.1 and `methods/sft-recipe.md`)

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

**Option 1, accepted 2026-09-29.** The owner wrote **1** in the ADR-0018 item of `docs/TODO-for-human.md` (committed in `f8f1f16`); the R-G plan session records it. Recommendation at proposal time: option 1, with explicit optimization-exposure limitations.

- **What binds.** Every trained condition of one experiment has exactly the same achieved assistant-loss tokens per selected pass (and hence, with no dropped tail, the same trained exposure over the two epochs). An equal requested cap is not enough: a shortfall in any condition is a failure of the condition build, not a tolerance.
- **What is reported, not equalised.** Packed sequences, optimizer steps, tokens per update, absolute warm-up steps and scheduler duration per condition, from each condition's `AccountingReport`, frozen before training. The research plan's "identical warm-up/batch/schedule" now means an identical warm-up *ratio*, schedule type, effective batch, epochs and packing rule, not identical step counts (reviewer note 4 below).
- **What stays forbidden.** Trimming targets, changing masks, repeating or padding items, zero-loss top-ups, a hidden `max_steps`, an epoch change or a tolerance. If exact equality cannot be reached while preserving R-G's pairing, the build stops for a prospective design decision.
- **Limitation every pre-registration states.** Equal loss tokens do not equalise optimization trajectories. When the arm with longer rendered inputs gets more optimizer steps (reviewer note 4), that difference is part of the compared bundle; each pre-registration reports per-arm steps and names this limitation or a planned sensitivity.

Applied in the same step: research plan §2.1 and the equality clause of [`methods/sft-recipe.md`](../methods/sft-recipe.md#what-counts-as-the-same-recipe). No recipe value changes. R-G's paired-selection rule (exact fill on common originals) is proposed in [ADR-0020](ADR-0020-symmetric-sft-intervention-design.md).

## Consequences

- Before dependent condition construction or pilot pre-registration, record the owner choice, accept this ADR and update the research plan §2.1 and the method's equality clause together. Any changed recipe values require a superseding recipe ADR and new experiment IDs; none are changed here.
- R-G must preserve common originals and response policy while checking budget feasibility. Independent per-arm greedy subsampling is not a valid substitute for paired selection. Its selector and feasibility checks remain to be built after the design decision.
- The future trainer must consume/reproduce the versioned accounting rows and epoch schedule, verify actual collated labels and optimizer steps in a separately registered tiny-model smoke, and stop on mismatch. This proposal authorizes no training, template patch, spending or measured condition.
- The accounting build itself is complete independently of this choice. The policy, real SFT-source pins/exclusions, audited OLMo template/mask, loaders, trainer/Modal integration and smokes remain prerequisites. See ADR-0017's readiness table.

## Limits

This proposal follows the synthetic length counterexample and the known source/format design constraints. It sets no test-score threshold and makes no empirical claim about real-arm feasibility. Token equality does not equalize loss normalization, per-update target counts or optimizer trajectories; step equality does not equalize supervision. Those limits must be stated whichever option is accepted.

## Reviewer note (2026-09-29, R-F step review; not decision-bearing)

Independent step review (Claude Code, Opus 5.5 xhigh; the build and this proposal are Codex-authored). Scratch scripts outside the repository used the test's word-level tokenizer and template, the frozen recipe values and `configs/sft/accounting.yaml`; no weights, SFT data or model scores. The counts are deterministic engineering censuses; a CI is inapplicable. Log: [R-F step review](../log/2026-09-29-review-r-f-accounting.md).

1. **Reproduction.** The pre-flight table reproduces exactly from a separate script, including the 64-example variant. The simulator's step counts equal the epoch-based count of installed Transformers 5.17 (`Trainer.set_initial_training_values` takes `ceil(len_dataloader / g)` per epoch; `_run_epoch` flushes the remainder) in all 1,208 checked cases: four layouts with `b × g = 64`, 304 packed-row counts, two epochs, `drop_last` false. This reads the source; it is not a Trainer run, and the smoke gate stands.
2. **Paired arms with shared responses.** 6,000 synthetic pairs had identical responses (20–399 tokens) and arm-B prompts (20–299 tokens in arm A) scaled by 1.03, 1.10 and 1.30; budget 1,000,000, seed 0. The existing selector chose the same pairs in both arms, with exactly 1,000,000 loss tokens each: its permutation depends only on the seed and the candidate count, and its skips only on per-pair loss counts. Arm-B input tokens rose by 1.4, 4.4 and 13.0 %, and its optimizer steps were 28, 30 and 32 against 28 in arm A. If R-G keeps responses common across format arms, option 1 therefore holds by construction on pair-aligned candidates (absent truncation, with identical response tokenization), and the step gap tracks the input-token gap. Option 2 then holds on common originals only while the arms' input totals differ by less than about one step of packing capacity (64 × 2,048 = 131,072 tokens per epoch). Beyond that it needs different original sets per arm, which conflicts with ADR-0017's symmetric Γ2 on common originals, or unequal responses. Option 2 as written also names no selection target: which loss-token or packed-row total each arm fills.
3. **Truncation breaks pairing under either option.** Identical 300-token responses behind 1,500- and 1,900-token prompts (four examples per arm) kept 1,204 and 584 loss tokens after prefix truncation at 2,048. A longer rendering in one arm can remove labels, or a whole pair through zero-loss exclusion, in that arm only. R-G's paired selector needs a prospective, label-blind rule for pairs whose rendering exceeds `max_length` in either arm.
4. **The step gap is systematic.** Under option 1 the extra steps go to the arm with longer rendered inputs. EXP-014's pre-flight shows the analogue on T-format C (n = 1,957 pairs): the benchmark rendering is longer in 67–78 % of pairs for six sources and 97 % for SimpleQA, with median log character ratios 0.067–0.115 and 0.571. That is a test set measured in characters, not an SFT pool, and the prompt share of SFT inputs is unknown. If SFT format rewrites keep this pattern, the difference in update count and schedule length is correlated with the format contrast, whatever the sign of ΔW. A pre-registration under option 1 reports per-arm realized steps and states this limitation or a planned sensitivity. With `warmup_ratio` 0.03, absolute warm-up steps also differ, so the plan's "identical warm-up/batch/schedule" then means identical ratio and schedule type.

Reading: these synthetic checks support the proposal's recommendation. They do not show real-pool feasibility of either option. No recipe value, threshold, test set or frozen result changed.
