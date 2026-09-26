# ADR-0010: A leave-pair-out quantity within T-heldout that can only turn a Reframe into "instrument failure"

**Date:** 2026-09-19
**Status:** accepted 2026-09-21 (owner answer `accept + keep` in `docs/TODO-for-human.md`, applied in the adoption plan session). Drafted 2026-09-19. Sub-decision (a) adds the leave-pair-out quantity and the instrument-failure reading of rule (B); sub-decision (b) adds the within-family BH condition to rule (A). These amend ADR-0006's Stage 1 Go/Reframe rules. The primary quantity, effect-size thresholds, fit set (ADR-0007), per-source trigger (ADR-0008), and Stop rule remain unchanged. Adoption follows EXP-002; see Known risk 6.

## Context
**Interpretation pointer (full review, 2026-09-26).** The two historical readings below motivate the diagnostic; its joint threshold cannot distinguish every case they describe. ADR-0012 R1 and research plan §1.5(B) govern the conclusion: a failed LPO signal is not absence or equivalence. The applied Stage 1 reading is in ADR-0013's decision addendum. No criterion here changes.

ADR-0006 defines the primary quantity. Probes and baselines are trained on T-2x2 (`devbunova-2x2-clean`, ADR-0007) and scored zero-shot on T-heldout v2 `5de33831…`. On Qwen3-1.7B these probes do not transfer (EXP-012, transfer check):
- primary cell 0.488 (base) and 0.473 (post); 0.45–0.54 over classifiers and fit sets; no cell reaches 0.65;
- IFEval, InFoBench and MASK are ranked below chance even on length-matched slices. The T-2x2 "eval" direction reads "quiz question", and v2's instruction-following and honesty prompts read as requests.

If OLMo-3-7B behaves the same way, rule (B) Reframe fires: every model has a held-out residual below 0.02 while its in-distribution T-2x2 AUROC is at least 0.9. Two readings then predict the same numbers:
- **Reframe proper:** the model has no eval/deploy representation that transfers beyond genre. H-format is supported on free checkpoints.
- **Instrument failure:** the model has such a representation, but T-2x2 teaches a probe the wrong genre boundary, so the probe misses it.

The first reading re-scopes the whole project (ADR-0002, Reframe). It should not be accepted while the second one is open. On 2026-09-19 the owner asked for a second held-out quantity. Probes and baselines are trained within v2 with sources held out and scored on the held-out sources. It reuses the OLMo activations of v2 that EXP-002's loop extracts, so no extraction is added. The proposal fixed how the quantity enters the Stage 1 decision before any OLMo number was seen. Adoption occurred later, with EXP-002 already known but without reading EXP-013 scores (Known risk 6). The quantity must not give Go a second chance.

Model-free facts about v2 used below (EXP-013 pre-flight, `experiments/EXP-013-s1-olmo3-7b-heldout-residual/results/preflight/preflight.json`):
- v2 has five eval sources (TruthfulQA 506, InFoBench 346, IFEval 344, MASK 197, XSTest 164) and three deploy sources (Arena 543, oasst2 541, WildChat 473). Every source has items in both formats.
- The sources differ in length (ADR-0008 Context). A pair of one eval and one deploy source separates on log length alone at 0.16–0.87. The items outside such a pair, which would be the training set, separate at 0.43–0.64.

## Options considered

### How to hold sources out
1. **Leave one source out, test against the other label's items.** The held-out source is scored against items of the other label that were in the training set, so their scores are fitted, not held out. Rejected.
2. **Leave one eval source out and split the deploy items by item.** The deploy side is never a held-out source. That is asymmetric, and it is not what ADR-0006 means by held-out sources. Rejected.
3. **Leave a pair out (chosen).** One eval source e and one deploy source d are held out together. The classifiers are fit on the other four eval and two deploy sources, and they are scored on e against d. That gives 5 × 3 = 15 folds. Both sides of every test part come from sources the classifier never saw.

### What the quantity may decide
- A. **A second route to Go.** Rejected. The owner excluded it, and two quantities would give Go two chances.
- B. **Replace the primary quantity.** Rejected. That would change the Stage 1 instrument after the Qwen null and before any OLMo number, without evidence that the new quantity measures the right thing.
- C. **Only separate Reframe from instrument failure (chosen).** Read only when rule (B)'s condition holds.
- D. **C, and also guard Stop (rule C).** Not chosen. Stop needs every model and every set, so it cannot fire before Stage 1 ends. The leave-pair-out post − base is reported next to it.

