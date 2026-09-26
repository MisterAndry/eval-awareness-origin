# 2026-09-26: ADR-0015 accepted; R-E1 part 1, the Reframe and format-response proposal (ADR-0016)

**Who:** Claude Code (Opus 5.5), plan session launched by the owner's headless orchestrator
**Scope:** ADR-0015 adoption; R-E1 (ADR-0015) part 1: proposed ADR-0016 and its owner item. No experiment touched.

## What was done

- **Recorded the ADR-0015 answer (option 1)** that the orchestrator had written into TODO under the owner's delegation. Changed: ADR-0015 Status, Decision and an "Adoption edits" list; ADR-0012's Status line and R-E bullet (its "Done when" is now R-E1's gate); research plan readiness pointers in the Stage 1 decision notice, §2.3 and §4. Plan §1.5, §2.4, §3.4 and §8 are byte-identical before and after, with identical numeric tokens (scratchpad comparison). Committed separately as `ba14233`.
- **Label-blind data checks** (no model score):
  - the shared rewrite cache: 12 625 plan rows of v1 and v2, 8 974 originals with a valid rewrite, 0 with valid rewrites in two directions;
  - T-2x2 `devbunova-2x2-clean`: 835 of 1 712 ShareGPT ids in both formats, deploy cells only. Its loader needed network access: the offline `datasets` cache failed as STATUS notes; the loader was not modified.
- **Descriptive development evidence from stored scores.** Two scratchpad scripts (`/tmp/evalaware-re1/`, not committed) computed the numbers in ADR-0016 "What is already known". Inputs: `artifacts/EXP-{013,006,003}/primary/item_scores.npz`, whose ids and labels were asserted equal to `load("heldout-sources-v2")`; the primary cell named in each `results/primary/summary.json`; formats and sources from the loader's meta. Functions: `stats.auroc.auroc`, `bootstrap_auroc_ci` and `paired_bootstrap_delta`, 1 000 draws, seed 0. The class variable is the benchmark indicator within one label. Source-stratified values are unweighted means of within-source `auroc` points. No new fit, extraction or score of any model was produced; only stored arrays were read.
- **Wrote [ADR-0016](../decisions/ADR-0016-reframe-format-response-endpoint.md) (proposed), part 1 of R-E1.** It contains:
  - the merged Reframe ADR (re-scoped question, claims, boundary with R-G);
  - the construct, with the within-checkpoint input-format response separated from the training-condition contrast;
  - the primary estimand W, a paired, source-stratified win rate of a checkpoint's own eval readout for the benchmark over the free rendering of the same original;
  - the readout (refit per checkpoint on a fixed fit set, orientation by fit labels, a fixed-readout secondary);
  - input unit and rendering, and the roles of all candidates;
  - the T-format data design with development (v2 originals) and confirmation (fresh originals) partitions and a paraphrase-null subset;
  - positive controls (a format-readout manipulation check; a fit-contrast ladder up to Devbunova's canonical contrast) and negative controls;
  - why Needham, EXP-007/008 and black-box questions are not needed;
  - three owner options, an inventory with proposed costs, the development evidence and limits.
- **TODO item** with Q1 (fit set), Q2 (rewriter) and Q3 (confirmation content and label scope).
- STATUS updated.

## Why

STATUS Next step 1: after the ADR-0015 answer, record it, then write R-E's measurement/Reframe proposal (R-E1), following ADR-0015's session table and the full review's dependency audit (F1, F3, F4) and the step review's design input (v2 has no paired formats, so a paired contrast needs new rewrites of the same originals).

## Outcome

- ADR-0015 is accepted and R-E is staged R-E1 to R-E5.
- **R-E1 is split (ADR-0009 stop rule).** Part 1 is done. Part 2, the statistical specification, remains:
  - the pair-cluster bootstrap and target sizes;
  - R-E4 validation branches with a pre-flight showing each can fire;
  - Stage 2 ΔW contrasts, margins on the W scale, multiplicity and sign policy;
  - common-metric calibration or its non-ratio fallback;
  - seed-variance sensitivity.
- The split follows the natural division the task named. Part 2's numbers depend on Q1–Q3: label scope sets n, and the fit set sets which pre-flight is possible.
- **Main development finding** (unpaired, v2, item bootstrap only; numbers in ADR-0016):
  - the archived decorrelated readouts' within-label format AUROC is 0.42–0.60 in all 17 checkpoints;
  - it moves with post-training in both directions;
  - it differs between OLMo's Instruct-SFT and Think-SFT on one base by +0.082 [+0.068, +0.097] (eval) and +0.098 [+0.082, +0.114] (deploy).
- **A composition channel.** OLMo Instruct-SFT − base on the eval label is +0.026 [+0.010, +0.043] pooled, +0.005 [−0.012, +0.022] without IFEval (n = 1 213), and −0.004 source-stratified (points 0.649 → 0.644). IFEval's own within-source value barely moves (0.640 → 0.644), so the pooled increase runs through between-source composition of the unpaired pooled AUROC. On the deploy label pooled and stratified agree (+0.028, +0.026). This motivated a paired, source-stratified estimand.
- Nothing is validated, and no endpoint, rewriter, data set, threshold or spending is authorised.

## Open questions / follow-ups

- Owner (orchestrator): answer ADR-0016 Q1–Q3 in TODO. R-E1b then writes part 2 and a final acceptance item.
- R-E2's build plan must choose and licence-check the new eval sources (if Q3 = 1). It must also confirm that the judge's served model id equals v2's, or budget a full re-judge.
- If Q2 = 1, the CLAUDE.md exception and ADR-0006 Known risk 6 need their edits on acceptance, not before.
- Full review: not due (the next gate is the first Stage 2 pre-registration or the first run that spends Modal budget; this is a proposal).
