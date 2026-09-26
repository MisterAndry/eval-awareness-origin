# ADR-0013: Stage 1 model set — skip EXP-004 and EXP-005

**Date:** 2026-09-26
**Status:** accepted 2026-09-26 (owner option 3, `docs/TODO-for-human.md` item "Shrink the Stage 1 model set?"). Sub-decision (b): owner answered **a**, decide without waiting for EXP-007/008, in the same file (recorded at `01288f2`). The Stage 1 decision and its outcome addendum are still pending.

## Context

Research plan §1.4 ran Stage 1 as 003 → 004 → 005 → 007 → 008, and the Stage 1 decision was to be taken after EXP-005. Rules (B) Reframe and (C) Stop of §1.5 range over every Stage 1 model, and rule (C) also over every set, so each extra model postpones the decision.

Three model families have now been read on T-heldout v2 under the same rules, and each fired branch 3 (Reframe):
- OLMo-3-7B, seven checkpoints: EXP-013;
- Llama-3.1-8B, base and three `nyu-dice-lab` SFT arms: EXP-006;
- Qwen3 1.7B/4B/8B, base and post-trained: EXP-003.

Their numbers live in those READMEs and in `experiments/REGISTRY.md`.

The two remaining model experiments need downloads, which is the slow step on this machine. Sizes were measured on the Hub on 2026-09-26 (only the files the loader fetches), and the pace is EXP-003's measured 5.6–7.7 MB/s:
- **EXP-004**, Qwen2.5 0.5B/1.5B/7B base and instruct: 33.1 GiB. That is 0.5B 0.92 + 0.92, 1.5B 2.88 (the Instruct model is cached), and 7B 14.19 + 14.19. At the measured pace this is ≈ 1.3–1.8 h of download, plus six extractions.
- **EXP-005**, `Qwen3-14B`: the plan said "(cached)", but the Hugging Face cache holds only its config and tokenizer (15.9 MB). The weights are 27.51 GiB. `configs/models/qwen3-14b.yaml` has `base: null`, so as planned EXP-005 is a single post-trained checkpoint with no base. It could therefore enter rule B, but neither rule A's post − base nor rule C's Δ. Pairing it with `Qwen3-14B-Base` adds another 27.51 GiB.

The owner chose among four options in chat after the EXP-003 run review. The reviewer attached a caveat, and this ADR records it (Consequences).

## Options considered

1. **Skip EXP-004, keep EXP-005.** The largest local size stays in. It costs 27.5–55 GiB, and without the base it adds only a rule-B point.
2. **EXP-004 with 0.5B/1.5B only** (3.8 GiB), and EXP-005 as planned. A fourth family stays in at small sizes. Qwen2.5-7B, the size Manek reports as the weakest, is dropped.
3. **Skip EXP-004 and EXP-005 and go to the Stage 1 decision.** No download is needed, but rule C's "including 14B" must be rewritten.
4. **Keep the plan.** EXP-004 costs 33.1 GiB and EXP-005 27.5–55 GiB.

## Decision

**Option 3, chosen by the owner on 2026-09-26.** EXP-004 and EXP-005 are abandoned (`experiments/REGISTRY.md`).

The Stage 1 model set is closed. It is the checkpoints of EXP-002/013 (OLMo-3-7B), EXP-006 (Llama-3.1-8B) and EXP-003 (Qwen3 1.7B/4B/8B). "Every model" in rules (B) and (C) of §1.5 means this set. Rule C loses the words "including 14B", and no threshold, rule or registered quantity changes. The following texts are read as this set and stay unedited:
- §8's "every model ≤ 14B";
- ADR-0002's "every model ≤ 14B".

Every model in the set is at most 8B, so both texts still hold literally.

Reviving EXP-004 or EXP-005 needs a new ADR that supersedes this one, and a new experiment ID. The abandoned IDs are not reused.

## Consequences

- **The shrink was chosen after three branch-3 results, and it moves the Stage 1 decision toward Reframe.**
  - Rule B needs *every* model to meet its condition, so fewer models means fewer chances for one of them to break it.
  - Rule A needs only *one* post-trained checkpoint to pass, so fewer models means fewer chances for Go.
  - Rule C, like B, becomes easier to meet with fewer models.

  The owner chose with the three families' results known, so the choice is not blind to scores. The Stage 1 decision session, the full research review before it, and the write-up must all say so.
- **The Stage 1 conclusion narrows to what was measured:** OLMo-3-7B, Llama-3.1-8B (base and three SFT arms) and Qwen3 1.7B/4B/8B. It says nothing about:
  - Qwen2.5, so there is no check against Manek's Qwen2.5 finding (`docs/literature.md`);
  - Qwen3-14B;
  - any model above 8B.

  "Is anything different at the largest local size?" stays unanswered.
- **Edited elsewhere:**
  - Research plan §1.4: the rows of 004 and 005, the stale "(cached)" on Qwen3-14B, and the order line.
  - Research plan §1.5: rule C. Its numeric tokens were compared by script before and after the edit. The only token removed is `14B`; all threshold tokens are unchanged, with an empty diff (session log of 2026-09-26).
  - `experiments/REGISTRY.md`: both rows are `abandoned`.
  - `configs/models/qwen3-14b.yaml`: its note is corrected.
- **Left as they are:**
  - The Qwen2.5 configs, which are unused. They are kept so that a revival does not start from nothing.
  - The frozen Next sections of EXP-013, EXP-006 and EXP-003, which say the Stage 1 decision "is taken after EXP-005". They are superseded by this ADR and are not edited: they are part of registered or run READMEs.
