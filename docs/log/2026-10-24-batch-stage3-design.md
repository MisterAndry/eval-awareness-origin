# 2026-10-24: B-2026-10-24 "Stage 2→3 full review and Stage 3 design"

**Who:** Claude Code (Opus 5.5), batch writer and coordinator (AGENTS.md §5); sole writer of this checkout.
**Scope:** the full research review that AGENTS.md §5 requires at the Stage 2/3 transition opened by EXP-020's A-go, then the Stage 3 design. No training, rewriting, judging, serving or Spark job.

## Owner decision (chat, 2026-10-24 ≈ 18:22Z)

- TODO item "After EXP-020's A-go: the Stage 2→3 step" answered **1**: the full research review, then the Stage 3 design. No review model named, so the review-step default applies: Codex `gpt-6.1-sol` xhigh.
- Earlier the same day: the quarter-epoch adapters of EXP-020 stay on the Spark (option 2). Still open: the removal of block 2's private files (S5).

## Objective and tasks

**Objective.** An independent full research review of the line since the last full review, and, on its outcome, a Stage 3 design packet for the owner. No measured run in this batch.

1. **Full research review.** Codex `gpt-6.1-sol` xhigh, fresh, cross-family, read-only on a detached worktree. Range: `80b7687` (the last completed full review, B-2026-10-10's task-4 review) to the head at launch, together with the Stage 2 record (EXP-014 to EXP-021) and the foundations it bears on. Its questions: is A-go a sound basis for Stage 3; what the combined Stage 2 evidence (EXP-017's Γ2, EXP-018/019, EXP-020's negative Γ1 and its NC2 position, the raw/chat reversal, the official-SFT calibration) means for the Stage 3 hypotheses, predicted signs and design; whether a readout-specificity check must precede the Stage 3 design; and the record and process state. Stored verbatim; record fixes stay in the batch; targeted re-reviews of changed risks.
2. **Stage 3 design** (after task 1 and only within its outcome): proposed ADR(s) for the Stage 3 choices the review and the plan leave open (cells and controls, dose/recipe, seeds from EXP-020's seed-SD bound, factorial estimands on W, multiplicity, capability routing, machine and cost); a label-blind data plan for the UltraChat cells; a cost estimate from measured times (EXP-020's chain: ≈ 16 h training and ≈ 3.5 h capability per rank-128 run). Owner choices go to TODO; a Stage 3 pre-registration is written only after them and gets its own combined review.

## Envelope

- **Spark:** none. No job, server, flush, fetch or cleanup. (The block-2 removal waits for its own owner answer.)
- **Mac:** read-only computations on stored data; descriptive numbers labelled and made with the package functions and pipeline seeds (AGENTS.md §6). At least 15 GiB free.
- **External:** no dataset download, no item sent to any service, no new served model. Hub metadata queries (sizes, licences) for the design are allowed; anything heavier goes to TODO.
- **Agents:** Claude Code is the sole writer. One fresh Codex full reviewer (task 1), targeted re-reviews of changed risks, one combined review of the design packet. No dataset rewriting, so the ADR-0006/0016 rewriter exception is untouched.

## Stop conditions

- The full review finds a material defect in a frozen Result, a decision or an admitted artifact: stop; owner packet.
- The review advises against the Stage 3 route, or names a prerequisite (for example a readout-specificity check) that needs compute or a scientific choice outside this envelope: owner packet; dependent design work waits.
- Any choice that changes a fixed decision (model, recipe, metric, threshold, test set) or needs new data permission: proposed ADR and TODO; dependent work waits.

## Log
