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

### 2026-10-24 18:42Z: task 1, the full research review: owner-decision; record fixes applied (Claude Code Opus 5.5, writer)

- *Review:* Codex `gpt-6.1-sol`, invoked with xhigh, cross-family, fresh, read-only on a detached worktree of `57f6ddc` (left clean, then removed). Ran 18:25:11Z → 18:40:21Z, exit 0.
  - Record [2026-10-24-review-research-stage3-gate](2026-10-24-review-research-stage3-gate.md), stored verbatim (pre-commit adds the final newline, the only difference). Hashes: prompt `118d275e62cbd1ea…`, output `1f633b22e4915285…`, codex.log `5c86f6f03a664ebe…`.
  - Coverage: `80b7687..57f6ddc` (136 commits), EXP-014–021 and the measurement/design foundations. Reproduced EXP-017's Γ1/Γ2 and EXP-020's Γ1 exactly from digest-verified arrays; 374 focused tests passed.
  - **Disposition: owner-decision for `57f6ddc`.** Full review: completed (Stage 2→3 research gate). No high-severity defect; EXP-020's Result and A-go stand.
- *Findings and what was done:*
  1. *Medium, prospective design:* D9's joint mechanism (Γ1 > 0, Γ2 < 0) cannot be carried forward as a supported prediction. A dated ADR must separate the original mechanism, a narrower training-format (familiarity) hypothesis and general SFT/readout effects before any Stage 3 pre-registration, with the chronology stated. → Batch task 2 (hypothesis ADR).
  2. *Medium, measurement interpretation:* the registered NC2 re-orients and re-scales each random direction per checkpoint; the two extreme EXP-020 values involve orientation reversals. With base orientation kept, the random range is [−.067245, .079518]; with base random readouts transported, [−.058978, .081587]; the fixed-base-readout Γ1 −.080453 lies below the latter. → Added as a dated Reviewer note to EXP-020's README (below Next; Results unchanged). The remaining stored-data checks come before any specificity-dependent design premise (task 2a below).
  3. *Medium, process:* S5 is incomplete (block 2 on the Spark). → STATUS now says B-2026-10-14 is complete except S5's block-2 removal; the owner item stays open.
  4. *Low, literature:* ADR-0025's rank-stability sentence overstated Kalajdzievski (2023). → Dated clarification addendum in ADR-0025; no recipe change.
- *Next (task 2, within the envelope):*
  - **2a. Stored-data specificity audit** (descriptive, Mac only, package functions, seed 0 and the registered draws, reproduction first, outputs outside the repository until recorded): the review's four checks: fixed vs re-oriented/re-scaled random controls with fit-label AUROCs and a larger fixed-orientation set; crossed readouts (base and adapter readouts on base and adapter caches); PC1 and the L0/L1/L2 ladder refit on stored fit activations as positive controls; label/source/style and common-support sensitivities. Labelled exploratory; no threshold, no branch.
  - **2b.** The hypothesis ADR (finding 1) and an options packet pricing at least the rank-128 WildChat format contrast (≈ 98 h) beside a specified factorial (≈ 293–390 h), with the review's precision caveat.
- **Disposition: continue (task 2a); owner items: the choice in the options packet, the block-2 removal.**

### 2026-10-24 19:00Z: owner answer on S5; block 2 removed (Claude Code Opus 5.5, writer)

- The owner chose option 1 of the block-2 item; the agent removed the stage directory under B-2026-10-14's S5 (details and receipt in [its batch log](2026-10-14-batch-exp020-run.md)). The full review's finding 3 is closed. This was the envelope's one named exception ("the block-2 removal waits for its own owner answer"); no other Spark action.
- **Disposition: continue (task 2a).**
