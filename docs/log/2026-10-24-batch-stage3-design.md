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

### 2026-10-24 21:51Z: task 2a plan, the stored-data specificity audit (Claude Code Opus 5.5, writer)

- *Correction.* The 19:00Z entry's "continue (task 2a)" was not acted on: the writer ended its turn after the S5 report and resumed only at 21:44Z on the owner's status request. No work was lost or done in between.
- *Purpose.* The full review's answer 3: descriptive checks on stored data before any specificity-dependent Stage 3 premise is fixed. **Exploratory: no threshold, no branch, no decision; nothing here changes EXP-017's or EXP-020's Results or registered NC2.**
- *Checkpoints and inputs.* Stored raw caches at the primary cell (L16, last token) on `devbunova-2x2-clean` (fit) and frozen T-format C, and the stored primary arrays: base; EXP-020's five r = 128 `wild_free` adapters (Γ1); for comparison EXP-017's five r = 32 `wild_free` and five `wild_bench` adapters (Γ1, Γ2). Probe seed 0, the registered 1,000 pair-cluster draws (seed 0), `threadpool_limits(1)` as in `run_stage2`.
- *Reproduction first (atol 0; any difference stops the audit):*
  - R1: each checkpoint's L0 refit equals its stored direction, bias and C. Its C scores and the base readout's fixed scores equal the stored arrays.
  - R2: `estimate_paired` on them reproduces `checkpoints.json`.
  - R3: the 20 NC2 W values per checkpoint reproduce `summary.json`. The reviewer's three Γ1 ranges per experiment reproduce at six decimals.
  - R4: base PC1/L1/L2 reproduce EXP-014's `olmo3-7b-base.json`.
  - R5: Γ1/Γ2 reproduce `summary.json`.
- *Checks.*
  1. *Random controls.* 1,000 Gaussian directions, seed 0; the first 20 are NC2's. Each is scored under the four procedures {checkpoint, base} standardisation × {checkpoint, base} orientation (registered NC2 = checkpoint × checkpoint; transported = base × base). Reported per direction and checkpoint: point W and the fit-label AUROC that sets the sign. Reported per procedure and contrast:
     - the range and 5/50/95% quantiles;
     - the counts at or below the refit and fixed-readout Γ points;
     - the orientation-reversal counts;
     - Γ by base-W bin (width .1).

     These are counts, not p-values.
  2. *Crossed readouts.* Each adapter readout R_k applied to base activations, W(R_k, X_b). The refit Γ is split along two paths:
     - (A) the base readout on adapter activations (the registered fixed Γ), plus the refit given adapter activations;
     - (B) the adapter readout's change on base activations, plus the activation movement under the adapter readout.

     Each term and the path difference gets the seed-plus-item 95% interval (`stage2_interval`, no multiplicity).
  3. *Positive controls.* PC1, L1 and L2 refit per checkpoint (`fit_format_readouts`), and the base rungs transported unchanged. Reported: W on C, Γ with 95% seed-plus-item intervals, selected C, and in-sample fit AUROC on each rung's target.
  4. *Sensitivities from stored scores (refit and fixed readouts).* Γ by label, by each of the seven sources, within SimpleQA by benchmark style (MCQ 191 / problem 64 pairs), on all pairs without MCQ renderings (1,738), and on in-band pairs (\|log length ratio\| ≤ log 1.5, unbalanced). Registered draws, 95% seed-plus-item intervals, n per subset. A subset is never named a cause (AGENTS.md §6). d_null and β are not used (ancillary repair pending).
- *Code and outputs.* A new package module `evalaware.probes.specificity` with unit tests, and a thin `scripts/audit_readout_specificity.py --out <dir>`. Outputs stay in the scratchpad until recorded. The record: a dated descriptive note in EXP-020's README below the Reviewer note, and a summary JSON (< 500 KB) under `results/descriptive/`. Mac CPU only; the measured refit cost is ≈ 25 s for four rungs per checkpoint, so the run takes minutes.
- *Review.* The combined review of the design packet (task 2b) covers this module and its numbers before they enter any pre-registration's "What is already known".
- **Disposition: continue (task 2a build).**

### 2026-10-24 22:44Z: task 2a done, the stored-data specificity audit (Claude Code Opus 5.5, writer)

- *Build.* `evalaware.probes.specificity` with `tests/test_specificity.py` (8 tests) and `scripts/audit_readout_specificity.py`: commits `2272cd4` and `d79513c` (per-bin counts added after the first full run; numbers otherwise identical, checked). `make check` passed before each commit.
- *Run.*
  - Final run at `d79513c` on a clean tree, 22:29:34Z → 22:42:35Z (Mac CPU, one BLAS thread). Earlier runs were scratch only: one 20-direction smoke, and one full run at `2272cd4` whose non-random fields equal the final run's.
  - Reproduction passed at atol 0: R1–R5 of the plan, plus the full review's six NC2 ranges.
  - Two report-field defects found in the smoke were fixed before the full run: the label-subset n, and an ill-defined path difference (replaced by the readout × activation interaction).
- *Outputs.*
  - Summary `experiments/EXP-020-s2-strengthen-wildfree-r128/results/descriptive/specificity-audit-2026-10-25.json`, SHA-256 `2d9fc134…`.
  - Per-direction W `artifacts/EXP-020-s2-strengthen-wildfree-r128/descriptive/specificity-audit-2026-10-25-random_w.npz`, `0ac9d24a…`.
  - Tables and the reading: EXP-020 README, "Descriptive note (2026-10-25…)".
- *What it adds for the design* (exploratory; details in the note):
  1. Readout refitting is a small part of the negative shift in both experiments. Activation movement under an unchanged readout carries the size: −.0805 / −.0708 for EXP-020 Γ1. The interaction interval includes 0.
  2. The format direction keeps its separation (PC1 W .95–.96 in every EXP-020 adapter). Label-trained readouts move most, so "lost format sensitivity" is not the explanation.
  3. Against 1,000 unchanged random readouts, EXP-020's Γ1 is in the lower tail but not alone: 50 / 9 of 1,000 at or below the refit / fixed point, 4 / 2 of 40 in L0's base-W bin. Higher base W predicts larger random declines. EXP-017's Γ2 is more extreme (3 / 10 of 1,000), its Γ1 less (145 / 70).
  4. The shift is broad across labels, sources, MCQ and length subsets.

  A Stage 3 premise that its contrast is specific to an eval readout therefore needs a matched-headroom random comparison declared in advance. Registered NC2 alone cannot carry it.
- *Limits.* Post hoc; finite reference set; raw prompts only (G4 open); no mechanism. Results, registered NC2 and the branch are unchanged.
- *Review.* Covered by task 2b's combined design-packet review (module, numbers and the note).
- **Disposition: continue (task 2b: the hypothesis ADR and the options packet).**
