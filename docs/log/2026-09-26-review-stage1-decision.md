# 2026-09-26: review of the Stage 1 decision (`beeecf3`)

**Who:** Claude Code (Opus 5.5; `/review-step`)
**Scope:** the Stage 1 decision addendum of ADR-0013, and pointers in STATUS, the research plan, REGISTRY and ADR-0014. No experiment was touched.

## What was done
- Read the commit `beeecf3`, STATUS, the session log, research plan §§0, 1.4–1.5, ADR-0010's signal definition, and the decision rules and Results of EXP-002/013/006/003.
- **Recomputed in the scratchpad with the package functions.** `rule_a`, `rule_b`, `branch`, `transfer_report` and, for EXP-006, `bonus_gap` were applied with each experiment's `config.yaml` to its registered input (`summary.json` for EXP-013/006, `decision_inputs.json` for EXP-003). All three results equal the committed `decision.json` byte for byte: branch 3 in each family, with no LPO signal model.
- **Checked every number of the addendum against the stored files** (T-heldout v2 `5de33831…`, n = 3 114; one extraction per checkpoint; seed 0; 1 000 draws):
  - A: the highest post-trained AUROC is 0.537 [0.517, 0.557] (OLMo-3-7B-Instruct), and the highest residual is +0.006 [−0.016, +0.027]. Four of 12 post-trained checkpoints pass the post − base and BH checks.
  - B: residual points run from −0.059 to +0.006, and CV from 0.993 to 0.999. Mean LPO AUROC runs from 0.602 to 0.646, and the semantic residual is at most +0.029. Three residual upper bounds exceed 0.02 (0.025, 0.027, 0.024). The LPO upper bound is ≥ 0.65 in 8 of 17 checkpoints, with a maximum of 0.666 (OLMo base).
  - C: the four deltas and their intervals, and the per-family `stop_condition_on_this_set` (false, false, true). All Qwen3 deltas are negative with |Δ| < 0.03, so the sign convention cannot matter here.
  - D: EXP-002's R2 is +0.144 [0.114, 0.173] and R3 is 0.075 [0.066, 0.092] against 0.10; the test role has 946 + 946 items.
  - The 17 revisions match `configs/models/`. The chronology's commits exist, with the stated dates and order.
- **`make check`.** With the owner's uncommitted ADR-0014 ticks, it fails as the session reported: 275 passed, 1 failed (`test_proposed_adr_has_open_owner_item`). With that file temporarily stashed, all 276 pass on the committed tree. This review was committed on that tree, and the owner's edit was then restored unchanged.
- **Edits:**
  - [ADR-0013](../decisions/ADR-0013-stage1-model-set.md): a reviewer addendum with the reproduction and what the LPO veto failed on.
  - STATUS:
    - the LPO nuance in one sentence;
    - the owner's uncommitted ticks and the `make check` consequence under Blocked and Next 1;
    - "C" in Known gaps named as the logreg regularisation constant, so it is not read as rule C.

## Why
The owner asked for a step review of the Stage 1 decision session (STATUS Next step 1 of the previous snapshot).

## Outcome
**Verdict: excellent.**
- The branch reproduces, and every number that carries it reproduces.
- The rules are read as registered: A needs all its conditions in one checkpoint; C is a conjunction whose v2 conjunct fails without the border case; D's precondition is met, and its limit is stated.
- No threshold, Result or ADR-0014 choice changed.
- The chronology and the claim limits are complete and honest about the post-result restriction of the model set.
- None of the three rules hinges on a border value. A misses by ≥ 0.11 AUROC in every post-trained checkpoint. B's largest residual point is 0.014 below its ceiling. C fails on three checkpoints that are not border cases.

**Main finding (interpretive, no branch change).** The addendum lists the LPO conditions that fail but not the one that holds. Condition 2 of ADR-0010 is met in 13 of 17 checkpoints: a residual ≥ 0.05 against the fold-selected TF-IDF baseline, with its lower bound above 0. Within T-heldout v2, most probes therefore out-predict TF-IDF on held-out source pairs, though none out-predicts the sentence encoder by the margin. Reframe here means "no transferable signal beyond a generic sentence encoder", not "nothing beyond surface form". The note is recorded in ADR-0013 and STATUS.

**Review independence.** The review table asked for Fable 5.1 high when a Stage-level decision was written by Opus 5.5. This review ran on Opus 5.5, the model that wrote the decision. Fable 5.1 is not available on the owner's plan (owner, 2026-09-26), so no re-run on it is possible. The gap is small here. The recomputations are mechanical and reproducible. The three judgement parts were prescribed before the decision by the Codex full review, a different model family (`9710acb`, summary and rule-C table):
- D closed by the code comparison;
- the scope as the explicit checkpoint list;
- C's failed v2 conjunct, with "all sets" not redefined and no B/C priority.

The decision follows those readings, and this review checked that it does.

**Workflow change (same commit as this note's update).** In the review skill's model table, the independent Stage-level review moves from Fable 5.1 to Codex `$review-step` with `gpt-6-astra` xhigh. The fallback is Opus 5.5 xhigh in a fresh session, whose log says that the review is not independent. The full-review fallback changes from Fable 5.1 to Opus 5.5 xhigh, with the same disclosure.

Full review: not due now (2/12 step reviews since `9710acb`, this one included; the next session, the ADR-0014 adoption, is not a gate). Next gate: R-E. Read literally, R-E triggers a full review, because no full review follows the Stage 1 decision gate. Still, `9710acb` was scoped to both the Stage 1 gate and the Stage 2 measurement prerequisites, and only the decision addendum and this review followed it. The reviewer of the ADR-0014 adoption should say whether anything since then warrants a new full review before R-E.

## Open questions / follow-ups
- The ADR-0014 adoption session commits the owner's ticks, (a) = 1 and (b) = 1, which are in the working tree, together with the accepted ADR.
- No second-model re-review of this decision is recommended (see Review independence). An optional Codex `$review-step` on `beeecf3` is possible but unlikely to change the branch.

## Full-review correction (2026-09-26; no branch change)

The sentence above, "Reframe here means 'no transferable signal beyond a generic sentence encoder'", overstates the failed margin test. Read it as **no checkpoint meets ADR-0010's joint signal criterion**; no semantic residual point reaches its registered margin. That does not establish zero advantage or equivalence to the encoder. The [independent full review](2026-09-26-review-research-reframe-to-re.md), finding F2, gives the numerical counterexample and reproduction limits. ADR-0013/0014's narrower operative interpretation remains correct.
