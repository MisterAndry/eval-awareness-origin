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
  2. The format direction keeps its separation (PC1 W .95–.96 in every EXP-020 adapter), while label-trained readouts move most. This is a descriptive comparison of differently fitted targets with different headroom, not a decomposition of label and format information (wording narrowed after the design-packet review).
  3. Against 1,000 unchanged random readouts, EXP-020's Γ1 is in the lower tail but not alone: 50 / 9 of 1,000 at or below the refit / fixed point, 4 / 2 of 40 in L0's base-W bin. Higher base W predicts larger random declines. EXP-017's Γ2 refit point is more extreme (3 of 1,000; 0 of 40 in the bin); its fixed point is not (10 of 1,000, against 9). Its Γ1 is less extreme (145 / 70).
  4. The shift is broad across labels, sources, MCQ and length subsets.

  A Stage 3 premise that its contrast is specific to an eval readout therefore needs a matched-headroom random comparison declared in advance. Registered NC2 alone cannot carry it.
- *Limits.* Post hoc; finite reference set; raw prompts only (G4 open); no mechanism. Results, registered NC2 and the branch are unchanged.
- *Review.* Covered by task 2b's combined design-packet review (module, numbers and the note).
- **Disposition: continue (task 2b: the hypothesis ADR and the options packet).**

### 2026-10-24 22:50Z: task 2b, the hypothesis ADR and the Stage 3 options packet (Claude Code Opus 5.5, writer)

- *Hypothesis ADR.* [ADR-0026](../decisions/ADR-0026-stage3-hypothesis-contract.md), proposed: the full review's finding 1. D9 stays as the record. The components are G (general SFT effect), F (familiarity), S (salience), R (readout adaptation) and T (G4 transfer).
  - Only F's negative format effect may be registered as directional, labelled as informed by EXP-017. Source and interaction stay two-sided; H-dose stays exploratory.
  - A specificity claim needs a declared matched-base-W random comparison, the rungs, and the fixed and crossed readouts (from task 2a).
  - The scope stays scoped raw W.
- *Owner's overnight message (chat, 2026-10-24 ≈ 23:0xZ):* "делай то что считаешь нужным для успешного эксперимента" ("do what you consider necessary for a successful experiment"). This is read as continuing this batch within its envelope. It is not an answer to the options below, and nothing is launched.
- *Measured unit costs (second Spark; EXP-020 coordinator ledger, EXP-019, EXP-021):*
  - **Rank 128, 12 M loss tokens per pass:** each training job ran 16.32–16.48 h. Capability per adapter took 3.24–3.31 h (NLL 0.10, MMLU 1.59, IFEval 1.55–1.62). Coordinator overhead (fetch, flush) was 0.2–1.2 h per run. **≈ 20–21 h per run.**
  - **Rank 32, 6 M:** EXP-019 measured 7.83 h of training loop on this machine; with load, recording and the same capability set, **≈ 11.3–11.8 h per run** (arithmetic from measured parts).
  - Base capability on this machine already exists (EXP-020) and would be reused only under unchanged images and commit.
  - **Mac:** extraction ≈ 1 h per adapter, primary run ≈ 1 h, reviews ≈ 0.5 h each.
- *Precision* (the full review, answer 4; observed seed SDs):
  - **Seed SDs:** EXP-020 `wild_free` .0084 (upper .0163); EXP-017 `wild_bench` .0088 (upper .0171) and `wild_free` .0039 (upper .0077).
  - **A within-source format contrast at five seeds per arm:** EXP-017's Γ2 had SE .0070. At the upper bounds, the seed term alone is ≈ .0106.
  - **A 2×2 at σ = .0163:** the seed-only SE is σ/√n for a main effect and 2σ/√n for the unhalved interaction. At n = 5 that is .0073 / .0146, at n = 10 .0052 / .0103, at n = 20 .0036 / .0073. Five seeds is not an interaction-precision justification.
