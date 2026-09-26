# 2026-09-26: review-exp-003-run

**Who:** Claude Code (Opus 5.5, high), `/review-step`
**Scope:** commits `85d2495` and `f910b15` (EXP-003 run, steps 0–6)

## What was done
- Read the run log, part 1, the README diff (only Status and git-hash lines change above Results), REGISTRY and STATUS against AGENTS.md §5–§6 (run session).
- Recomputed in the scratchpad with the package functions, seed 0, 1 000 draws:
  - `rule_a`, `rule_b`, `branch`, `transfer_report` on the committed unrounded `decision_inputs.json` (primary and LPO) → equal to `results/decision/decision.json` (branch 3, no LPO signal);
  - from `artifacts/EXP-003/primary/item_scores_primary.csv`: six primary AUROCs and TF-IDF residuals, three paired post − base intervals, DeLong p and BH over three sizes, all 24 `without_source` intervals with within-family BH, the IFEval-against-all-deploy table → equal to Results at the printed decimals;
  - spot-check report passes; the eight new caches carry identity records; nothing under `data/` or `artifacts/` is tracked; no user text, restricted item or endpoint in the diff.
- Not recomputed: LPO fold fits and bootstraps (flags re-read only), controls, exploratory cells.
- Read the length-matched source slices of EXP-003, EXP-006 and EXP-013 descriptively to see what a negative post − base below chance consists of.
- README: "Reviewer note (2026-09-26, after the run)" with four items. STATUS: EXP-004 prerequisites (unpinned Qwen2.5 revisions, no caches, sizes unmeasured, no known pair), R-E scope, blocked item 2. TODO: optional deletion of the Qwen3-4B/8B weights (dry run: 4 repos, 48.9 GB).

## Why
`/review-step` after the EXP-003 run session.

## Outcome
**Verdict: excellent.** The run follows the pre-registration; reproduction checks 4a–4c and the LPO check pass; the Status line, decision table first, labels, Conclusion over all eight drop-one slices (the pre-run review's request) and Next are in place; EXP-004 was not started. The orchestration change (parallel download, owner's request) altered no command, input or order and is recorded. Every decision number checked reproduces.
- Scientific finding: below chance, the signed post − base mixes two movements. At 8B the correct-signed separation on TruthfulQA, OASST2 and Arena shrinks toward chance while IFEval's anti-signed separation grows (0.390 → 0.290); OLMo and Llama instead move IFEval up toward or past chance. "Opposite sign" is true of the number, not evidence that Qwen3 removes a signal the others add. R-E must choose signed, per-source or distance-from-chance reading.
- Rule C reads points: Qwen3-8B's −0.025 [−0.037, −0.014] (p_BH 7.6e-05) meets "base ≈ post" on the point. Any change must be an ADR before the Stage 1 decision.
- Minor: the Conclusion does not name 4B as the size that broke the hypothesis's no-IFEval clause (Reviewer note item 2).
- No correction repeats an earlier review, so no rule change.
- Full review: not due (8/12 step reviews since 4a30997; next gate: the Stage 1 decision after EXP-005). Item 3 refines how the three families' signed post − base reads, but changes no earlier result or branch.

## Open questions / follow-ups
- EXP-004 plan session (STATUS Next 1).
- Owner: delete or keep the Qwen3-4B/8B weights (TODO).

## Addendum (same session, after the reply)
- Measured on the Hub: `Qwen3-14B` is not cached (only config and tokenizer), 27.51 GiB (+27.51 for Base); EXP-004 would download 33.1 GiB (3.8 GiB without 7B). Recorded in STATUS (`0c365c6`).
- The owner chose to skip EXP-004 and EXP-005 (option 3), recorded as a ticked TODO item; the reviewer's caveat (bias toward Reframe, narrower Stage 1 claim) is in the item. STATUS Next 1 is now ADR-0013. The owner also answered "delete" for the Qwen3-4B/8B weights; they are not deleted yet.
- Full review: now due before the Stage 1 decision (stage gate), which follows ADR-0013 or EXP-007/008.
