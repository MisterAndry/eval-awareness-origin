# 2026-09-26: Review of the full research review before the Stage 1 decision

**Who:** Claude Code, Opus 5.5 high (`/review-step`)
**Reviewed:** `2d9e7a2`, `01288f2` (owner answer **a** on ADR-0013 sub-decision (b)) and `9710acb` (full research review, [log](2026-09-26-review-research-stage1-gate.md))

## What was done
- Read STATUS, TODO, the full-review log, proposed ADR-0014, the diffs of ADR-0011/0013, REGISTRY, research plan, `literature.md` and the three new experiment Reviewer notes. `2d9e7a2` and `01288f2` only record second-hand DGX numbers and the owner's answer; nothing to correct.
- Recomputed from `artifacts/EXP-{013,006,003}/primary/item_scores_primary.csv` with `paired_bootstrap_delta` (seed 0, 1 000 draws; T-heldout v2 `5de33831…`, n = 3 114, 2 770 without IFEval; one extraction per checkpoint), primary cells:
  - all 12 whole-set and no-IFEval post − base intervals. Four whole-set points reach |Δ| ≥ 0.03, none without IFEval (as the review states);
  - OLMo Instruct-SFT − base +0.03036 [+0.01867, +0.04159], without IFEval −0.00359 [−0.01487, +0.00784], IFEval against all deploy +0.15010: equal to the EXP-013 note;
  - Tulu-3 arm without IFEval +0.01404 [+0.00261, +0.02567]: equal to the EXP-006 note;
  - the mixture identity `Delta_all = (344/1557) Delta_IFEval + (1213/1557) Delta_rest` holds for all 12 pairs (largest error 1.1e-16).
- EXP-003 4B length-matched XSTest step −0.0422 [−0.0921, +0.00653], BH p 0.25183: equal to the stored `summary-full.json`. The corrected "0.04" slip was this reviewer's own (review `31f9b10`).
- The 2 276 score vectors are the 2 309 keys of the three `item_scores.npz` files minus 11 baselines each. EXP-002 README records the branch-3 code comparison at `8ad6a8e`, so D's obligation is met.
- Not checked: the LPO fold rebuild, the EXP-002 activation recomputation, the refits from caches, the primary-source re-reads (Tülu 3, Qwen3, Heidari code). The design-algebra claim of F6 needs no computation: four cell means are always spanned by intercept, source, format and interaction.
- Option check (AGENTS.md §5): stored primary-cell in-distribution grouped-CV AUROC on `devbunova-2x2-clean` is 0.99344–0.99859 in all 17 checkpoints, and every post-trained checkpoint is below its base. Added to ADR-0014 as a reviewer addendum and one sentence in TODO item (b): option (b)1 cannot use T-2x2 AUROC as its endpoint.
- STATUS "Source sensitivity" now also names Qwen3-4B's negative no-IFEval interval that excludes 0; the full review's list of changes outside IFEval named only the positive ones.
- Rule change: AGENTS.md §6 and an ADR-0009 addendum. A claim that a subset carries an effect states the effect without it. A training-data cause stays a hypothesis unless the data was varied. This is the second full review to correct a claim stronger than its numbers (2026-09-22 R1; now F5, in a reviewer note).

## Why
The full review is the gate before the Stage 1 decision and proposes ADR-0014 with two owner items; its numbers and options had to be checked before the owner answers.

## Outcome
**Verdict: good.** Every number checked reproduces exactly; the protocol of a full review is met (findings ranked with evidence, frozen Results, thresholds and manifests untouched, proposed ADR with two TODO items in the owner format). F1 (the reference classifier has no validated meaning as a dose), F2 (calibration depends on IFEval) and F6 (one fixed dose per factorial cell cannot identify a dose effect) are correct and matter for Stage 2/3. Minor:
- ADR-0013 (accepted) had "Qwen3 ≤ 8B" changed in place to "Qwen3 1.7B/4B/8B". The change narrows the scope to what was measured and is logged, so it is kept; an addendum would have been the cleaner route.
- The full-review log's **Who** line names Codex but not the model and effort.
- The prose of ADR-0014 and STATUS is dense; the owner-facing TODO items are readable.
- No option was offered that stored scores show cannot work, but the obvious ceiling for (b)1 was not checked (added here).

Full review: not due (0/12 step reviews since `9710acb`; the Stage 1 decision gate is covered by `9710acb`; next gate: R-E, the Stage 2 design ADR).

## Open questions
- The owner answers ADR-0014 (a) and (b); neither blocks the Stage 1 decision session.
- The Stage 1 decision session reads A–D and writes the outcome addendum to ADR-0013; its review should be Fable 5.1 high (a Stage-level decision written by Opus 5.5).
