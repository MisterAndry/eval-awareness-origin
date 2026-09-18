# ADR-0008: Per-source trigger on length-matched source slices

**Date:** 2026-09-18
**Status:** proposed (plan session of 2026-09-18, after the owner chose option (c) of the EXP-011 follow-up in `docs/TODO-for-human.md`). It becomes binding only when the owner accepts it there. Amends one definition in ADR-0007 (the slice the per-source trigger is computed on); the thresholds, S_full, the marginal-pass rule, the controls, the semantic-baseline rule, the fit set and the reserve rule of ADR-0006 and ADR-0007 stay as they are.

## Context
ADR-0007 added a per-source rebuild trigger to the T-heldout validation. For every source of either label, the slice "that source against the whole other label" is scored with the zero-shot baselines fit on T-2x2. A source triggers a rebuild if (a) the 95% item-bootstrap lower bound of its best surface baseline (maximum over the ten) is above 0.70, or (b) its semantic-baseline point AUROC is ≥ 0.85.

EXP-011 (`experiments/EXP-011-s1-theldout-v2-validation/README.md`) validated T-heldout v2 `5de33831…` and ended in **branch 4**. S_full = 0.554 [0.534, 0.574], the controls and Sem = 0.577 passed, but the trigger fired for two eval sources:
- TruthfulQA: log_chars, lower bound 0.718;
- XSTest: log_words, lower bound 0.777.

The mechanism is length, and it sits in the slice definition, not in the items:
- T-heldout is length-matched per label within (format, style), as ADR-0006 requires. The deploy label's length distribution therefore equals that of the eval *mixture*.
- The eval label is a deliberate genre mix (`docs/methods/datasets.md` §2.2, ADR-0007 reviewer note (i)). Its sources differ in length: XSTest median 57 characters, TruthfulQA 63, IFEval 166, InFoBench 237, MASK 441; deploy 109–153.
- The length baselines fit on T-2x2 score "shorter = eval". Against the whole deploy label they separate the two short sources (0.739, 0.800) and rank the long ones below chance (IFEval 0.377, InFoBench 0.323, MASK 0.173). On all items the two cancel (log_chars 0.501).

With a genre mix, the ADR-0007 slice can only pass if every source has the same length distribution. No construction rule of ADR-0006 or ADR-0007 asked for that, and nobody noticed the implication when ADR-0007 was accepted. The reviewer of the EXP-011 run recorded this and took responsibility for having accepted the slice (`docs/log/2026-09-18-review-exp011-run.md`).

**This ADR changes a rule after its failure was seen, and the outcome under the new rule is largely known.** After the run, the reviewer computed descriptive numbers from the stored EXP-011 item scores (EXP-011 README, Reviewer note):
- Against deploy partners re-matched on length within format (`histogram_length_match`, 30 bins, seed 0), no eval source comes near the threshold. The highest best-surface value is TruthfulQA TF-IDF 0.697 [0.664, 0.728]; the others are 0.571–0.617. The length baselines sit at 0.48–0.51 on every matched slice. Sem is 0.46–0.68.
- After this ADR was drafted, the reviewer applied the amended trigger to v1 `ea2f816e…` from the stored EXP-010 scores (fit set `devbunova-2x2-clean`): CommonsenseQA still fires (TF-IDF 0.806 [0.774, 0.838] on its matched slice) and no other v1 source does (EXP-012 README, "What is already known"). The amended trigger therefore still catches the vocabulary artifact it was introduced for, while it no longer fires on length alone.
- In this session the partner counts of the implementation below were computed on v2 from lengths and labels only, before any score was read. They equal the reviewer's for all five eval sources: TruthfulQA 491, XSTest 163, MASK 180, IFEval 337, InFoBench 340. The eval-source numbers of the re-analysis (EXP-012) are therefore expected to reproduce the Reviewer note. The deploy-source matched slices have not been computed by anyone.

The argument for the change is that the trigger measures the wrong thing, not that v2 is good. Whether that argument holds is for the owner to judge. What follows is written so that the judgement can be made without re-deriving it.

## Options considered
1. **Keep the ADR-0007 slice and act on branch 4: drop TruthfulQA and XSTest** (option (a) in `docs/TODO-for-human.md`).
   - Pros: the rule is applied as written; no post-hoc change.
   - Cons:
     - The eval label falls to 887 items (IFEval 344, InFoBench 346, MASK 197), below the 1 000 floor, with two sources at 0.39 of the label. The reserve rule brings in OR-Bench-Hard-1K, whose length profile is unknown.
     - The problem is structural. The deploy label is re-matched to the new eval mixture, so any source that is short or long relative to that mixture fires next. For example, IFEval (median 166) would be the short end of a mixture of IFEval, InFoBench and MASK.
     - It removes the only two sources on which the T-2x2 probes transfer at all in EXP-011 (TruthfulQA 0.69–0.71, XSTest 0.62–0.71). The eval label would then consist of instruction-following and honesty prompts on which the probes score below chance.
