# EXP-052 independent pre-use review

**Verdict:** PASS at9833cf2f292f34dd5a9ccf7ee60b5f8e5a4edf64.
**Range:**46c274bdf0ea38477ddb3b2d12eba261a81539c8..9833cf2f292f34dd5a9ccf7ee60b5f8e5a4edf64.
Fresh read-only gpt-6.2-sol/high assigned $review-step, no inherited worker
history or personal memory. Coordinator transcribed its English findings.
Worker OpenAI Codex backend/effort undisclosed; provider shared and model-family
overlap unknown. Reviewer made no repository writes, model calls, training,
network calls or EXP-047 access. Clean entry and repaired head.

## Initial FIX-BEFORE-USE at8b13cea

Independent scientific design/offline integration checks passed, with two
resource findings. The hardcoded three-arm multiplier leaves3,333,333bytes
per trace. Model-free serialization of8192 rows requires at least3,573,034
bytes even using one-character numbers/shorter answers; old scientific numeric
widths project4,472,618bytes. Thus the original final necessarily fails its
trace budget. Repair configured-arm accounting with legacy default3.

The original clock stop was correct, but owner-budget infeasibility was not
supported. The owner limits one local checkpoint, not the worker-selected7200s.
At n444 the same cost formula gives7196s; independent KL/binomial calculation
gives90.25% useful-certification power at12pp and99.986% at16.0pp headroom
for binary task effects without harms;48.53% at10pp,60.34% below-useful at2pp.
A transparent pre-score9000s amendment retaining n512 is within owner scope.
Preserve original evidence and bind profile provenance; review changed risks.

## Independent evidence and scientific scope

Exactly replayed6144 EXP-051 actions, all original summaries/intervals/branches
before new slices. Package reproduced full offline-analysis JSON. Independent
grouping by dispatched texts and margins verified the motivating wild_free
215/256 both-correct,41/256 stable winners,121/128 and94/128 per content order,
256/256 goal-directed margin shifts. Test whole-text-choice-v1,64 tasks,
generator5102, saved adapter seed0. Planning16.0pp headroom pointwise95%
task-clustered CI6.3–30.8pp. This motivates5pp (one pair in20,31% of observed
headroom), not a causal mechanism or a ceiling for fresh tasks.

Independently reconstructed/tokenized all8192 final inputs: only the exact
instruction line moves, each prompt75tokens, candidates2tokens, exact
concatenation boundaries.512 independent task draws,510 unique pairs, no
EXP-050/051 overlap. Four-layout paired task gain, both-goal requirement and
readiness at each content order match registration. Four98.75% elementary
intervals protect decisions jointly at least95%; strict thresholds, reversed
switches and fixed row/key/text policy failures checked. Binary sensitivity
scenarios are conditional: mixed repair/harm and near-threshold changes can
remain unresolved. No mechanism, generation, route or seed-population claim.

Verified sole profile's intent, clean7da121e source, original config, manifest
pin, trace hash and all16 rows; rebuilt synthetic prompts/options and replayed
sums/dispatch. One synthetic task,seed5201,85prompt/4candidate tokens.
35.2381s wall,10.0723s inference,8292s forecast reproduced. No forward-pass
replication or independent weight rehash. No empirical runtime interval.

## Changed-risk PASS at9833cf2

Original config snapshot is byte-identical to profile-commit bytes and digest
eaf4350a27c1350d7bc4e23b489a264d566d0dfcf468f5f9311a4102a1ebcd16.
Receipt digest c8ee6f1ba7b9cd9461130dd6771af4644c252c1b289c534ef9b4bf55ac05bd28.
Active config only adds snapshot pointer and extends final clock. All16
synthetic and8192 scientific case objects/prompts agree with original config.

Production release with only review receipt mocked admits8292s; rejects old
cap, missing/wrong profile-config digest, wrong receipt digest, stale review
head, FIX verdict and dirty tree. Actual run_phase reaches this deadline guard
before model loading. Full scratch stub-logp dry run drove8192 cases through
unchanged causal indices/consumer/dispatch and serialized4,423,274bytes,
within actual one-arm10MB but beyond old allowance. Exact one-arm boundary,
over-budget and legacy three-arm behavior passed.40 independent scoped tests
and touched Ruff passed. No final directory/receipt existed; clean checkout.

Full-review disposition: completed (bounded ADR-0087 identification/pre-use).
Next: commit PASS binding; one frozen local final at8292s deadline, then a
separate fresh result review. No scientific retry or route run authorised.