- **Nothing was downloaded or deleted by this ADR.** The owner has already deleted the Qwen3-4B/8B weights (TODO item). Free disk was 173 GiB on 2026-09-26.

## Sub-decision (b): does the Stage 1 decision wait for EXP-007/008? (owner answered a; outcome addendum pending)

Rule C says "on all sets". The secondary sets T-needham and T-sad appear only in EXP-008, and both loaders raise `NotImplementedError`. The texts conflict:
- ADR-0006 lists T-needham and T-sad as "secondary (reported, not decision-bearing)";
- it also leaves ADR-0002's Stop ("on every set") unchanged.

EXP-007's black-box score (`docs/methods/blackbox.md`) enters none of rules A–D.

**Descriptive pre-flight** (stored decision files, no new score computed):
- Rules A and B read T-heldout v2 only.
- Rule C is a conjunction over sets and models. On T-heldout v2 it is already unmet: `reported.stop_condition_on_this_set` is `false` in the `decision.json` of both EXP-013 and EXP-006. Four post-trained checkpoints have a whole-set |post − base| point ≥ 0.03: OLMo-3-7B Instruct-SFT, Instruct-DPO and Instruct, and Llama's Tulu-3 arm.
- A further set can only add conjuncts. **Under the registered rules, neither EXP-007 nor EXP-008 can change which branch fires.**
- This would change only if rule C's reading changed before the decision, to source-robust or to bounds (EXP-006 and EXP-003 Reviewer notes). That change needs its own ADR and would be made after these results were seen.

The options, their downloads and their session counts are in the owner item. The answer is applied here as an addendum.

### Reviewer addendum (2026-09-26, descriptive; not decision-bearing)

The pre-flight above says the answer matters only if rule C were read "source-robust or by bounds". The reviewer checked which readings would let C hold on T-heldout v2 `5de33831…` (n = 3 114; 12 post-trained checkpoints; one extraction each). Inputs: the committed `results/primary/summary.json` of EXP-013, EXP-006 and EXP-003, and for the set without IFEval, `artifacts/EXP-{013,006,003}/primary/item_scores_primary.csv` scored with `evalaware.stats.auroc.paired_bootstrap_delta` (seed 0, 1 000 draws). On Qwen3 this reproduces EXP-003's stored `without_source:source_name=ifeval` exactly.

| Reading of "base ≈ post-trained (Δ < 0.03)" on T-heldout v2 | Holds for every checkpoint? | Binding checkpoint(s) |
|---|---|---|
| Whole set, point (registered: `transfer_report`) | no | OLMo Instruct-SFT +0.030, -DPO +0.038, Instruct +0.040; Llama Tulu-3 +0.047 |
| Whole set, 95% interval inside ±0.03 | no | 8 of 12 intervals cross ±0.03 |
| Whole set, lower end of the \|Δ\| interval < 0.03 | no | Llama Tulu-3 [+0.036, +0.059] |
| Per source, length-matched slices (`source_matched:*`), each \|point\| < 0.03 | no | every checkpoint has a source ≥ 0.03, IFEval in 11 of 12 |
| Without IFEval (n = 2 770), point | **yes** | max \|Δ\| 0.020 (Qwen3-4B −0.0195) |
| Without IFEval, 95% interval inside ±0.03 | no | Qwen3-4B [−0.034, −0.005] |

So "by bounds" cannot reopen the question, and neither can a per-source reading. Only one reading can: dropping IFEval and reading points, a single-source exclusion chosen after EXP-006's Reviewer note showed that IFEval carries the whole-set post − base. Under that reading rules B and C would both hold on v2. Research plan §1.5 gives no order between them, so such an ADR would also have to fix one.

On the wording of option (a): the addendum should say that C fails on its T-heldout v2 conjunct. It should not redefine "all sets" as T-heldout v2, which would be a rule change made after the results and is not needed.

### Full-review verification (2026-09-26; not a Stage 1 decision)

The [full review](../log/2026-09-26-review-research-stage1-gate.md) recomputed all six readings above from unrounded stored scores with the package functions and seed 0; the table holds. It is six specified sensitivity checks, not an exhaustive enumeration of possible definitions of equivalence. Whole-set and source-specific uncertainty remains conditional on these sources and checkpoints.

The set restriction changes the domain of "every model"; it is not justified by the fact that every measured model is below the old size ceiling. In any gate report and paper, replace that possible universal reading with the explicit checkpoint list in this ADR. Dropping unmeasured models weakly favours B and removes possible A witnesses; it also makes C's universal condition easier in principle, but cannot fix the already-failed v2 conjunct among retained models. The magnitude of selection bias is not estimable without the omitted outcomes. The next session can read the existing rules without assigning a retrospective B/C priority. This review takes no Stage 1 decision.

The earlier counterfactual about EXP-008 deciding between Stop and Reframe is conditional, not established by the six v2 checks. An ADR that dropped IFEval would also have to specify rule C's readout on every other set and account for EXP-002's already-observed pair-direction changes on T-heidari. Those are D's quantities, with different layer/sign/template selection; they cannot silently be substituted for the primary logistic measure. B/C precedence and the meaning of the remaining conjuncts would both need resolving before claiming that additional measurements were decisive. None of this is needed to reject the current v2 conjunct under the unchanged rule.
