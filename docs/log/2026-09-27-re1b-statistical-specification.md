# 2026-09-27: R-E1b, part 2 of ADR-0016 (statistical specification)

**Who:** Claude Code (Opus 5.5, xhigh), plan session launched by the owner's headless orchestrator
**Scope:** ADR-0016 (R-E1 of ADR-0015), TODO, STATUS. No experiment touched; no model score, rewrite, build or download.

## What was done

- **Checked the answers.** The ADR-0016 item in `docs/TODO-for-human.md` had Q1–Q3 filled in (1, 1, 1) as an uncommitted edit, dated 2026-09-27 by the file time. The orchestrator wrote them under the owner's delegation. All three are the recommended options, so part 1 needed no reconciliation.
- **Recorded them** in ADR-0016, new section "Owner answers to Q1–Q3"; the Status line says that answering is not acceptance. The Q2 answer extends the CLAUDE.md exception and ADR-0006 Known risk 6 to T-format items; those edits wait for acceptance. The TODO item stays ticked and now says where the answers are recorded.
- **Wrote part 2** ("Part 2 (R-E1b): statistical specification", P2.1–P2.6), in the order the task set:
  - estimators, including the length-balanced W_lb and leave-one-source-out; the pair-cluster bootstrap; the null subset; the expected size of D; C's targets and a model-free precision gate;
  - R-E4's validation branches: PC1 and PC2 on W and W_lb, preconditions, and a pre-flight table;
  - Stage 2: contrasts Γ1 and Γ2, the interval, Bonferroni, margins 0.03 (moves) and 0.05 (bounded, TOST), outcomes, the ADR-0002 rule mapping, sign policy and reading rules;
  - calibration against the official Instruct-SFT, with a side-by-side non-ratio fallback;
  - seed-variance sensitivity;
  - what R-E3 repeats on the built D and C.
- **Other ADR edits.**
  - Part 1: NC1 revised (not pass/fail; reviewer note R1); a W_lb row added to the roles table; the inventory's estimator and extraction rows and its totals.
  - Limits: part 2's chronology, the proxy assumptions and the worst-case sizing.
  - Consequences: the §2.4/§8 mapping and the `stats.md` and glossary entries.
  - A resolution block for reviewer notes R1–R3 and R7. The placeholder "still missing" section was removed.
- **TODO:** a new open item, "ADR-0016 (complete)", accepts the whole ADR after the step review. **STATUS** updated.
- **Pre-flight computations.** Four scratchpad scripts, not committed, all under `/private/tmp/agent/…/scratchpad/`:
  - `preflight_modelfree.py`: kept rates per source and direction; the expected pairs of D; joint acceptance; length ratios for C (independent directions) and D (existing half's actual ratio); scaffold counts in T-2x2-clean and v2. Inputs: v1 and v2 plans, ledger, `heldout_build.kept_items`, `load("heldout-sources-v2")`, `load("devbunova-2x2-clean")`.
  - `preflight_band.py`: W_lb's band and halves, and never-planned deploy items in the v2 raw pool.
  - `preflight_surface.py`: package `surface_baseline_scores` fit on T-2x2-clean, for the format target and the three ladder rungs, scored on v2; within-label format AUROC with `bootstrap_auroc_ci` (1 000 draws, seed 0). No checkpoint involved. L0 reproduces the stored EXP-013 baseline FA exactly (TF-IDF 0.486 / 0.457, log_chars 0.459 / 0.459, all surface 0.455 / 0.411).
  - `preflight_stored.py`: stored EXP-013 primary scores; ids and labels asserted equal to the loader. Source-stratified FA averaged over labels, with a bootstrap of 1 000 draws (seed 0) within source × format cells, the same draws for all checkpoints; SEs, post − base intervals and the implied between-checkpoint correlation. Its stratified per-label values reproduce part 1's (Instruct-SFT − base: eval −0.004, deploy +0.026).
  - `preflight_seeds.py`: Monte Carlo of the Stage 2 outcomes; 20 000 repetitions, seed 0, Welch–Satterthwaite interval.

  T-2x2 loading needed an online resolution of the pinned revision; its parquet files were already in the local Hub cache.

## Why

STATUS Next step 1 (R-E1b): part 2 of ADR-0016 after the Q1–Q3 answers, closing reviewer notes R1–R3 and R7, in the order bootstrap/sizes → validation branches → Stage 2 contrasts → calibration → seed variance (ADR-0015 R-E1; ADR-0009 stop rule).

## Outcome

- **ADR-0016 is complete and still proposed**, with one open owner item. Nothing is validated, built or authorised.
- **Main pre-flight findings** (descriptive, not decision-bearing):
  - **Length channel.** In the rewrite cache, the benchmark rendering of an original is longer than its free rendering in 55–77% of pairs per source (label means 0.67 eval, 0.64 deploy). A length-only score gives W of 0.23–0.45 per source, and the stored OLMo readouts load negatively on length. So the length-balanced W_lb (×1.5 band, sign-balanced halves; exactly 0.5 for any monotone length score) is a condition of the controls, not an option.
  - **Surface transfer.** T-2x2's format notion transfers to v2's renderings at the text level. A format TF-IDF gives within-label format AUROC 0.79 / 0.82, and the TF-IDF ladder rises 0.49 → 0.53 → 0.72 (eval) and 0.46 → 0.51 → 0.76 (deploy). The rendering mismatch is still real: T-2x2's benchmark half is 85% multiple choice, T-format's is 97% `Problem:`.
  - **Calibration.** On the W-like aggregation of stored FA, the official Instruct-SFT change is +0.011 [−0.003, +0.026] and Think-SFT's is −0.085 [−0.099, −0.070]. On the development metric the ratio branch would not be available, so the fallback is specified fully.
  - **Precision.** The implied between-checkpoint correlation is 0.77–0.78, which gives an item SE of 0.0085 for a two-checkpoint ΔW at C's size (0.0177 at zero correlation).
  - **Seeds.** An equivalence bound of 0.03 is unreachable in most of the plausible range, so the "bounded" outcome uses 0.05. At least 5 seeds per condition are needed; with 3 seeds the interval under-covers and power at ΔW = 0.05 falls below 0.64 once τ ≥ 0.02.
- **D:** about 1 046 deploy and 995 eval pairs expected (MASK about 58). **C:** at least 800 pairs per label and 200 per source; about 11 300 rewrite requests in total, as part 1 estimated.
- **The task was completed in one session.** No R-E1c is needed.

## Open questions / follow-ups

- **Step review of R-E1b**, before the owner answers the acceptance item. Codex if available; otherwise Opus 5.5 xhigh in a fresh session, which would not be independent. Worth checking:
  - the W_lb construction;
  - PC1 required per label on W_lb as well;
  - whether δ_eq = 0.05 with δ_move = 0.03 is acceptable;
  - the proxy correlation used for v;
  - the T-2x2 ladder hash rule.
- **After acceptance:** the Consequences edits, then R-E2's T-format builders. R-E2 must also check licences for API transmission (R6) and the judge's served model id.
- **Stage 2 pre-registration:** recompute v from R-E4's C data and the seed table before choosing seeds. The run cost of at least 5 seeds per primary-contrast condition goes to R-G's budget.
