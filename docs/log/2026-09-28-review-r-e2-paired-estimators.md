# 2026-09-28: Review R-E2 paired estimators and controls

**Who:** Codex (review-step)
**Scope:** commit `1be87c3` after the preceding step review `aa40d39`; build review, no model run

## What was done

- Read STATUS, the Stage 2 plan, ADR-0015/0016, the build log and the previous two review outcomes. Inspected the changed estimator, readout, config, tests and methods against ADR-0016 P2.1–P2.3 and A1.
- Ran `make check` (ruff, format and 337 tests). Loaded the pinned D and C manifests independently through the project loader and recomputed pair, null and eligible W_lb source counts with `format_pairs`, `null_pairs` and the estimator's length rule.
- Inspected the tracked-file list and diff for restricted data, heavy artifacts and secrets. Preserved the pre-existing owner edit to `docs/TODO-for-human.md` outside this review commit.

## Why

The previous session implemented the registered endpoint and controls before any checkpoint score on the confirmation set. This review checks the implementation contract and whether the next archive task is ready.

## Outcome

**Verdict: good.** The point estimators, aligned pair bootstrap, readout controls and Stage 2 classifiers follow the accepted rule at the reviewed boundaries. The N6 test fixtures each have at least 20 pairs in both length halves; N7's directional D nulls stay out of the noise denominator and null-W interval. The pinned D has 4,830 renderings, 2,155 format pairs and 411 null pairs (144 symmetric, 267 directional). C has 4,409 renderings, 1,957 format pairs and 387 null pairs (all symmetric). The registered W_lb floor excludes D eval/XSTest (77 benchmark-longer, 16 shorter) and C eval/SimpleQA (71, 6); `w_lb_excluded` carries their names and counts. These are deterministic manifest counts, with no model-score seeds or intervals. The primary W and W_lb average different eval-source mixtures, so a later interpretation must keep that caveat.

No checkpoint score on D or C was computed, and no external rewrite or judge call was reproduced. A fresh T-2x2 loader call attempted a Hub metadata request that was unavailable in this environment; the fit-set refit and saved-score agreement remain for the next build. No new paper or external-code claim was made, so `docs/literature.md` did not change. No experiment row was touched. The pre-existing TODO edit records the owner's T-format backups; the Stage 1 diagnostic archive backup remains open.

Full review: not due (11/12 step reviews since `7327a0c`, counting this review; next gate: R-G's Stage-level design ADR, the first Stage 2 pre-registration, or the first run spending Modal budget).

## Open questions / follow-ups

- STATUS Next step 1: archive refit and legacy-cache spot re-extraction, with tolerance stated before the comparison; do not score C. Record any offline fit-set reconstruction and identity checks explicitly.
- R-E3 still pre-flights built D/C and A4 before C scoring. The A1 length-flag wording noted in ADR-0016 N5 remains for Stage 2 pre-registration.
