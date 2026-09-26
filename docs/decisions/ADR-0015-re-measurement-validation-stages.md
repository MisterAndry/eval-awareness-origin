# ADR-0015: Separate R-E's design proposal from measurement validation and pilot readiness

**Date:** 2026-09-26
**Status:** accepted 2026-09-26 (option 1, owner item in `docs/TODO-for-human.md`; answered by the orchestrating Claude Code session under the owner's delegation of TODO decisions). It stages ADR-0012's R-E session; see "Adoption edits"

## Context

The [full review of `9710acb..7fe6fdc`](../log/2026-09-26-review-research-reframe-to-re.md) reproduces the Stage 1 decision. ADR-0014's choices (a) 1 and (b) 1 remain the accepted route: diagnostic scorers, exploratory H-dose, and a restricted format-sensitivity pilot. This proposal neither reopens those choices nor changes a frozen threshold or result.

R-E currently means two different deliverables. ADR-0012 defines one plan session, complete when a proposed Stage 2 design ADR and TODO item exist. ADR-0014 also asks R-E to validate the endpoint and any future dose scorer. The latter requires an independent data identity, a fixed measurement protocol, implementation, pre-registration and a run. No such validation result or training-seed variance estimate exists. The review's artifact reproduction cannot supply them.

The remaining endpoint choices are substantive. A label AUROC on format-balanced data does not measure a controlled format response, and a single Bench-Deploy rate does not separate format response from general score/threshold drift. The final v2 manifest has no paired formats of one original item. Its scores are development evidence. R-E must specify the input-format contrast separately from R-G's training-format treatment, including what is fixed or refit in each checkpoint's scorer. An endpoint scorer and a pre-training-data dose scorer have different validation targets; validating one does not validate the other.

## Options considered

1. **Stage R-E explicitly (recommended).** Use the sequence below, allowing several build sessions where dependencies require them. The next session proposes the measurement/Reframe design; it cannot announce a validated instrument. This exposes the acceptance and validation gates now and prevents a proposal's completion from being read as permission for the paid pilot. It adds explicit work records, not a requirement to run every Stage 1 secondary experiment.
2. **Keep R-E as one proposal-only session.** Preserve ADR-0012's narrow completion criterion and make that ADR assign separately named build, validation and readiness tasks before their first use. The next session is smaller, but the implementation schedule remains unresolved until that proposal is accepted. R-E must say "design proposed, validation pending"; all accepted validation and Stage 2 prerequisites remain binding. This option cannot deliver a validated endpoint in one session either.

Neither option chooses an endpoint, data source, model, rewriting model, threshold, seed count or budget. Neither requires confirmatory H-dose to succeed before the format pilot can proceed: it remains exploratory until both its measurement and identification requirements succeed.

## Decision

**Option 1, accepted 2026-09-26** (`docs/TODO-for-human.md`, item "ADR-0015"). The answer was written by the orchestrating Claude Code session (Opus 5.5) under the owner's delegation of TODO decisions for this run of sessions; its stated reason is explicit validation gates before any paid pilot, as both reviews recommend. R-E is the staged sequence R-E1 to R-E5 below. ADR-0012/0014's scientific requirements are unchanged; this decision changes only when and in which session type they are met. It chooses no endpoint, data set, model, rewriter, threshold, seed count or budget.

### Adoption edits (2026-09-26)

- **ADR-0012:** its Status line and its R-E bullet under "Sessions, in order" point here. R-E's original "Done when" (a proposed design ADR and a TODO item) is now R-E1's gate, not the end of R-E.
- **Research plan:** readiness pointers in the Stage 1 decision notice, §2.3 (primary endpoint) and §4 (prerequisites). §1.5 and §8 are not edited.
- **STATUS:** Next step 1 is R-E1.

## Sequence under option 1 (accepted 2026-09-26)

| Session | Deliverable and completion gate |
|---|---|
| **R-E1 — plan: measurement/Reframe proposal** | One proposed design ADR explicitly combines the Reframe ADR of §1.5(B) with the measurement design, or names a separate Reframe ADR and its boundary. Specify the construct, candidate roles and one primary estimand; distinguish input-format response within a checkpoint from the training-condition contrast of that response. Specify fixed versus refit readouts, orientation, source weights, raw/chat rendering, input unit, context/truncation, rate calibration where applicable, paired content or a justified matched/randomised design, and independent validation. Include positive and negative controls, margins, all success/failure/inconclusive branches, multiplicity, common-metric calibration or a non-ratio fallback, and a seed-variance sensitivity plan. Inventory missing data/code/access and propose costs. Use existing scores only as labelled development evidence; no new model-under-test scores. Owner acceptance precedes dependent builds. |
| **R-E2 — approved measurement builds (one task per session)** | Build the agreed data/loader, score/readout, calibration and inference tools; test numerical functions, preserve exact identities and separate fit, development/calibration and untouched confirmation groups/sources. Smoke-test only the approved engineering scope. If Needham is selected, pin its revision, subset, rendering and generator/scaffold controls and implement its loader. Do not automatically run EXP-007/008 or all checkpoints. A new test identity is a new version, never a modification of v2. |
| **R-E3 — plan: validation pre-registration** | Reserve the validation EXP, write its README/config, complete the code/tests it needs, and pass model-free headroom, pair-count, nuisance and decision-rule pre-flight. Freeze the candidate selection, sign, scale, calibration, margin, success rule and data partitions before confirmation scores are read. Pin costs/download sizes if downloads are needed. A missing prerequisite keeps this session incomplete; no run-ready claim. |
| **R-E4 — run: independent validation** | Run the frozen protocol without code changes. Record whether the intended format response and controls meet the registered sensitivity/validation requirements. Failure or an inconclusive result returns to a new design/version; it is not a negative finding about SFT or awareness. Do not retune on the confirmation data and call it independent. |
| **R-E5 — design close-out/readiness** | Record the validation branch and the accepted endpoint's exact version. Map Stage 2/3 decisions, control comparisons and calibration to that endpoint; do not choose new scientific margins from the confirmation outcome. Any substantive redesign needs a new proposal and fresh confirmation. Resolve seed power through the pre-specified variance range or a separately registered variance study; do not infer it from item intervals. Stage 2 still waits for accepted R-G, completed R-F and the relevant implementation/smoke tasks. |

A proposal session is feasible; elapsed time for the complete sequence cannot be estimated responsibly before R-E1 chooses the data, readout and any extraction/download requirement. The sequence is not a promise of five sessions: independent builds or a failed validation can add sessions. R-F/R-G planning may use the proposed interface, but neither may assume an unvalidated endpoint has passed. No training to estimate variance is authorised here.

## Consequences

- On acceptance, update ADR-0012's session boundary and the research plan's readiness pointers to the selected schedule. Its R-E/R-F/R-G acceptance conditions remain; Stage 1 §1.5 and all historical thresholds stay intact.
- R-E3's pre-flight treats historical AUROC margins as historical units. A rate difference, paired rank statistic or score contrast does not inherit them by renaming the dependent variable. Positive-control sensitivity and an unsuitable official-SFT denominator have explicit stop/alternative branches.
- Validation independence is defined relative to the whole development process: scorer selection, threshold calibration, source choices and content/rewrite relatives, not merely a new split of already-inspected scores. A new test identity also enters the SFT exclusion lists before affected training-data builds.
- H-dose gets a separate optional measurement work package if R-E1 retains it. R-G must distinguish association from independently varied dose. It cannot promote a dose regression to confirmatory evidence merely because the factorial interaction is strong.
- Archive readiness is a separate build before a scorer's first new use. Inventory fitted probe vectors/intercepts, text transforms/vocabulary, baseline parameters, encoder/tokenizer revisions, environment and cache identities. Validate restored/refitted outputs against saved scores with a stated tolerance. The existing files support score reproduction, not a demonstrated byte-identical fitted-object archive. Do not describe refitted objects as the original serialized objects.
- Add a backup action for the owner covering activation caches with sidecars/bindings and experiment score arrays. This proposal does not choose a backup destination, upload restricted data, serialize new objects, start a validation experiment or authorise spending.

## What is already known and limits

All Stage 1 scores and the previous reviews are known development evidence; the review log records this session's exact reproduction coverage. Existing semantic LPO fold score arrays were not saved, so their bootstrap intervals cannot be regenerated from those arrays alone. The review did regenerate the TF-IDF folds and surface residual intervals and independently verified the necessary AUROC failure for every LPO veto. No new outcome or margin is selected here. The accepted format pilot may still fail measurement validation; scheduling its prerequisites does not guarantee that a usable endpoint exists.