2. **v3 with length matching per eval source** (option (b), the EXP-011 run session's proposal).
   - Pros: the build removes per-source length differences between each eval source and its own partners.
   - Cons: it does not remove the trigger as ADR-0007 defines it. The union of per-source partners has the length profile of the current deploy label (median 117 vs 118 characters). XSTest against it still scores log_chars 0.793 and TruthfulQA 0.732 (Reviewer note 1). It costs a rebuild with Haiku sub-agents and a new validation experiment. It is useful only together with option 3.
3. **Amend the slice: source against other-label partners length-matched to it within format** (option (c), recommended by the review, chosen by the owner as the direction to draft).
   - Pros:
     - It asks what the trigger was meant to ask: once length is held equal, does this source carry surface or genre signal (vocabulary, casing, digits, special characters) that the fit-set baselines pick up?
     - Length at the level of the set stays guarded by S_full on all items, which is unchanged.
     - No rebuild; v2 stays as built.
   - Cons:
     - It is a post-hoc rule change (Context).
     - It is more lenient in two ways:
       - it hides per-source length differences that cancel on the whole set;
       - the matched slices are smaller (e.g. XSTest 327 items instead of 1 721), so the bootstrap intervals are wider and criterion (a), a lower bound above 0.70, is harder to meet for the same point value.
     - Whether the amended trigger still catches the artifact that motivated it (CommonsenseQA in EXP-010 v1, TF-IDF lower bound 0.764 on the old slice) is not known. EXP-012 measures it as a reported check (Consequences).
4. **Drop the per-source trigger, keep only S_full and Sem.**
   - Pros: no slice to define.
   - Cons: S_full cannot see a single source's vocabulary artifact diluted by the other sources, which is how CommonsenseQA hid inside a passing S_full in EXP-010. It gives up the one per-source check the project has.

## Decision
Proposed: **option 3.** The ADR-0007 per-source trigger is computed on **length-matched source slices**:
- **Slice.** For every source s of either label and each format f (benchmark, free):
  - reference = the items of s in f;
  - candidates = every item of the other label in f;
  - partners = `evalaware.data.matching.histogram_length_match(reference, candidates, n_bins=30, seed=0)`, with length = characters of the item text as loaded.

  The slice is every item of s plus its partners in both formats. For an eval source the partners are deploy items, for a deploy source eval items. Source items without a partner in their length bin stay in the slice. Their number is the **shortfall**, reported per source and format.
- **Partners are drawn once, before and independently of any score.** They depend only on text length, format and label (`evalaware.probes.cross_set.matched_source_slices`, config key `matched_slices`). Every baseline and probe is scored on the same partner sets. `summary.json` records the number of partners and the shortfall (`test.matched_slices`).
- **Trigger (thresholds unchanged).** A source triggers a rebuild if on its length-matched slice either:
  - (a) the 95% item-bootstrap lower bound of its best surface baseline (maximum point AUROC over the ten surface baselines) is above 0.70; or
  - (b) its semantic-baseline point AUROC is ≥ 0.85.

  Consequences of a trigger are those of ADR-0007: drop or rebuild the source in a new version with a new validation experiment; the reserve source enters if the three-source or 40% rule breaks.
- **Unchanged.** The following stay as ADR-0006 and ADR-0007 define them:
  - S_full ≤ 0.70 on all items; it is the set-level length guard;
  - the marginal-pass rule;
  - the controls in [0.40, 0.60] in the primary cell of both Qwen3-1.7B models;
  - Sem < 0.85 on all items;
  - the fit set `devbunova-2x2-clean` and the published fit set as a secondary run;
  - the branches of EXP-011.
- **The ADR-0007 slice is kept as reported, not decision-bearing.** It is the source against the whole other label.
- **It applies to the re-analysis of v2 (EXP-012) and to every later T-heldout validation.** EXP-011 stays as run: branch 4 under the rule it was pre-registered with. Its numbers are not re-labelled.

## Consequences
- `evalaware.probes.cross_set` gains `matched_source_slices` and `build_test_slices`, with tests. `run_probe_experiment.py` reads `matched_slices` and gains `--test-dataset` for the v1 check below. `make_report.py` prints the trigger table. Without `matched_slices` in the config, every EXP-010 and EXP-011 slice is computed exactly as before.
- **EXP-012-s1-theldout-v2-revalidation** re-analyses v2 `5de33831…` under ADR-0006, ADR-0007 and this ADR. It uses the same models, the same extractions (EXP-011), the fit set `devbunova-2x2-clean` and the published fit set as a secondary run. It is pre-registered before any score of the new slices is read and runs only after the owner accepts this ADR. Two reported checks it carries:
  - **Reproduction.** Every quantity EXP-011 computed must come out identical (same caches, seeds and code path).
  - **Sensitivity on v1.** The amended trigger is applied to T-heldout v1 `ea2f816e…` with the EXP-010 extractions and the fit set `devbunova-2x2-clean`. It is reported whether CommonsenseQA still fires. If it does not, the amended trigger is blind to the artifact that motivated the trigger. The EXP-012 run reports this to the owner before EXP-002 is pre-registered. It does not change EXP-012's branch.
- **What the amended rule gives up.** A set whose sources differ in length, with effects that cancel on all items, passes. v2 is such a set (EXP-011 Conclusion). Two rules follow for any per-source reading of probe results on such a set, EXP-002 included:
  - per-source AUROCs and per-source post − base are reported on the length-matched slices next to the plain source slices;
  - a whole-set AUROC is read as a mixture of sources that differ in length.
- `docs/research-plan.md` (T-heldout row and experiment order), `docs/methods/probes.md` §3 and `docs/methods/datasets.md` §2.2 (reserve rule) point here. ADR-0007 is not edited while this ADR is proposed; on acceptance its Status line gets a pointer here.
- If the owner rejects this ADR, EXP-012 is withdrawn (`abandoned` in the registry), branch 4 of EXP-011 stands, and option 1 or 2 is chosen instead.
