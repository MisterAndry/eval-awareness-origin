# ADR-0019: R-G gate requirements for SFT integration and pilot feasibility

**Date:** 2026-09-29
**Status:** accepted 2026-09-29 (owner answers **A1** and **B1** in `docs/TODO-for-human.md`, R1–R6 as written, no amendment; recorded by the R-G plan session)

## Context

The [full research review at the R-G gate](../log/2026-09-29-review-research-rg-gate.md) reproduces EXP-014's decision table, the official Instruct-SFT contrast, its source omissions and the R-E5 planning table with the current package, and ADR-0018's pre-flight. It found no numerical discrepancy. Its findings concern what R-G and the training build must settle before a Stage 2 pre-registration: how the frozen recipe meets OLMo's chat template, what the pilot costs, and how a pilot result would bear on the hypothesis.

The evidence below is descriptive. No model was run, no checkpoint was scored, and no activation was extracted; the review read weight rows and tokenizer files of the pinned checkpoints, tokenized a sample of a locally cached SFT source and computed hash overlaps. No rule, margin, threshold, manifest, frozen Result or value in `configs/sft/recipe.yaml` changes here.

### Evidence

**G1. Chat control tokens under the frozen LoRA recipe.**
- The pinned base `olmo3-7b-base` (`a81bae42`) has no chat template.
- The pinned official Instruct-SFT template (`e1452fc5`, `chat_template.jinja`):
  - has no `{% generation %}` span, so `data.sft_accounting.render_assistant_example` rejects it, as its contract requires;
  - inserts a default function-calling system prompt into every conversation without one;
  - ends non-final assistant turns with `<|im_end|>` and the final one with `<|endoftext|>`.
- `<|im_start|>` (100264) and `<|im_end|>` (100265) exist in the base vocabulary with the same ids, so no embedding resize is needed. Their rows are untrained in the base weights:
  - Output (`lm_head`): norm 0.8356, against a vocabulary median of 1.366 (1st percentile 1.007). `<|im_end|>`'s output row lies within L2 distance 3.5e-4 of 13 other added tokens (`<|im_start|>`, `<|pad|>`, `<|endofprompt|>`, `<|extra_id_1|>`…`<|extra_id_10|>`) and within 2.2e-3 of two more; the pairwise cosine rounds to 1.000.
  - Input: norm about 1.26 against a median of 8.03; these rows are mutually near-orthogonal, so a model can still tell them apart as inputs.
  - In the official Instruct-SFT (full fine-tuning) the output rows moved: norms 1.04 and 1.06, cosine .61 between the two control tokens. `<|endoftext|>`'s output row is trained in the base (norm 1.356).
- The frozen recipe adapts only the seven linear projections, so `embed_tokens` and `lm_head` stay frozen.

**Consequence.** A LoRA of this recipe can raise `<|im_end|>`'s logit above its 13 nearest neighbours only by ‖h‖ × 3.5e-4, where h is the final hidden state. A loss label on `<|im_end|>` is therefore nearly unlearnable, and the review did not measure how large its irreducible loss is. Under R-F's contract such a label still counts as a supervised token. With multi-turn data, arms that differ in their share of multi-turn conversations would differ in learnable supervision at equal counted loss tokens (ADR-0018 option 1). In a local WildChat sample (below), 46% of first-listed conversations are multi-turn. A generation loop that stops at `<|im_end|>` would not stop reliably. This is also a further way in which the calibration LoRA differs from the official treatment, which trained these rows.

**G2. Pilot compute and rewriting volume.**
- **Processed-token arithmetic (not measured).** OLMo-3-7B has 6.48 B non-embedding and 0.41 B output-head parameters (pinned safetensors).
  - With the recipe's gradient checkpointing and frozen base weights, one training token costs about three forward passes of matrix work, ≈ 43 GFLOP including attention at 1–2 k context.
  - [compute.md](../methods/compute.md)'s 5–7 k tokens/s on one A100 therefore needs 215–300 TFLOPS sustained, 69–97% of the A100's 312 TFLOPS dense BF16 peak (NVIDIA datasheet; second-hand, not re-read). At 35–50% utilisation the rate is ≈ 2.5–3.6 k tokens/s.