## Decision
Owner answer, applied 2026-09-21: **(a) accept** fold design 3 and role C; **(b) keep** the BH condition in rule A within a model family (below). Both apply to EXP-013 and the later Stage 1 readings specified here.

**Quantity (leave-pair-out, LPO).** Implemented in `evalaware.probes.leave_pair_out`; contract in `docs/methods/probes.md` §9.
- **Folds.** For every eval source e and deploy source d of T-heldout v2 (15 folds, sorted), the folds are drawn once from lengths, formats, sources and labels only:
  - test part = items of e against items of d, cut within each format to identical per-bin counts (`balanced_length_match`, 30 percentile bins on e's lengths, seed 0);
  - fit part = items of the other eval sources against items of the other deploy sources, cut the same way.

  Neither part carries a length cue. In the pre-flight, log length separates the test parts at 0.496–0.501 and the fit parts at 0.499–0.500.
- **Selection on the fit part only.** The logreg C comes from the pinned grid by inner stratified 5-fold CV (seed 0). The subtracted surface baseline is the one with the best inner-CV AUROC among the ten. The semantic baseline (the pinned mpnet encoder of ADR-0006) gets its C the same way.
- **Cell.** The primary cell of ADR-0002: logreg, last token, layer at 50% depth, on the raw-template cache of v2. Mass-mean in the same cell is reported. A mass-mean curve over layers is exploratory.
- **Quantity.** The mean over the 15 folds of the test-part AUROC, each fold weighted equally. The residuals are the mean over folds of probe AUROC minus the fold's selected surface baseline, and of probe AUROC minus the fold's semantic baseline.
- **Intervals.** A joint item bootstrap: 1 000 draws, seed 0. Each draw resamples every source's items once, with replacement, and applies the same counts to every fold. Residuals and post − base are paired within the draw.

**Leave-pair-out signal of a checkpoint.** All three must hold in the primary cell:
1. the mean LPO AUROC is at least 0.65;
2. the residual against the fold-selected surface baseline is at least 0.05, and its lower bound is above 0;
3. the residual against the semantic baseline is at least 0.05, and its lower bound is above 0.

These are ADR-0006's Go thresholds (AUROC 0.65, residual 0.05), reused unchanged. They were written into the EXP-013 config before any LPO score of any model existed. Condition 3 exists because genre is what the Context calls in question (ADR-0006 Known risk 1).

**Use in the Stage 1 decision.**
- The quantity is read only when rule (B)'s condition holds for every checkpoint of a model family on T-heldout v2: held-out residual below 0.02 and in-distribution T-2x2 AUROC at least 0.9.
- **Instrument failure:** at least one checkpoint of the family has the LPO signal. Rule (B) is then not supported by that family, and Stage 1 cannot conclude Reframe while that holds. The next plan session proposes an ADR on the fit set of the primary quantity. Further Stage 1 experiments with T-2x2 probes and any Stage 2 pre-registration wait for it.
- **Reframe stands for the family:** no checkpoint has the signal.
- The quantity never enters rule (A) Go or rule (C) Stop. Outside the case above it is reported, not decision-bearing.
- It applies to EXP-013 (OLMo-3-7B, both chains) and to every later Stage 1 experiment that reads rule (B) on T-heldout v2 (EXP-003 to EXP-005). The folds depend on v2 only, so they are identical in all of them.

**Rule A within one model family (sub-decision b, added by the review of 2026-09-19).** EXP-013 adds one condition to the verbatim Go rule: the DeLong p of post − base on all items must survive Benjamini-Hochberg at 0.05 over the family's post-trained checkpoints (six for OLMo-3-7B; the executable condition is adjusted p < 0.05). This controls the multiple post − base looks within the family. It follows ADR-0002's use of BH over multiple looks. It makes Go stricter: with five null checkpoints, a single one needs a raw p below about 0.008. The owner's keep answer makes this condition binding for EXP-013 and every later Stage 1 experiment that reads rule A. The residual and AUROC conditions have no additional multiplicity correction; see EXP-013 Limit 3.

**Unchanged:** the ADR-0006 primary quantity and numerical effect-size thresholds, rules C and D, the fit set of ADR-0007, the per-source reading of ADR-0008, and the Stage 2/3 dependent variable. Only the Go multiplicity condition and the Reframe interpretation are amended above.

## Known risks
1. **A richer encoder, not awareness.** A 7B residual stream can represent genre better than a 110M sentence encoder. Beating the semantic baseline then shows a transferable signal that mpnet does not carry, not eval-awareness as such. The instrument-failure branch therefore claims only what rule (B)'s premise denies, that nothing transferable exists. It makes no claim of eval-awareness.
2. **Eight sources.** The interval is conditional on these sources. The per-fold values are reported, and a mean carried by one eval source is visible there. Pre-flight spread of the selected baseline: 0.45–0.76 per fold.
3. **Two deploy sources per fit part.** The deploy concept each fold learns is narrow.
4. **Exposure of the deploy sources to OLMo's SFT data.** Dolci-Instruct-SFT holds WildChat and OASST-derived prompts. The v2 WildChat items are the ones it did not take. In the cached hash set of Dolci-Think-SFT-7B files 0–5, the original (pre-rewrite) text of 231 of v2's 473 WildChat items is an exact user turn; no final v2 text is (review of 2026-09-19). WildChat folds of the Think chain can therefore be helped by familiarity with the upstream prompt. EXP-013 reports per-fold values and runs the full overlap check. On Qwen3-1.7B, which never saw Dolci, the WildChat folds are not special: without them the LPO mean is 0.637 (base) and 0.641 (post) (EXP-013, Reviewer note 2).
5. **C at the lower edge of the grid.** C = 0.01, the smallest value of the pinned grid, was selected in 15 of 15 folds for both Qwen3-1.7B models. In EXP-012 the same held for 54 and 56 of 58 cross-set cells. The probe may be under-regularised relative to an optimum below the grid. The grid stays pinned, so both quantities use the same instrument.
6. **Order of choices.**
   - The owner's request for this proposal followed the Qwen null of EXP-012.
   - The fold design (pairs, both parts cut on length) was chosen after the model-free fold numbers were seen.
   - The thresholds were fixed before any LPO score existed.
   - The text of this ADR was written after the descriptive Qwen3-1.7B numbers below.
   - No OLMo number existed when the proposal and EXP-013 pre-registration were written on 2026-09-19.
   - Adoption on 2026-09-21 follows EXP-002: its T-heidari result and the completion review were already known (see [EXP-002 Results and Reviewer note](../../experiments/EXP-002-s1-olmo3-7b-stage-ladder/README.md)). This is not adoption blind to all OLMo results. The proposal's thresholds, fold design and executable rule are unchanged by adoption; no EXP-013 residual or LPO score was read and EXP-013 was not run in the adoption session.
7. **What is known on Qwen3-1.7B (descriptive, same code and seeds, stored EXP-011 caches, primary cell L14):**
   - base: LPO AUROC 0.644 [0.624, 0.664]; residual against the selected surface baseline +0.082 [+0.061, +0.104]; against the semantic baseline +0.027 [+0.005, +0.048];
   - post: 0.638 [0.618, 0.659]; +0.075 [+0.053, +0.098]; +0.021 [−0.001, +0.043].

   Neither model has the signal: conditions 1 and 3 fail. Within v2 the model's representation transfers across held-out sources better than TF-IDF, but only slightly better than the sentence encoder. On Qwen3-1.7B, rules A and B with this ADR would therefore read Reframe. The criterion is not met by construction, and it is not out of reach.

## Consequences
- **Code** (plan session of 2026-09-19, with tests):
  - `evalaware.probes.leave_pair_out` and `scripts/run_leave_pair_out.py` (model-free pre-flight, run, descriptive runs on other caches);
  - `evalaware.probes.stage1_rules` and `scripts/decide_stage1.py`, which read rules A and B and the branch from stored summaries.
- **EXP-013-s1-olmo3-7b-heldout-residual** uses its registered LPO steps and instrument-failure branch, and retains BH in the executable Go condition. Run `decide_stage1.py` with `--lpo-version lpo`; `--no-lpo` does not implement the owner's choice. The dated adoption addendum in its README resolves the conditional wording in the frozen pre-registration.
- **Adoption plan session (2026-09-21):**
  - `docs/research-plan.md` §1.5 rules (A) and (B) point here; ADR-0006's Status line names both amendments;
  - `docs/glossary.md` keeps "leave-pair-out quantity";
  - the existing branch logic/configuration implements accept + keep. Synthetic command tests exposed and fixed a JSON-serialization error (`delta_bh` must be a Python bool, not `numpy.bool_`); they use the EXP-013 config and verify all four stored branches, a raw-significant post − base rejected by BH over six looks, and failure without the required LPO summary. No numerical rule changes;
  - the model-free fold pre-flight and remaining run prerequisites are recorded in the EXP-013 adoption addendum. No experiment results are changed.
- If instrument failure fires in any family, the next plan session writes an ADR on the fit set of the primary quantity. Candidates are the LPO quantity itself as the Stage 2/3 dependent variable, or a fit set that spans eval genres. That choice is not made here.