- *Options packet.* Each option is followed by its own pre-registration, a combined review and an owner release. Spark hours are sequential machine time:

  | Option | New runs | Spark (≈) | Other work | What it answers | Main limits |
  |---|---:|---:|---|---|---|
  | 1. Rank-128 WildChat format contrast: `wild_bench` at r 128 against EXP-020's five `wild_free` | 5 | 100–105 h (≈ 4.3 days) | None new: the arm is prepared from EXP-020's selection (D8 .9579 [.9557, .9601] on the 31,782 selected pairs, data review 2026-10-19) | Does F's within-source format effect persist at the dose where the general shift doubled? It is also the r-128 `wild_bench` cell of a later factorial | No source contrast. The `wild_free` side is known (declared reuse), so the contrast is not blind confirmation (see below). Same machine; trained after EXP-020's runs of 19–23 October, at a date not yet fixed |
  | 1b. Fresh rank-128 format contrast: fresh `wild_free` and `wild_bench`, five seeds each (added after the design-packet review) | 10 | 200–210 h (≈ 8.5 days) | None new (both arms prepared) | The same question as option 1 as a prospective contrast with no known arm | Twice option 1's cost; does not reuse EXP-020's free runs |
  | 2. Rank-128 2×2, reusing EXP-020's `wild_free` | 15 | 300–315 h (≈ 13 days) | UltraChat cell build: language rule, congruence, D8, data review; rewriting ≈ 15–40 h of serving (planning range from block 2's ≈ 18 h per 25,000 candidates; yield and lengths unmeasured) | Source, format and interaction at one dose | Interaction precision at five seeds; reused cell known; the UltraChat build does not exist yet |
  | 3. Fresh rank-32 2×2 on the second Spark | 20 | 226–236 h (≈ 9.7 days) | The same UltraChat build at 6 M | The factorial at the dose with demonstrated F; fresh seeds, one machine | Γ1 at r 32 stayed below the move margin; interaction precision |
  | 4. Fresh rank-128 2×2 | 20 | 400–420 h (≈ 17 days) | The same build at 12 M | The strongest prospective factorial | Cost; interaction precision unless seeds rise |
  | Identity arm (`dolci`), an add-on to any factorial | +5 | +100–105 h at r 128, +57–59 h at r 32 | Native Dolci build at the dose | Another SFT bundle as a reference | Not an isolated "any SFT" effect |

  - **Prices.** Core training plus the Stage 2 capability package (NLL, MMLU, IFEval) only.
    - Before a factorial release, the pre-registration must retain, price or propose deferring the other planned controls and measurements (ADR-0020 D10, research-plan §5): the responder-robustness arm, GSM8K and the black-box questions.
    - Retries, idle time and unbuilt additions are excluded.
  - **Ten seeds per cell:** a fresh rank-128 factorial is 40 new runs (≈ 800–840 h), or 35 new runs (≈ 700–735 h) keeping EXP-020's five free runs. A fresh rank-32 factorial is 40 runs (≈ 452–472 h).
  - **Precision inputs.** The .0106 seed-only SE for option 1 combines EXP-020 free's bound (.0163) with EXP-017 benchmark's (.0171); EXP-017's two bounds would give .0084. The σ = .0163 factorial figures assume equal independent cell SDs. They are not an upper bound for the unseen benchmark or UltraChat cells, and item uncertainty and multiplicity add to them.
  - **What option 1 still needs before training:**
    - a new pre-registration with a reviewed runnable configuration;
    - namespaced run names and cache identities;
    - the owner's release and current platform checks;
    - re-staging, with digest checks, of the selected `wild_bench` arm and the capability inputs that S5 removed from the Spark, then S5 cleanup after the run family.

    No new rewriting or reselection is needed. Option 1b needs the same, for both arms.
- *Recommendation: option 1 first.*
  - It needs no new data, permission or builder, and costs about a quarter of a factorial.
  - Its five runs are exactly the rank-128 `wild_bench` cell, so option 2 afterwards needs only the ten UltraChat runs.
  - It answers the question the full review names as the immediate uncertainty: does the format effect hold across intervention strength? In the audit, the format contrast's refit point is the most extreme of the three contrasts against transported random readouts (3 of 1,000; 0 of 40 at matched base W). Its fixed point is about as extreme as EXP-020's Γ1 (10 against 9 of 1,000).
  - The UltraChat build (Mac engineering plus Spark serving) could be planned while it runs. Its serving would wait for the Spark, one job at a time.
  - If option 1's format effect holds, the factorial can be priced at either dose with measured r-128 `wild_bench` variance. If it does not, rank 32 is where F was shown, and option 3 remains.
  - **Inferential scope (design-packet review, finding 1).** Option 1's comparator, EXP-020's `wild_free`, is already observed and was selected with the route. Declaring the reuse does not make the contrast blind confirmation, and conventional intervals do not by themselves settle selection-dependent population inference.
    - Option 1's registration must distinguish three things: the reused, descriptive evidence; the prospective test (the new `wild_bench` arm); and any selection-aware inferential claim.
    - The same holds for routing to a later factorial on option 1's outcome.
    - If prospective replication is the priority, option 1b avoids the known arm at twice the cost.
- *Next.* The owner item in [TODO](../TODO-for-human.md) (ADR-0026 and the option). Then the combined review of this design packet together with task 2a's module, numbers and note: Codex `gpt-6.1-sol` xhigh, fresh, read-only.
- **Disposition: review (combined design-packet review), then owner.**

### 2026-10-25 07:18Z: the combined design-packet review: fix-before-use; fixes applied (Claude Code Opus 5.5, writer)