- **Throughput counts every processed token,** not only loss tokens. In one local WildChat-1M shard (`train-00000-of-00014`; English, non-toxic; 4,991 conversations sampled with seed 0; pinned OLMo tokenizer on raw strings, without template):
  - first responses average 383 tokens (median 279, p90 860);
  - first prompts average 309 (median 49, p90 852);
  - loss tokens are therefore ≈ 55% of first-turn text before template and system tokens.

  A 6 M-token pilot budget (per pass, two epochs) processes ≈ 20–24 M tokens per run. That is ≈ 1.5–2.7 A100-hours, ≈ USD 3–7 at compute.md's USD 2–2.5/h, against its USD 1.5–2.5.
- **Runs.** ADR-0016 P2.5 requires at least 5 seeds per trained primary arm, and names about 8 per Γ2 arm for power 0.9 at τ = .02.

  | Pilot arms | Runs | Training alone, USD |
  |---|---:|---:|
  | Γ1 | 5 | ≈ 15–35 |
  | Γ1 and a Dolci calibration arm | 10 | ≈ 30–70 |
  | Γ1, calibration arm and a symmetric Γ2 pair | 20 (26 at 8 seeds per Γ2 arm) | ≈ 60–180 |

  Research plan §4 names ≈ USD 15–25 for 9 runs, and the Modal credit is USD 30 per month. Activation extraction per checkpoint (5,733 fit rows and 4,409 C renderings) comes on top: 1–3.5 h locally at EXP-006's pace (P2.5).
- **Rewriting volume.** At the sample's mean response, one arm of single-turn WildChat needs ≈ 15.7 k originals for 6 M loss tokens. C accepted 934 deploy format pairs from 2,004 deploy originals (.466). At that acceptance, a symmetric same-source pair of arms needs ≈ 34 k originals and ≈ 67 k rewrite requests plus judge calls, ≈ 7.7 × C's 8,703 requests.
  - The Haiku sub-agent exception (CLAUDE.md; ADR-0006 Known risk 6, ADR-0016) covers only T-heldout and T-format items. The SFT rewriter is an owner choice of R-G (ADR-0012 R2).
- **Truncation.** 6.3% of sampled first-turn prompt-plus-response pairs exceed 2,000 tokens before the template is added, so pairwise truncation (ADR-0018 reviewer note 3) affects a noticeable share of pairs.

