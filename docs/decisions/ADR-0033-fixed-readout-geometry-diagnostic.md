# ADR-0033: Fixed-readout radial/angular geometry diagnostic

**Date:** 2026-11-02
**Status:** accepted (coordinator's bounded choice under owner delegation ADR-0031; fresh pre-use gate required)

## Context and question

EXP-023 retains negative trained-minus-base W/gap changes with a fixed readout, pair-micro weights and continuous gaps. Refitting, the registered weighting and win binarisation are each insufficient as sole explanations on spent C. EXP-028 separates supplied-label information from instructed action failure but does not explain historical W. All these results are known design evidence, not new validation.

Question: do negative fixed-readout W changes persist after removing per-item activation magnitude, and how do the fixed raw pair gaps split into directional and radial terms under two predefined origins? Neither operation is an adopted awareness correction or identifies a training mechanism.

## Fixed design and accounting

Use only the 11 existing raw L16/last-token C caches and frozen base L0 direction/bias from EXP-022's saved primary output; base plus five seeds per arm. Reproduce all original saved reports/draws/summary fields with existing code, and EXP-023's fixed/macro W and gap tables exactly before new geometry. Validate cache identity and reproduce each cache's fixed scores within the existing archive tolerance 1e-5; new quantities use saved projections, not numerically perturbed recomputations.

Fix BOTH origins: zero and the mean of all existing base fit-set (`devbunova-2x2-clean`) L16 states, calculated without labels or C. Freeze selected feature hashes, base-fit origin hash/source identity and config before new scores. No C-based centering, fitting, layer/coordinate/sign/normalisation search or candidate selection.

For fixed unit direction q, bias b, saved score s and origin mu, let r=||x-mu|| and a=(s-b-q.mu)/r. Positive norms are mandatory; zero/nonfinite norm stops, no arbitrary epsilon. For each benchmark/free pair:

`g = s_b-s_f = mean(r)*(a_b-a_f) + mean(a)*(r_b-r_f) = angular + radial`.

Check this identity at every pair and weighted point/bootstrap draw (absolute tolerance 1e-10). Saved float32 score rounding is retained in projections; differences within archive tolerance are not treated as new effects. Bias is removed before normalisation. A common score/bias shift must not create a normalised effect.

Report exactly ten scalar families: raw W/gap reproduction and, for each origin, normalised W, normalised gap, angular raw-unit gap and radial raw-unit gap. Use registered source/label macro weights, shared source-stratified 1,000 item draws/seed 0, item intervals for base/checkpoints and unchanged seed-plus-item Welch algebra for five-seed arm means/all three contrasts. All intervals are exploratory 95%, unadjusted and dependent. Component points/draws add; confidence endpoints need not add. Normalised magnitudes are not compared numerically with raw magnitudes.

## Rule, interpretation and resources

Complete/report the whole finite panel or stop on source/reproduction/config/numerical/identity/resource failure. No sign-based winner, endpoint/awareness/absence/equivalence cutoff, training-origin inference or automatic validation/SFT. If the sign changes, report sensitivity rather than declaring a corrected metric; if it persists, scope exclusion to these two normalisations. Radial/angular allocation is origin dependent and descriptive, not a causal share. Removing radius may remove valid signal; common translations leave raw W unchanged but affect zero-origin normalisation, motivating the second fixed origin.

Separate EXP-029, ≤3,600 local CPU seconds for build/gates/admission/compute/checks, ≤5 MB new artifacts, zero downloads/neural forwards/refits/new inputs/remote/SFT/validation. Reserve 600 CPU seconds for build/gates/checks and keep ≤3,000 for the guarded run, reducing allowance if measured reservation is exceeded. Read only the selected cache cell; other layers remain unopened. Existing adapter files may be read/hash-verified for cache identity, never loaded into a neural model. Their measured bytes and selected-cell sizes are in the experiment; no Hub/download is required.

One fresh OpenAI `gpt-6.1-sol` / high combined full/design/numerical-integration review after build/source freeze and before new geometry scores. Start without worker history/personal memory and independently verify projection/bias/origin/unit/accounting/resampling/old reproduction. Targeted changed-risk repair only if needed. Self-check all outputs; no routine exploratory-result review or new owner prompt.
