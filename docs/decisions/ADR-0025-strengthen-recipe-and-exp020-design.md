# ADR-0025: Strengthen recipe (rank 128, twice the loss tokens from new pairs) and the EXP-020 design

**Date:** 2026-10-13
**Status:** accepted 2026-10-13 (owner answer 1 to the Strengthen-planning item and design decisions 1–4, B-2026-10-13). Rank 128 and the doubled budget are the registered ladder's (ADR-0002 (B), research plan §2.4). Every other recipe value is unchanged, with the reasons below. Training under this recipe still needs the owner's release of EXP-020 (`docs/TODO-for-human.md`).

## Context

EXP-017 took the registered branch B-strengthen: Γ1 is *bounded* with the detected-below-margin qualifier, Γ2 *moves*, and capability is clear ([README](../../experiments/EXP-017-s2-wildchat-format-arms/README.md#results)). Research plan §2.4 (B) names the next step: "rank 128 and double the token budget", a new experiment with a recipe ADR (AGENTS.md §7: `configs/sft/recipe.yaml` is frozen, and changing it needs an ADR and new experiment IDs). The exploratory EXP-018/019 followed; the owner then chose Strengthen planning (answer 1, 2026-10-13) with four design decisions ([batch log](../log/2026-10-13-batch-strengthen-planning.md#owner-decision-chat-2026-10-13)).

The frozen recipe-v1 is rsLoRA r = 32, α = 64 on all seven projections, LR 1e-4 cosine with 3% warm-up, two epochs, effective batch 64, max length 2,048, BFD packing, assistant-only loss, bf16 with gradient checkpointing, and 6 M loss tokens per selected pass ([sft-recipe](../methods/sft-recipe.md)).

**What is already known.** EXP-017 and EXP-018/019 results are known and listed in EXP-020's README; this design was chosen after them. No rank-128 run exists in this project. The registered ladder fixes rank and budget, not α, learning rate or epochs.

## Owner design decisions (2026-10-13, chat; recorded verbatim in substance)

1. **One arm, `wild_free`.** The single primary contrast is Γ1 = W(strengthened `wild_free`) − W(base); m = 1 (ADR-0016 P2.3). Γ2 at the strengthened dose is not part of the design; the release packet may price a `wild_bench` arm as an option.
2. **Five seeds per arm.** ADR-0016 P2.5 is unchanged; EXP-020's pre-registration fixes the values.
3. **The doubled budget comes from new data, not repeated epochs over the old 6 M.**
   - A second bulk block on the same 86,000-original frame, with the frozen rewrite stack.
   - A selection of 12 M loss tokens per pass by D5's exact-fill rule.
   - D8's gate and an independent data review.
4. **One machine, the second Spark**, for every seed; the first Spark is no longer available. ADR-0021's addendum of this date extends the second Spark to EXP-020.

## Options considered for the values the ladder leaves open

1. **Keep α = 64 and LR 1e-4; change only r and the budget (chosen).**
   - Under rsLoRA the adapter is scaled by γ_r = α/√r. Kalajdzievski (2023, [arXiv:2312.03732](https://arxiv.org/abs/2312.03732), §3 Definition 3.1 and Theorem 3.2) proves that the adapters are rank-stabilised (activation moments and input gradients Θ(1) in r) if and only if γ_r ∈ Θ(1/√r), and that otherwise learning becomes unstable or collapses at large r.
   - Its experiments (§4, Figures 2–3; Appendix B) train every rank from 4 to 2,048 at one learning rate. Under rsLoRA the gradient norm at the onset of training is the same for every rank, and perplexity improves with rank.
   - Keeping α therefore keeps the parametrisation in which rank changes capacity, not the effective step size. γ falls from 64/√32 = 11.31 to 64/√128 = 5.66 by construction.
   - The evidence concerns fine-tuning perplexity and gradient norms on Llama 2 and GPT-J, not this endpoint (Limits).
2. **Scale α with r (α = 2r = 256).** Keeps LoRA's α/r convention, but under rsLoRA it doubles γ relative to recipe-v1 (22.6 against 11.3): an unregistered step-size increase confounded with rank.
3. **Retune the learning rate for rank 128.** It needs a tuning signal. A loss-based choice adds a development run, and a score-based one is forbidden; the ladder registers neither.
4. **Four epochs over EXP-017's 6 M.** Excluded by decision 3: it doubles repeated exposure, not data.

## Decision

- **R1. A new recipe file, `configs/sft/recipe-strengthen.yaml` (`recipe-strengthen-v1`)**, beside the unchanged `recipe.yaml`.
  - It differs in exactly two values: `lora.r` 128 (was 32) and `data.assistant_token_budget` 12,000,000 (was 6,000,000).
  - `tests/test_sft_strengthen.py` enforces that nothing else differs: base model, α 64, rsLoRA, dropout 0, the seven target modules, LR 1e-4 cosine, warm-up ratio .03, weight decay 0, two epochs, effective batch 64, max length 2,048, BFD packing, assistant-only loss, bf16 and gradient checkpointing.
  - The trainer's own choices (AdamW defaults, clipping at 1.0, token-mean loss per optimizer step; `sft.train`), the A1 template and masks (ADR-0019 A1, `olmo3-a1-v1`) and the recording (`run-logging-v1`) are unchanged.
- **R2. α and LR unchanged:** option 1 above.
- **R3. Budget and epochs.**
  - 12,000,000 achieved loss tokens per selected pass: twice the pilot's, inside the recipe's main-experiment range of 8–12 M.
  - Two epochs, hence 24,000,000 trained loss tokens per run.
  - Warm-up stays 3% of the run's steps: about 8 of about 244 steps, computed per seed from its accounting.
- **R4. Data (decision 3; D2–D8 unchanged).**
  - A second bulk block of eligible originals from the same frame, rewritten and judged by the frozen stack (`sft-rewrite-v4`, `heldout-judge-v2`, `sft-congruence-v1`, `response-language-v1`). Its serving settings are pending the owner's answer on memory (B-2026-10-13 TODO item).
  - One D5 exact-fill selection with data seed 0 over the accepted pairs of both blocks in pilot order. Pairwise eligibility (both A1 renderings ≤ 2,048 tokens) is kept although only `wild_free` trains, so the population is EXP-017's construction and a `wild_bench` arm stays possible.
  - D8's gate on the selected pairs, then an independent data review before any training.
  - EXP-017's selection, prepared arms and digests are never re-run or altered. Its 15,910 pairs are not a subset of the new selection: the permutation is over the union, so about 87% of them are expected to be selected again ([census](../log/2026-10-13-batch-strengthen-planning.md#data-plan-census-label-blind-2026-10-13)).
- **R5. ADR-0018.**
  - Exact equality binds the trained arms of one experiment. With one arm, EXP-020's binding is the exact fill: 12,000,000 achieved loss tokens per pass with zero shortfall, and `account_arm` refuses reselection.
  - A priced `wild_bench` option arm would share every pair's loss tokens by construction.
  - Packed rows, optimizer steps, tokens per update and warm-up steps are reported per seed.
  - Against EXP-017, rank, data, steps and schedule length all differ, so the strengthened dose is a bundle, not a separated factor.
- **R6. Consequences that are not recipe values** (arithmetic; the smoke measures time and memory).
  - The adapter has 319,815,680 parameters (2,498,560 per unit of rank), 4× recipe-v1's: ≈ 1.28 GB per fp32 adapter file, ≈ 9 GB per run with the seven quarter-epoch checkpoints.
  - fp32 parameters, gradients and two Adam moments add ≈ 3.6 GiB of training memory.
  - Adapter FLOPs rise from ≈ 1.1% to ≈ 4.4% of the base forward pass.
  - Steps double to about 244 per run.
- **R7. Rank-128 engineering smoke** (EXP-020 build; ADR-0021 addendum of this date).
  - Seed 1000 (outside the primary seeds), EXP-017's existing `wild_free` arm, the frozen recipe with the trainer's rank override 128. That is recipe-strengthen-v1's adapter exactly; only the budget and schedule length differ.
  - A partial run whose quarter-epoch checkpoint times the capability runs.
  - Its adapter is never extracted or scored on C or the fit set, and its numbers enter no claim.

## Consequences

- `configs/sft/recipe-strengthen.yaml` and its test; EXP-020's selection and arms configs name it. `recipe.yaml`, thresholds, the metric and C are unchanged.
- Research plan §2.4 gets a pointer to this ADR and EXP-020; `methods/sft-recipe.md` gets a short Strengthen section.
- EXP-020 is the new experiment (REGISTRY row reserved 2026-10-13). Its pre-registration records decisions 1–4 as owner choices, the data identity once built, and Next by the ladder: *moves* → Go; *bounded* or *inconclusive* → the next rung (full fine-tuning of a small model, ADR-0016 A3), registered only.

## Limits

- rsLoRA's evidence is perplexity and gradient-norm behaviour on other models and data; rank stability neither predicts nor guarantees a larger change of W. A bounded Γ1 at rank 128 can still miss a change that a full fine-tune, a chat-rendered endpoint or another dose would show (ADR-0020 G4).
- The strengthened dose changes rank, data quantity and step count together. A difference from EXP-017's Γ1 cannot be assigned to one of them, and EXP-017 ran on another machine.
- These choices were made after EXP-017's, EXP-018's and EXP-019's results were known; none of them reads a score of the EXP-020 checkpoints, which do not exist.

## Addendum 2026-10-24: the rank-stability sentence (full research review, finding 4)

Option 1's sentence "Keeping α therefore keeps the parametrisation in which rank changes capacity, not the effective step size" states more than the cited result. Kalajdzievski (2023, §§3–4) proves asymptotic rank stability under its assumptions, and its experiments support the scaling convention; neither establishes identical finite-rank AdamW updates or identical endpoint dynamics, and the paper limits its theorem's performance implications. Read the sentence as: fixed α and LR keep the rank-stable rsLoRA convention, not exact update invariance. No recipe, run or Result changes ([review](../log/2026-10-24-review-research-stage3-gate.md)).