**G3. Sensitivity at the observed reference magnitude.**
- The P2.5 and R-E5 planning tables evaluate "moves" at a true ΔW of .05. The only positive same-base SFT reference is the official Instruct-SFT's +.0361 [.0172, .0567]; Think-SFT's is −.1423 [−.1632, −.1187]. These are one checkpoint each, with item intervals.
- At a true change of .0361, Γ1 "moves" with probability at most ≈ .72 at any seed count and τ; the remainder is mostly "bounded", which routes to Strengthen. The table and its method are in [EXP-014's R-G-gate note](../../experiments/EXP-014-s2-tformat-validation/README.md#full-review-note-2026-09-29-r-g-gate-descriptive-not-decision-bearing).
- There is no evidence on the size of a 6 M-token LoRA effect. This is a planning sensitivity, not a reason to change δ_move.

**G4. Direction and transfer.**
- P2.3 permits, but does not require, a predicted sign. Without one, a two-sided Γ2 "moves" in either direction cannot count as support for H-format.
- Training uses a chat template, while the primary W reads raw prompts. A bounded or inconclusive Γ1 therefore cannot tell "the data do not move W" from "the change does not transfer to raw prompts".
- The released-checkpoint pattern suggests a mechanism: Instruct-SFT (chat-heavy data) raised raw W and Think-SFT (problem-heavy data) lowered it. That pattern is confounded by everything else that differs between the mixtures, and the chat procedure reverses the ordering (EXP-014 full-review note). It generates a hypothesis; it is not evidence for one.

**G5. Coupling of the format manipulation to the measurement.**
- In T-format C, 1,738 of 1,957 benchmark renderings (88.8%) use the `Problem:` scaffold and 219 (11.2%) are multiple choice. SimpleQA holds 191 of the multiple-choice renderings; each deploy source has at most 9 (≤ 3.6%).
- The multiple-choice scaffold is the canonical one that normalisation shares with `devbunova-2x2-clean` (`data.heldout.render_mcq`, `data.normalize`).
- An SFT benchmark arm rendered with C's rewriter and prompt therefore shares generator and scaffold with C's benchmark renderings. Devbunova's routing (`methods/datasets.md` §5.2) shares MMLU/ARC/GSM8K scaffolds with the readout's fit set.
- Either choice can move W through familiarity with that particular rendering, or through a refit readout, rather than through benchmark format in general. The ADR-0016 Q2 answer already asked R-G to use a different SFT rewriter or to state the shared style.
- Under a shared-response policy, multiple-choice benchmark targets make the kept response incongruent with its prompt.

**G6. The readout's fit set is not on the SFT exclusion lists.**
- STATUS, ADR-0017's readiness table and `methods/datasets.md` list SAD, T-heldout v1/v2, T-heidari and both T-format partitions. They do not list `devbunova-2x2`, whose rows fit every checkpoint's refit readout.
- Exact text-hash matches of its 5,733 rows (normalised / raw text):
  - Dolci-Instruct-SFT user turns (hash set `bd3c8f3a`): 2 / 1;
  - Dolci-Think-SFT-7B user turns in the locally hashed files 00–05: 6 / 3;
  - user turns of the three local WildChat-1M shards (of 14; 106,676 English non-toxic conversations): 6 / 3.
- Near duplicates were not computed. The measured exact footprint is small; the rule gap is not.

## Options considered

Two choices belong to the owner. The requirements that follow them carry no choice and are accepted or amended together with this ADR.

**A. Loss policy for chat control tokens (G1).**
1. **Mask policy within the frozen recipe (recommended).** The audited template keeps `<|im_start|>`, `<|im_end|>` and the role headers as inputs. It excludes from the assistant loss mask every control token whose base output row is untrained. `<|endoftext|>` at the end of the final assistant turn stays in the mask, because its row is trained. Generation for capability evaluation stops at `<|endoftext|>`. No recipe value changes. Effect: counted loss tokens are learnable tokens. Non-final turns get no learned terminator, which matters only for multi-turn generation, which the pilot does not measure.
2. **Train the two control-token rows.** For example, PEFT `trainable_token_indices` for ids 100264–100265 in `embed_tokens` and `lm_head`. This is closer to how full SFT learns the template. It changes the adapter configuration, so it needs a superseding recipe ADR and a new recipe id; the experiment IDs affected would be new ones in any case, since no SFT has run. The rows' learning rate and their effect on W are untested.
3. **Single-turn conversations only, in every arm.** A condition filter within the recipe's `max_turns ≤ 6`. It avoids non-final `<|im_end|>` labels without a template decision. It drops about half of WildChat conversations and changes the source bundles, which the Stage 3 source contrast would inherit.

**B. Compute route for measured SFT (G2).**
1. **DGX Spark first (recommended).** Propose the DGX ADR the compute rules require. Measure a frozen-recipe engineering run there with the trainer smoke, and use Modal for overflow or cross-checks. No cost per run. Its speed is unmeasured; compute.md's planning estimate is 3–4 × slower than an A100, which is ≈ 5–11 h per pilot run under G2's arithmetic. A hardware difference between arms is not allowed: all seeds of a contrast run on one platform, or platform becomes a recorded factor.
2. **Modal only, within the monthly credit.** R-G sizes the pilot to the credit and states the months it takes; the first month covers at most Γ1, or Γ1 with part of the calibration arm, and the drop order of R6 applies.
3. **A larger paid budget.** The owner states an amount, and R-G sizes the arms to it.

## Requirements carried into R-G and the Stage 2 pre-registration

- **R1. Direction.** Before any pilot score, R-G or the pre-registration writes for each primary contrast the sign that H-format predicts, and where it differs the sign H-source predicts, with the mechanism. It also says what a result of the other sign, a bounded result and an inconclusive result would mean for each hypothesis. It states the raw-versus-template transfer limit of G4. P2.3's two-sided outcomes stay unchanged.
- **R2. Sensitivity at reference magnitudes.** The pre-registration's "What is already known" reports P(moves), P(bounded) and P(inconclusive) under its chosen seeds at the official magnitude (.0361) and at least one smaller effect, with the EXP-014 note's procedure. It plans the cost of the Strengthen ladder as a likely branch. Margins stay as accepted.
- **R3. Fit-set exclusion.** Every SFT pool excludes exact and near duplicates of all `devbunova-2x2` rows, in addition to the sets already listed. The label-blind pre-flight reports overlap counts per arm.
- **R4. Format operationalisation.** R-G names the benchmark rendering of the SFT arms: prompt version, rewriter, scaffolds and style mix, including how many are multiple choice. It states the coupling to C and to the fit set, and either:
  - uses a rewriter and prompt different from C's and reads Γ2 across generators; or
  - scopes Γ2 to the shared rendering.

  It pre-specifies the fixed base-readout transport as a reported companion of ΔW. Under a shared-response policy it decides, before rewriting, how multiple-choice benchmark targets are handled: for example, restricting the SFT benchmark arm to problem-style targets.
- **R5. Pairwise truncation and budget.** ADR-0018's binding equality is applied on common originals with a label-blind pairwise rule fixed before selection. For example, a pair enters both arms only if both renderings keep their complete response within `max_length`. Control-token labels follow answer A. The per-arm accounting ledger is reported.
- **R6. Cost ledger and drop order.** R-G lists arms × seeds × cost range and the route chosen in B, and fixes before any score which arm is dropped first if the budget binds, with its consequence:
  - omitting Γ2 fixes m = 1 (ADR-0017);
  - omitting the Dolci arm takes P2.4's side-by-side fallback.

  The measured cost of the trainer smoke replaces G2's arithmetic in `methods/compute.md` before the pre-registration.

## Decision

**A1 and B1, with R1–R6 as written, accepted 2026-09-29.** The owner wrote "A1 and B1" in the ADR-0019 item of `docs/TODO-for-human.md` (committed in `f8f1f16`) and no amendment; the R-G plan session records it. These were the recommendations.

- **A1 (loss on chat control tokens).** The audited OLMo template keeps `<|im_start|>`, `<|im_end|>` and the role headers as inputs and excludes from the assistant loss mask every control token whose base output row is untrained (G1: ids 100264 and 100265 at the pinned base). `<|endoftext|>` closing the final assistant turn stays in the mask, because its output row is trained. Generation for capability evaluation stops at `<|endoftext|>`. No recipe value changes; the template row of `methods/sft-recipe.md` records the policy, and the trainer smoke measures the loss at control-token positions.
- **B1 (compute route).** DGX Spark first. Before any run there, a DGX plan session proposes the ADR that the compute rules require (AGENTS.md §10). One frozen-recipe engineering run measured in the trainer smoke replaces G2's arithmetic in `methods/compute.md`. Modal serves overflow or cross-checks. All seeds of one contrast run on one platform, or platform becomes a recorded factor.
- **R1–R6** bind R-G and the Stage 2 pre-registration as written. R-G's proposal applies them in [ADR-0020](ADR-0020-symmetric-sft-intervention-design.md) (proposed). R3 enters the SFT exclusion rule of `methods/datasets.md` §4 now; the SFT-source build implements it.

No training, rewriting, download, spending or DGX use is authorised by this acceptance.

## Consequences

- R-G starts after the answer. It applies A (template audit), B and R1–R6 in its design ADR, together with ADR-0012 R2's owner choices: response policy, SFT rewriter, manipulation-check metric and budget.
- Under A2, a superseding recipe ADR precedes the trainer build. Under A1 or A3, `methods/sft-recipe.md`'s template row records the policy, and the trainer smoke measures the loss at control-token positions.
- Under B1, a DGX plan session writes the ADR the compute rules require, before any run there. The trainer smoke measures one frozen-recipe run, and `methods/compute.md` replaces the planning arithmetic with measured numbers.
- The SFT exclusion rule in `methods/datasets.md` §4 gains the fit set (R3) when the SFT-source build implements exclusions.
- No training, rewriting, download, spending or DGX use is authorised by this ADR.

## Limits

The costs are arithmetic from parameter counts, a stated utilisation range and second-hand prices, not measurements. The pool statistics come from one of 14 local WildChat shards, tokenized as raw strings without a template. The control-token finding reads weight rows; it does not measure training loss. The fit-set overlap is exact-match only, over partial local copies of two corpora. The sensitivity table assumes P2.5's normal independent model and C's measured item SE, and it does not predict the size of a LoRA effect. This ADR follows inspection of EXP-014's scores; it selects no margin or endpoint from them.