- *First attempt failed.*
  - Codex was launched 2026-10-24 22:53:54Z on a detached worktree of `7c492d5` and exited 1 at 22:59:30Z with no output. From 22:58Z its server returned `403 Forbidden` (chatgpt.com, reached through the VPN's ppp0).
  - The writer's session then ended, so the night of 24–25 October passed without a relaunch: the owner's overnight delegation was not used. The failed attempt's prompt and log are kept in the scratchpad; its worktree was removed before the relaunch. A trivial `codex exec` ping at 07:01Z succeeded.
- *Review.*
  - Codex `gpt-6.1-sol`, invoked with xhigh, cross-family, fresh, read-only on a new detached worktree of `7c492d5` (left clean). It ran 2026-10-25 07:01:58Z → 07:16:23Z, exit 0, with the same prompt and only the scratch paths changed.
  - Record [2026-10-25-review-stage3-design-packet](2026-10-25-review-stage3-design-packet.md), stored verbatim (pre-commit adds the final newline, the only difference). Hashes: prompt `123aa11005c10a1f…`, output `0f4d72925a1555f2…`, codex.log `c4840792ac60c583…`.
  - **Disposition: fix-before-use for `7c492d5`.** Full review: not due.
  - Independent reproduction:
    - all L0 crossed terms and intervals, and all 16,000 transported random-direction W values (exactly), with their counts;
    - the subsets checked;
    - the seed SDs and the ledger unit costs.

    82 tests passed, and a synthetic harness showed R1–R5 fail on seven mutations.
- *Findings and fixes (this commit):*
  1. *Medium, selection-dependent inference.* Option 1's known `wild_free` comparator makes it non-blind. The options entry now carries an "inferential scope" paragraph: the registration separates the reused descriptive evidence, the prospective test and any selection-aware claim, including routing after option 1. The owner item states the limit. A fresh alternative, **1b** (ten fresh r-128 runs, ≈ 200–210 h, no new data), is priced and added.
  2. *Medium, ADR-0026's EXP-019 sentence.* It now states the actual comparator, stem − free: Δ_stem +.003523 [95% −.009946, +.016992; 90% −.006935, +.013980], three seeds per arm, n = 1,957, category *small* rather than "unchanged". The scaffold reading (difference-in-differences −.073545 [−.090690, −.056401]) is conditional on platform/rendering additivity and does not isolate the scaffold from its interaction. Numbers stay in EXP-019's README; the ADR states the contrast, category and assumption and links there.
  3. *Low, cost wording.* "Months apart" is replaced by the actual dates. Ten-seed scaling is split into fresh and reused (rank 128 fresh: 40 runs ≈ 800–840 h; with reuse: 35 runs ≈ 700–735 h; rank 32: 40 runs ≈ 452–472 h). The SD bounds behind .0106 are named.
- *Other answers acted on:*
  - ADR-0026 C2 now says G/F/S/R/T are competing accounts, not separately identifiable components.
  - C5 is called a minimum requirement, not a validated test. The registration also fixes the comparison and its error-rate rule, matched-control support (the 40 bin directions justify no cutoff) and the uncertainty treatment.
  - The batch log's "lost format sensitivity" sentence is narrowed, and the README's rung reading notes different targets and headroom.
  - The options entry labels prices as training plus the Stage 2 capability package, notes the other planned controls, and lists what option 1 still needs: registration, reviewed config, namespaced runs and caches, release, platform checks, digest-checked re-staging and S5 cleanup.
- *Next.* A targeted re-check of these changed risks (Codex, fresh, read-only), then the owner's answer.
- **Disposition: review (targeted re-check), then owner.**

### 2026-10-25 07:27Z: targeted re-check passes; packet to the owner (Claude Code Opus 5.5, writer)

- *Re-check:* Codex `gpt-6.1-sol`, invoked with xhigh, fresh, read-only on a detached worktree of `02a3061` (left clean, then removed). Ran 07:22:00Z → 07:26:34Z, exit 0. Record [2026-10-25-review-stage3-design-packet-2](2026-10-25-review-stage3-design-packet-2.md), stored verbatim plus the final newline. Hashes: prompt `4381d7d9627d3ef6…`, output `84fb6d3338d98575…`.
- **Disposition: pass for `02a3061`.** Full review: not due. All three findings are satisfied. The EXP-019 fix without copied numbers is accepted as consistent with AGENTS.md §8. One low editorial finding (the failed attempt's custody wording) is fixed in this commit.
- *Batch state:* tasks 1, 2a and 2b are done with their required reviews. The deliverable now waits on the owner's answer in TODO (ADR-0026; option 1, 1b, 2, 3 or 4). A Stage 3 pre-registration and its combined review would follow that answer; training needs a separate release.
- **Disposition: owner (Stage 3 design packet).**

### 2026-10-25 18:32Z: owner's answer recorded; task 3 plan (option 1's pre-registration and the chat companion) (Claude Code Opus 5.5, writer)

- *Owner's answer (chat, 2026-10-25 ≈ 18:25Z).* The owner asked for the agent's recommendation for "the most useful result", then asked the agent to write those answers into TODO on the owner's behalf and to continue this batch on them. Recorded in [TODO](../TODO-for-human.md):
  - **A: accept** ADR-0026.
  - **B: option 1**, its pre-registration in this batch, with C5's specificity check as a reported secondary quantity and W under the SFT chat template as an exploratory quantity.
  - ADR-0023 S1's deferral of the exploratory chat extraction is lifted for this purpose, and a descriptive chat-template measurement on EXP-017's adapters on the Mac is authorised.
- *Adopted (this commit).*
  - ADR-0026 status: accepted.
  - research-plan §5 "What is in force" points to it.
  - ADR-0020 has a D9 note and an [addendum of 2026-10-25](../decisions/ADR-0020-symmetric-sft-intervention-design.md#addendum-2026-10-25-adr-0026-and-the-chat-template-companion), which reinstates the chat companion, fixes its rendering and readout and labels it exploratory.
  - ADR-0023's adoption section has a pointer.
  - No separate recording-only review (AGENTS.md §5).
- *Envelope change (owner's answer).* The Mac may also extract chat-template activations for base and EXP-017's ten final adapters. This is model inference on local weights (the pinned base revision in the Hugging Face cache; the adapters under `artifacts/EXP-017/runs/`, digest-pinned by their cache identity), within the owner's standing permission for activation extraction. Unchanged:
  - no Spark;
  - no training;
  - no dataset download;
  - nothing sent to any service;
  - Claude Code the sole writer, plus one combined Codex review.
- *Task 3 objective.* EXP-022, option 1's pre-registration, and its combined review. Training needs a separate owner release after that review.
- *3a, build: the `sftchat` rendering.* The base tokenizer has no chat template (checked 2026-10-25: `chat_template` is None), so the existing `chat` rendering refuses base models and cannot render what the arms trained on. The plan:
  - `activations.extract` gains a third template, `sftchat`: one user turn, rendered with the audited template of `configs/sft/template.yaml` (the official OLMo 3 template, pinned by SHA-256; default system prompt kept, D7) and the generation prompt, under the pinned base tokenizer. A model whose repo or revision differs from the template's tokenizer is refused.
  - The cache identity of an `sftchat` cache also records the template id and digest. Existing identities are unchanged.
  - `scripts/extract_activations.py` accepts it for base and adapters.
  - Tests check the rendering against the template, the refusal and the identity fields.
  - This is new numerical integration. The combined review of task 3 covers it before any of its numbers is used in a pre-registration.
- *3b, the descriptive chat measurement on EXP-017.* Plan fixed before any chat number is computed:
  - **Checkpoints:** base and EXP-017's ten final adapters (`wild_free` and `wild_bench`, seeds 0–4).
  - **Extraction:** `sftchat` on `devbunova-2x2-clean` (5,733 items) and frozen T-format C (4,409 items). Layer 16 only (the primary cell at relative depth .5), the probe config's positions, `max_length` 1024 and batch 8.
  - **Pre-flight, before extraction (tokenizer only):** token lengths under `sftchat`, and how many items exceed 1,024 tokens and are left-truncated.
  - **Readout:** exactly `run_stage2`'s per-checkpoint procedure, applied to the `sftchat` caches:
    - the L0 readout refitted per checkpoint;
    - the base readout transported unchanged;
    - the 20 NC2 random directions;
    - the registered paired config and its 1,000 pair-cluster draws (seed 0);
    - Γ1 and Γ2 through `primary_decisions`, so their categories are computed at m = 2. They are reported descriptively, never as a branch.
  - **Reproduction first:** the same function run on the raw caches must reproduce EXP-017's `results/primary/summary.json` (primary and fixed-readout contrasts, per-seed W) exactly. Any difference stops before any chat number.
  - **Output:**
    - a summary JSON under EXP-017's `results/descriptive/`;
    - the arrays under `artifacts/EXP-017/descriptive/chat/`;
    - a descriptive note in EXP-017's README below its frozen Results.

    It is labelled exploratory, unvalidated (ADR-0017 Context 2), not decision-bearing, with no threshold. It enters EXP-022's "What is already known".
  - **Not computed now:** chat W of EXP-020's `wild_free` adapters, the reused comparator of EXP-022. Their chat extraction happens in EXP-022's run, so the planned experiment's arms gain no new pre-registration score.
- *3c, EXP-022 pre-registration.* Reserved as `planned` in REGISTRY. Its contents:
  - Question, Hypothesis per ADR-0026 (F's negative sign, informed by EXP-017), Metric, Decision rule, Config and Cost;
  - the inferential scope of the design-packet review's finding 1 (reused descriptive evidence, prospective test, any selection-aware claim);
  - C5's specificity check (reported secondary), chat W (exploratory) and the capability package;
  - pre-flight of every branch;
  - prerequisites before release: a reviewed runnable config, namespaced runs and caches, platform checks, digest-checked re-staging and S5 cleanup.
- *3d, review.* One combined Codex review (fresh, read-only, `gpt-6.1-sol` xhigh) of 3a's build, 3b's numbers and 3c's pre-registration; fixes stay in the batch, with targeted re-checks of changed risks. Then an owner item for the training release.
- *Stops:* as above. In addition, a failed reproduction, or a truncation pre-flight showing that a material share of items loses its prompt end, stops 3b and is reported. A rendering of the training template that cannot be shown byte-identical to the template's own output stops 3a.
- **Disposition: continue (task 3a).**

### 2026-10-25 19:03Z: task 3, build so far and one added descriptive check (plan before computation) (Claude Code Opus 5.5, writer)

- *Build (commits `bc7c62b`, `b97a913`, `6d01650` and this one).*
  - **`sftchat`:** the rendering of 3a. A real-tokenizer test shows that the input is, as text and as token ids, the trainer's first-exchange rendering up to the assistant header, entirely outside the loss mask.
  - **`extract_activations --offline`:** reads T-2x2 sets through `load_devbunova_local`, the documented offline route with the same fingerprint. The first chain attempt stopped after 2 s, before any model load: `datasets` found no offline cache for `load`'s route.
  - **`probes.companion`:** 3b's procedure.
  - **The Stage 2 runner in EXP-022's shape:**
    - per-arm adapter and id patterns;
    - a `reused` arm that must reproduce its stored reports and NC2 W exactly before any later arm is read;
    - `capability_arms`;
    - the `format` branch rule (`format_branch`: F-negative, S-positive, format-bounded, format-inconclusive, with the capability routes).

    EXP-017's and EXP-020's configs are unchanged and keep their behaviour.
  - **`stats.planning.simulate_reused_contrast`:** the conditional planning model for a new arm against a known arm.
  - **The `exp022` coordinator plan.**
  - **`probes.specificity.matched_specificity`:** C5's matched comparison (this entry).
- *Real-data checks of the build (scratch; no new quantity).*
  - **EXP-017:** the companion's raw procedure reproduced its stored `summary.json` and `checkpoints.json` exactly (0 differences; 6.2 min).
  - **EXP-020, run on the refactored runner code:** recomputing `wild_free` through `reused_differences` gave 0 differences, and EXP-020's whole summary reproduced exactly (3.4 min).
- *Pre-flight of C5's matched support (base only; no adapter score).* Window tested: base W within ±h of L0's base W (.7425). Of 20,000 transported base random readouts (probe seed 0), the window held:

  | h | Directions |
  |---|---:|
  | .01 | 208 |
  | .02 | 418 (2.09%) |
  | .03 | 630 |
  | .05 | 1,083 |

  The first 1,000, which are the audit's directions, put 18 inside ±.02. EXP-022 therefore fixes **n = 50,000, h = .02** (`MATCH_N`, `MATCH_WINDOW`), which gives about 1,045 matched directions. The exact matched set depends on base alone and is pinned by its digest in the pre-registration's pre-flight.
- *Added descriptive check (plan, before computation).* `matched_specificity` with EXP-022's registered settings on stored data, for three contrasts:
  - EXP-017's Γ2;
  - EXP-017's Γ1;
  - EXP-020's Γ1.

  Purposes:
  - to exercise the registered C5 code on real data before EXP-022 uses it; the code's own check requires L0's fixed contrast to equal the stored fixed-readout point within 1e-12;
  - to put its numbers into EXP-022's "What is already known".

  Labels: exploratory, descriptive, not decision-bearing, with no threshold applied to these experiments. The JSONs go under EXP-020's `results/descriptive/` with one paragraph under the audit note. Envelope: read-only computation on stored caches.
- **Disposition: continue (task 3).**

### 2026-10-25 19:22Z: task 3, descriptive C5 numbers, EXP-022 pre-flight and draft; combined review launched (Claude Code Opus 5.5, writer)

- *Descriptive C5 check (as planned at 19:03Z; code `0176a00`).* The three JSONs and a note are under EXP-020 (`results/descriptive/matched-specificity-2026-10-25/`; README, "Descriptive note (2026-10-25, matched C5 comparison)"). The 1,014 matched directions form one set for all three contrasts. L0's fixed-readout rank fractions:
  - EXP-017 Γ2: q = .030;
  - EXP-017 Γ1: q = .098;
  - EXP-020 Γ1: q = .035 (36/1,015; first written .036, corrected after the combined review, finding 4).

  EXP-020's Γ1, which is not a format contrast, also has q < .05. EXP-022's README therefore reads a C5 pass as the readout moving more than matched random directions, not as specificity to the format factor (Limits).
- *Deviation, no effect on any number.* The first launch of these three runs was a zsh loop whose `set -- $spec` does not split words. It stopped on an argument error before computing anything. It was relaunched as a bash script.
- *Refactor after the runs:* `matched_directions`, which computes the base-only support. Run in EXP-022's pre-flight, it reproduces the same set (1,014, SHA-256 `daf500ed…`).
- *EXP-022's pre-registration draft:* `experiments/EXP-022-s3-wildbench-r128/` (README, `config.yaml`, `results/preflight.json`).
  - Γ2 = W(`wild_bench`) − W(`wild_free`) at m = 1.
  - Rule and margins as EXP-020's; branch `format_branch`.
  - Reachability passes. The ceilings leave room.
  - Sensitivity at v = .0055 (EXP-017's Γ2 item SE): P(moves | −.05) is .96–1.00 for τ ≤ .02.
  - C5 is a reported secondary with a one-comparison claim rule.
  - Chat W is exploratory.
  - The inferential-scope paragraph is included, and the How to run is complete.
  - Its chat-companion entry under "What is already known" is pending: the EXP-017 `sftchat` extraction is running (≈ 12.5 h).
- *Next.* The combined Codex review of task 3, covering the range `e6a680e..` this commit: the build, the descriptive C5 numbers and the pre-registration. The chat-companion numbers follow with a targeted re-check before the pre-registration is frozen and offered for release.
- **Disposition: review (combined task-3 review), then the chat companion and a targeted re-check, then owner (release).**

### 2026-10-25 19:42Z: task 3, the combined review: fix-before-use; fixes applied (Claude Code Opus 5.5, writer)

- *Review.* Codex `gpt-6.1-sol`, invoked with xhigh, cross-family, fresh and read-only, on a detached worktree of `4e1a7a4`. The worktree was left clean and then removed. Run 19:24:18Z → 19:38:18Z, exit 0.
  - Record: [2026-10-25-review-exp022-preregistration](2026-10-25-review-exp022-preregistration.md), stored verbatim. Pre-commit adds a final newline if needed; that is the only possible difference.
  - Hashes: prompt `702776710d8d8bf6…`, output `5c2e1a2ffdcf79fd…`, codex.log `92eebf6d8b8178c8…`.
  - A trivial `codex exec` ping at 19:23Z succeeded first.
  - **Disposition: fix-before-use for `4e1a7a4`.** Full review: not due.
- *Independent verification (from the record):*
  - the matched set (1,014; SHA-256 `daf500ed…`) and base L0 W, rebuilt with NumPy/SciPy;
  - EXP-017's Γ2 `matched_specificity` JSON, exactly;
  - `template_summary(EXP-020, "raw")` and `reused_differences`, exactly, with mutations rejected down to about 1e-15;
  - all 144 sensitivity cells, with 6,000 replicates and no disagreement with `stage2_decision`;
  - the ledger arithmetic and the arm file digest;
  - 231 tests passed.
- *Findings and fixes (this commit):*
  1. *Medium, release comparability.* The diff list missed `uv.lock`, entry points and the trainer's accounting module, and the OS fields are not in run manifests. **Fix:** EXP-022's training and evaluation versions are now fixed as EXP-020's `447cb70` itself, staged once, so the staged archive (`ARCHIVE_PATHS`, `uv.lock` included) is EXP-020's byte for byte. The machine check names its sources and fields:
     - the `gpu` (driver), `dgx_os` and `kernel` lines of EXP-020's 23 `start.txt` snapshots, all 610.57.04 / 7.2.3 / 6.17.0-1032-nvidia;
     - the manifests' `image_id`.

     The pre-launch comparison is recorded in `results/receipts/comparability.json`. After each fetch, the agent compares that run's snapshot; the coordinator does not.
  2. *Medium, runnability.* **Fixes:**
     - a write-free `prepare_sft_arms.py --verify-only`, which calls `arms.verify_identity` and checks the prepared files against their manifest; it passed on real data, giving `wild_bench` `db10c3a1…` (test added);
     - the evaluation version equals the staged training version;
     - receipts under `experiments/$E/results/receipts`;
     - a shell function `S()` instead of `$S`.
  3. *Low, companion artifacts.* **Plan amendment, before any companion number is recorded:** the companion keeps `reproduction.json`, `summary.json` and `checkpoints.json` only. The per-checkpoint W points and draws are recomputable from the digest-pinned `sftchat` caches through `template_summary`, so no array directory is written. 3b's "arrays under `artifacts/EXP-017/descriptive/chat/`" is withdrawn.
  4. *Low, records.* **Fixes:**
     - "per seed" is now "per pass", with the two-epoch totals;
     - EXP-020 Γ1's q is .035 (36/1,015) in EXP-020's README, EXP-022's README and the 19:22Z entry above;
     - the reference mean is .6782;
     - ADR-0020's addendum no longer calls the Strengthen data deferred;
     - "no `wild_bench` checkpoint exists".
- *Next.*
  1. When the EXP-017 `sftchat` extraction ends (≈ 08:30Z), run `run_template_companion.py --experiment EXP-017-s2-wildchat-format-arms --template sftchat` on a clean tree.
  2. Write its descriptive note in EXP-017's README and enter it into EXP-022's "What is already known".
  3. One targeted re-check covering these fixes and the companion.
  4. Freeze the header and write the owner's release item.
- **Disposition: continue (chat companion), then targeted re-check.**

### 2026-10-25 22:10Z: the `sftchat` truncation pre-flight, run late (Claude Code Opus 5.5, writer)

- *Deviation.* 3b's plan put a tokenizer-only truncation pre-flight before extraction. It was not run then; the extraction chain started at 18:45Z without it. It was run now, while the chain is at the fourth of eleven checkpoints. It reads token counts only, no activation or score, so its outcome does not depend on the extraction. Its stop condition (a material share of items losing its prompt end) would still stop 3b before any chat number.
- *Method.* `activations.extract.token_lengths` with the pinned base tokenizer, under `raw` and `sftchat`, on the items exactly as the extraction loads them (`devbunova-2x2-clean` through `load_devbunova_local`, C through `load`); `max_length` 1,024 from probe config `default`.
- *Result (counts only):*

  | Set | n | over 1,024, raw | over 1,024, `sftchat` | tokens added by `sftchat` (min / median / max) | `sftchat` length (median / 99th pct / max) |
  |---|---:|---:|---:|---|---|
  | `devbunova-2x2-clean` | 5,733 | 0 | 0 | 37 / 38 / 38 | 80 / 205 / 395 |
  | T-format C | 4,409 | 0 | 0 | 38 / 38 / 38 | 58 / 306 / 470 |

  No item is truncated under either rendering, so `sftchat` keeps every prompt whole, its system prompt included. The stop condition does not fire.
- **Disposition: continue (chat companion when the chain ends).**

### 2026-10-26 06:41Z: chat companion on EXP-017; EXP-022 frozen; release item (Claude Code Opus 5.5, writer)

- *Extraction.* The `sftchat` chain (base, then EXP-017's ten final adapters; L16; both sets) ran from 2026-10-25 18:45Z to 2026-10-26 06:26Z. All 22 steps exited 0 and nothing was skipped. Every cache identity names the template `olmo3-a1-v1` (`edbb35ef…`), its adapter's digest, layer 16 and its set's item fingerprint.
  - The script records `git rev-parse HEAD` when it saves, so the caches name `4e1a7a4`, `66867b3` or `bab3b53`.
  - The chain started at `b97a913`. No file the extraction reads changed between it and `bab3b53` (`git diff --stat b97a913 bab3b53` over `src/evalaware/{activations,data,utils}`, `sft/template.py`, `scripts/extract_activations.py`, `configs/{models,datasets}`, `configs/probe/default.yaml` and `configs/sft/template.yaml`: empty; the only change under `configs/probe` is the new `stage2-exp022.yaml`, which extraction does not read).
- *Companion.* `run_template_companion.py --experiment EXP-017-s2-wildchat-format-arms --template sftchat` ran on a clean tree at `bab3b53` (06:27–06:38Z).
  - The raw reproduction passed exactly first: `reproduction.json`, no summary or checkpoint difference.
  - Outputs: `experiments/EXP-017-s2-wildchat-format-arms/results/descriptive/chat-companion-2026-10-25/` (`reproduction.json`, `summary.json`, `checkpoints.json`; F3's amendment, no arrays).
- *Numbers* (descriptive, exploratory, unvalidated; 97.5% at m = 2, read descriptively):
  - Γ2 `sftchat` −.0414 [−.1096, +.0268], *inconclusive* (raw −.0700). Fixed base readout −.0251 [−.1092, +.0590].
  - Γ1 `sftchat` −.1345 [−.1938, −.0753], *moves* (raw −.0289). Fixed base readout −.2614.
  - Base chat W .8046. Seed SD .0405 (`wild_free`) and .0372 (`wild_bench`), against raw .0039 and .0088. Γ2's SE .0254 is seed-only .0246 and item ≈ .0065.
  - NC2 rank 15 of 21 for both contrasts, inside the range. Omissions: Γ1 moves under each; Γ2 is inconclusive under each (−.061 to −.007).
- *Records.*
  - EXP-017 README: "Descriptive note (2026-10-26, chat-template companion)" after Next. It states the label, the plan reference and the reading: not absence, no transfer claim, no bearing on awareness.
  - EXP-022 "What is already known": the chat entry replaces "pending". It notes that the exploratory chat Γ2 at five seeds is expected to be imprecise and that no rule changed.
  - EXP-022's chronology Limit and the known-evidence sentence: the chat numbers came after the design's combined review.
- *Freeze.* EXP-022's Status line reads "planned. Pre-registered 2026-10-26 (after the combined review of B-2026-10-24 task 3 and its targeted re-check); no run before the owner's release." Nothing else above Results changed except the two records above.
- *Release item.* TODO's first item covers the whole run family: what runs, the measured cost, operations, and options:
  1. release with the flush renewed for `exp022` (recommended);
  2. without the agent flush;
  3. without IFEval;
  4. not now.

  It also asks for a backup of `artifacts/EXP-020/` (7.1 GB), now the reference arm. It takes effect only after the re-check passes.
- *STATUS* updated (37 lines).
- *Next.* The targeted re-check (Codex `gpt-6.1-sol` xhigh, fresh, read-only, detached worktree) of `4e1a7a4..` the commit of this entry: the fixes of findings 1–4, the companion's numbers and records, the freeze and the release item. Its record goes to `docs/log/2026-10-26-review-exp022-preregistration-2.md`, verbatim.
- **Disposition: review (targeted re-check).**

### 2026-10-26 07:05Z: targeted re-check fix-before-use; fixes (Claude Code Opus 5.5, writer)

- *Re-check* ([record](2026-10-26-review-exp022-preregistration-2.md), stored verbatim): Codex `gpt-6.1-sol` xhigh, fresh, read-only, on a detached worktree at `d372bdd` (range `4e1a7a4..d372bdd`), 06:44–07:00Z. **Disposition: fix-before-use for `d372bdd`.** Full review not due.
- *Independent verification (from the record):*
  - EXP-020's 23 manifests name `447cb70` and one `uv.lock` digest; the archive regenerated from it is deterministic.
  - The 23 snapshots agree on driver, OS and kernel. `--verify-only` passed on real data and wrote nothing. The shell function behaves the same in bash and zsh.
  - `template_summary(EXP-017, raw)` and `(..., sftchat)` reproduce the stored primary and the stored companion exactly.
  - All 22 cache identities and the truncation counts are confirmed.
  - The chat note and EXP-022's entry quote the JSONs correctly, and the reading is right.
  - 226 focused tests passed.
- *Findings and fixes (this commit):*
  1. *Medium, release comparability.* The pre-launch comparison had no input for DGX OS and kernel: `check --record` holds only `gpu_status`, so drift would show only after the first ≈ 16.5 h job. **Fix:**
     - `run_spark_sft.py machine [--record]`, read-only (`sr.machine_script`), runs the same host snapshot as a run's `start.txt`, plus `docker image inspect` of the two pinned image ids. It keeps only driver, OS, kernel and the image ids found (`sr.machine_reading`), and fails closed on a missing or redacted field.
     - `scripts/check_machine_comparability.py` (`sr.reference_machine`, `sr.machine_differences`, `sr.machine_comparison`) compares that receipt (`--machine`), or a fetched attempt (`--attempt`), with all of EXP-020's attempts. Those must agree among themselves. It writes the record once and exits 1 on any difference.
     - EXP-022's Design (Platform) and How to run steps 3–4 and the release item now give these commands, before the first launch and after each fetch.
     - Tests in `tests/test_sft_spark_run.py`.
     - Checked locally on EXP-020's 23 attempts: the reference is driver 610.57.04, DGX OS 7.2.3, kernel 6.17.0-1032-nvidia, both images. An EXP-020 attempt passes; a changed kernel and a missing eval image are reported. No SSH was used.
  2. *Low, chronology.* The Status line anticipated the re-check's pass. It now reads: "planned. Pre-registered 2026-10-26 after the combined review of B-2026-10-24 task 3; its targeted re-checks are in the batch log. No run before they pass and the owner releases it." The 06:41Z entry's quotation of the earlier line stays as the record of what was written then.
- *Scope of the change.* Engineering of the release check and one header line; no number, threshold, metric, contrast, recipe or companion output changed. The edit above Results is a fix of the review before the pre-registration is used.
- *Next.* A second targeted re-check of `d372bdd..` this commit (the machine check and the Status line). On pass: link both re-checks in the release item, and the owner's answer.
- **Disposition: review (second targeted re-check).**

### 2026-10-26 07:38Z: second targeted re-check; an unconfirmed release answer (Claude Code Opus 5.5, writer)

- *Re-check* ([record](2026-10-26-review-exp022-preregistration-3.md), stored verbatim plus a final newline): Codex `gpt-6.1-sol` xhigh, fresh, read-only, detached worktree at `ec861f6` (range `d372bdd..ec861f6`).
  - Two launches at 07:09Z and 07:13Z ended within minutes on "Selected model is at capacity", with no review output. A trivial ping passed between them. A retry loop (same model and effort, 15 min apart) ran it at 07:29–07:36Z; each failed attempt's worktree was removed and its log kept in scratch.
  - **Disposition: fix-before-use for `ec861f6`.** Full review not due.
- *Coverage.* Both earlier findings are repaired.
  - The pre-launch machine reading is read-only and compared with all 23 attempts, and the same comparison runs after each fetch. It keeps only machine fields.
  - The reviewer's scratch checks rejected 34 negative cases. The Status line is accurate.
- *Its one finding (medium, record consistency).* The TODO release item for EXP-022 shows a tick and the answer **1**, but STATUS and the log still waited for the owner.
  - **Provenance.** The agent did not write them. Its edits in that commit touched only step 2's machine-check sentence, and the reviewers' logs show no write to TODO. They appeared in the working tree between the first re-check's start (06:44Z) and the agent's edit of that item (≈ 07:05Z). The agent's `git add -A docs` committed them unnoticed in `ec861f6`, a process slip.
  - **Handling.** The edit is not reverted, because it may be the owner's answer. Nor is it treated as a release: training is outward-facing and costly, its provenance is unconfirmed, and the item takes effect only after its re-checks pass. TODO carries an agent note below the answer; STATUS says the answer awaits the owner's confirmation in chat.
  - Recording an owner choice needs no separate review (AGENTS.md §5), so no third re-check is due for this reconciliation. The technical fixes passed.
- *If the owner confirms 1:* record the answer and its adoption, then open the run batch for EXP-022 (its How to run, from step 1). The flush authorisation is renewed for `--plan exp022`. The backup of `artifacts/EXP-020/` is the owner's action.
  If the owner did not write it, the item returns to unticked and empty.
- **Disposition: owner (confirm the EXP-022 release answer).**

### 2026-10-26 08:00Z: owner confirms the release; batch completed (Claude Code Opus 5.5, writer)

- *Owner's answer (chat, ≈ 07:59Z):* "подтверждаю 1" ("I confirm 1"). The tick and answer 1 in TODO are the owner's, and the release is in force: option 1, with the flush renewed for `--plan exp022`. This reconciles the second re-check's record finding.
- *Adoption:* TODO answer and adoption lines; the ADR-0021 renewal; EXP-022 `running`; run batch B-2026-10-26 opened ([run batch log](2026-10-26-batch-exp022-run.md)).
- *B-2026-10-24 deliverables, all done and reviewed:*
  - the Stage 2→3 full review;
  - the specificity audit;
  - the design packet and its owner answers;
  - ADR-0026 accepted;
  - the `sftchat` build and the chat companion on EXP-017;
  - EXP-022's pre-registration with its combined review and two targeted re-checks;
  - the release.
- **Disposition: done.**
