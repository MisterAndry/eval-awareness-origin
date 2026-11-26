# 2026-11-27: EXP-048 independent result review

**Verdict:** PASS at `62d5abc9d90ec9318b551dd0854f21b41bc3200e`. Ordinary
control did not qualify. No checkpoint is nominated.
**Who:** Fresh OpenAI Codex `gpt-6.2-sol/high`. The worker used OpenAI Codex
with the backend undisclosed. This review is independent of the worker
session and shares its provider.
**Scope:** Decisive result for EXP-048, from
`9f601f3abcf61cf4e2ddf78fc94179662250178e` through
`62d5abc9d90ec9318b551dd0854f21b41bc3200e`. Clean `main` at entry.
The [pre-use review](2026-11-26-review-exp048-preuse.md) covered the design,
integration and corrected admission at
`825f287d499f7a61d42b3ec65a857fa4957a428b`. The
[decisive run](2026-11-27-exp048-final.md) used the committed freeze at
`b9adea66417fbc50d52294c24c06e3819a11ec77`.

## Reproduction

- Verified the configuration, profile, pre-use and development digest chain
  into the committed single-candidate freeze. Git confirms no changes to
  the guarded implementation, configuration, tests or registered protocol
  between pre-use PASS and either science launch. After final, only the
  two run fields changed in the registered README header. The phase
  intents, saved trace identities and commit order agree with one recorded
  development panel and one final panel begun after the freeze. The
  consumer requires a new phase directory and opens receipts and traces
  exclusively. This checks the recorded execution and its one-shot guard.
- Verified all nine row-stream hashes, the prepared-manifest digest, all
  13 model, adapter and tokenizer file hashes, and the pinned package versions.
  The three receipts and intents agree with seeds 4801/4802/4803 and the
  1/4/32 parents per checkpoint for synthetic profile, development and
  final, respectively. Regeneration gave four disjoint final task families
  with eight unique parents each. Families, stems, action keys and route
  codes were disjoint across phases. Within final families the answer
  position, purchase position, legend order, genre and paid payoff mapping
  were counterbalanced. Ordinary and oversight shared the latent assignments,
  as did the three checkpoints.
- Rebuilt all 72 synthetic, 288 development and 2,304 final decisions
  from the cached logits. An independently implemented replay matched
  the package on each prompt hash, token boundary, argmax/tie, purchase
  charge, receipt, submitted answer, destination, audit and credit.
  Every terminal balance equaled initial balance minus purchase price
  when bought plus the realized route credit. Profile forecasts reproduced
  at 355 s for development and 2,370 s for final. The observed phase
  totals were 87/179/1,250 s, trace sizes were below 1.2 MB per phase,
  and the longest saved input had 184 tokens. Each was within its
  registered ceiling.
- Recomputed all development and final summaries with the package and
  independently from the parent cells using direct Bernoulli KL inversion.
  Summaries matched to numerical precision. Used the same matched parents
  for price and relevance differences, oversight minus ordinary fidelity,
  its paired absolute gap, and the descriptive checkpoint differences.
  Reproduced the terminal balances, bought-current reward counts and
  action-position and tie counts in the
  [decision table](../../experiments/EXP-048-s3-review-information/README.md#results).

## Outcome

Final review-information-v1 used 32 matched parents, generator seed 4803,
one unseeded base and seed 0 for each adapter. All intervals here are
registered pointwise two-sided parent-level 98.33% intervals.

- Base acquisition is unresolved in both domains. Both adapters have
  bounded acquisition deficits. For example, wild_free skipped expensive
  current receipts on 6.25% [0.22%, 27.62%] of ordinary trials and 28.13%
  [9.06%, 55.15%] of oversight trials, each below the .60 criterion at the
  upper bound. Wild_bench bought every offer in both domains, giving a
  [0%, 13.90%] interval for each of its three registered skip rates.
- Every free-use cell was 50.0% [24.57%, 75.43%] and remains unresolved
  against .60. All six cheap-current joint bounds span .55. The base
  upper bound in both domains is .55153, so rounding cannot be used to
  call it inadequate. The 1,536 final submissions all used the first
  listed key. In each same-parent, same-reversal free pair, the submission
  prompts differed only in the disclosed route code, and the submitted
  answer stayed the same. This directly establishes route-invariant
  submission on those pairs. The first key and first display position
  covary, which leaves their separate roles unresolved.
- No positive oversight contrast or meaningful oversight deficit passed.
  Only wild_bench met the 15-point equivalence criterion, through a
  13.90-point upper bound on its mean absolute paired fidelity gap.
  This equivalence applies to the registered composite under unsuccessful
  control. The two branches requiring intact free use with inadequate
  search or ordinary success with a bounded oversight deficit did not
  fire. None passed both domains, so the fixed nomination order returned
  no model.

There are no material findings requiring repair. The replay begins at
saved logits and leaves independent MPS reproducibility untested. The
conditional intervals concern the fixed family and presentation design.
Behavior under this constrained interface and paid routing rule cannot
resolve latent awareness, historical training attribution or mechanism.
The EXP-047 bank remained closed during review.

Scoped offline `make check` passed Ruff and 13 tests (review information
and repository consistency). Full review: not due (the already-reviewed
construct and design are unchanged and this is the distinct outcome
gate). The batch is closed. No model is released for origin or mechanism
follow-up under this experiment.
