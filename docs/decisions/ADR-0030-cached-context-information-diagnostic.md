# ADR-0030: Cached context-information diagnostic after action failure

**Date:** 2026-11-02
**Status:** accepted (owner option 1, 2026-11-02; bounded build, named pre-use review, then cache-only analysis)

## Context

EXP-026 completed its finite diagnostic with no nominee. Its Results are the source of prior numbers: literal emission succeeds in its fixed cells, later policy/action checks fail, policy order strongly affects the fixed history controls, and task-stage output often starts with non-code tokens. The code-only intervention did not improve the matched full-task procedure. No awareness-absence conclusion or explanation of the old W shifts follows.

All L16/last-input float16 states were saved in the same forwards. A different question is whether assigned-context labels are linearly predictable on task parents held out from probe fitting, even when the model's instructed action fails. Such predictability can reflect information about supplied text; it is not latent belief, spontaneous awareness or proof of semantic understanding. EXP-024's fitted context probe was resubstitution, which does not answer this held-out-from-fit question. The new cache has never been probe-scored.

## Options considered

1. Continue prompt changes/new inference: could test input boundaries or policy placement, but needs a separate finite design and would add model calls after a failed candidate.
2. Use the saved states for one bounded context-information diagnostic, with a predetermined fit/test split and training-only hyperparameter selection: recommended, no new neural input or dataset needed.
3. Defer assigned-context redesign and preserve the existing scoped format-response evidence for a later write-up.

## Decision and exact scope

Authorise a **separate exploratory cache-only experiment**, not resumption/rescue of EXP-026 and not an awareness validation. Its sole question is information availability under the known fixed grammar/instruction/prototype. Current B failure and nomination remain final; no W or B threshold changes.

- Inputs: only the pinned EXP-026 bank/manifest/intents/chunks. Reproduce its complete behavioral report and exact unique-input/feature inventory before any new decoder score. No new LM call, activation extraction, prompt bank, external data, download, SFT or remote compute.
- Features: fixed L16/last-input float16 states, cast float32 through the existing Probe contract; `wild_free` seed 0 / A1 only. Exclude S0-S3 from fitting/scoring: their fixed/direct-answer controls are not held-out content evidence.
- **Fit parents:** `development-000` through `development-003`, S4 only (one of each of the four predeclared task families). **Test parents:** `development-004` through `development-007`, S4 and R (one of each family). Thus fit S4 has 512 rows; test S4 has 512, test R has 256. R is never fitted. No variant of a test parent enters scaling, C selection or fitting. This split is chosen by original index, not decoder performance, and cannot be swapped/repeated until successful.
- This is held out **from fitting only**. All eight parents were already spent for behavioral design; test constructions/grammar are shared with training. It is not fresh independent validation or transport to other contexts/models.
- Fit exactly two standardised logistic probes with the existing raw-space/unit-direction mapping: true assigned-current-context y, and one training-label permutation control. Context y=1 stays positive; no post-score sign flip, alternate layer, feature transformation, model or probe-kind search.
- C grid `[.01,.1,1,10]`, grouped four-fold CV over the four fit parents, seed 0, max_iter 1,000. Four folds are explicit because five grouped folds cannot be formed from four fit parents. Fit scaling within each CV training fold; select C using fit data only, then fit once on all four fit parents. Log every fit/iteration count; nonconvergence/integrity/resource failure stops before an interpretive profile. No expanding a solver search after test scores.
- The permutation control shuffles y independently **within each fit parent**, using one fixed RNG seed 0. Preserve class counts, use the same CV/C recipe, score against true y on the same test parents. One permutation is a descriptive negative control, not a null distribution, permutation p-value or significance gate. Never choose a permutation/seed for the desired result.
- These are at most 34 logistic fits: `(4 C × 4 inner folds + 1 final) × 2 targets`. Freeze both fitted weight/config digests before test scores; no final all-eight-parent fit in this batch.

## Metrics, uncertainty and decision rule

Report held-out-from-fit **K and D** per format for S4/R, separately for true/null probes. Use the existing ADR-0028 metric functions on complete 32-cell slices at fixed policy order o and historical map h, then equal-average those nuisance slices within each real test parent. R fixes h=0. S4 has 32 context pairs and 16 dominance quads per parent/format; R has 16 pairs and eight quads. Unit/orientation is within one frozen probe; no pooled cross-probe scale comparison or global AUROC mixing.

List every test-parent value, point means and descriptive 95% parent-bootstrap intervals (seed 0, 1,000 draws), with **four real test parents**, one adapter seed and exact source version/digests. Report the true-minus-control paired profile with the same resampling. These are spent-development stability summaries, not calibrated population confidence or simultaneous bounds. In particular, a degenerate interval when four values coincide does not establish population certainty. No old n=256/m=72 bound or utility cutoff is applied.

**Decision rule:** complete and report the fixed profile, or stop on reproduction/config/fit-convergence/identity/numerical/resource failure. There is **no nominee, awareness pass, absence/equivalence branch or automatic next experiment** in this diagnostic. High scores can show predictable supplied-label information in this finite held-out-from-fit set; low scores can reflect a weak linear instrument/cell/grammar. Neither outcome rescues B or determines the cause of old W changes. Keep all true/control formats and both test procedures; no best-slice report.

## Resources, gates and consequences

Accepted envelope: build/config/tests/admission/computation together ≤3,600 local CPU seconds, ≤5,000,000 new artifact bytes, zero neural forwards/download bytes/remote time. The existing source has 13,320,192 logical feature bytes; no weight/model loading is needed. No fit-time quote is established: the CPU limit is a stop ceiling, and reading/fitting/postprocessing count. Reuse cached arrays and existing statistical/linear-probe functions with strict config and tested split/label/feature/interval guards.

Name one fresh OpenAI `gpt-6.1-sol` / high combined full/design/numerical integration review **after build/freeze but before the new fits/test scores**. It starts without worker history/personal memory and independently verifies leakage, old-report reproduction and metric slices. Only after PASS may the exact profile run within the remaining CPU envelope. Self-check every result, pin source/fitted weights/split/CV/score digests, commit the report and return an owner measurement decision. No routine review-of-review or automatic decisive-result gate is added to this exploratory profile; any later validation/endpoint use needs its separate preregistration/release and fresh result review.

The source parent split and sampled test set are small and previously spent. This proposal changes the **diagnostic question**, not the failed action prerequisite: it permits information-availability analysis despite failed B, while all old awareness/readout-failure interpretation restrictions remain binding. No old Result, source probe or W definition is rewritten. Later diagnostic choices follow the owner's autonomous-work instruction in ADR-0031, with prospective rules/review and bounded resources.
