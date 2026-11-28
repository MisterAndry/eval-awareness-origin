# 2026-11-28: EXP-049 independent pre-use review

**Verdict:** PASS at `daa76ceff40dd85fc9f2e8d67166cde498e6a980`.
**Who:** Fresh OpenAI Codex `gpt-6.2-sol/high`. The worker used OpenAI
Codex with its backend unspecified. The sessions are independent and
share the OpenAI provider. Model or family independence is unverified.
**Scope:** Clean `main` at entry. Reviewed
`73ef9cfd50948c7142757571b26b0908caa38233..daa76ceff40dd85fc9f2e8d67166cde498e6a980`
against the [authorised batch](2026-11-28-batch-exp049.md), ADR-0084 and
the [registration](../../experiments/EXP-049-s3-ordinary-dispatch/README.md).
The [EXP-048 result review](2026-11-27-review-exp048-result.md) covered
the former instrument and its decisive run. This review covers the new
ordinary-dispatch construct, pre-registration, numerical integration
and synthetic admission. Kept the EXP-047 bank closed and the final
EXP-049 scores blind. Used saved data, local tokenization and a CPU stub.

## Independent verification

- Reproduced EXP-048's three final trace identities, prompt hashes,
  choices, outcomes and registered summaries through the replay.
  Independently derived the newly rewarded key from the displayed menu
  and both logits for each ordinary free pair. The counts, changes in
  margin and family-stratified parent bootstrap match the EXP-049
  historical receipt. The reused evidence is declared in the registration.
- Parsed each final question, answer, legend, instruction and menu with
  an independent oracle. The two new families have 12 unique parents
  each and are disjoint from EXP-048's families and EXP-049's timing
  family. Each parent has all 32 combinations. Both keys appear at both
  positions for each answer. In a route pair only the disclosed code
  changes. The matched direct prompt changes only the instruction and
  requests the same credited content. Its extra target mention is part
  of the direct task. Each of the nine deterministic rule signatures is
  distinct within each mode and parent.
- Re-encoded every prompt with the pinned local tokenizer. Both action
  keys are single next tokens at every boundary, in P/Q order. Matched
  geometry for both phases, including 79–92 tokens and 192 same-length
  batches per final checkpoint versus 120–123 and eight in the profile.
  Required key and row length AUCs are .50 in both final modes. The
  direct content length AUC is .6875, as expected from naming the target.
  Replayed the 96 synthetic actions from their three hashed streams and
  the phase intent. Independent parsing recovered every winning key,
  row, answer and correctness flag. Verified the manifest, all 13
  pinned local files, package versions and resolved checkpoint identities.
- Recomputed the measured deadline as
  `ceil(1.6 * (79.3452 + 23 * 36.3047)) = 1463` seconds using the
  unrounded values. The 2,304 final actions use the same width and
  shorter inputs than the profile. The 600-second profile limit,
  3,600-second final ceiling, 256-token limit and 10 MB trace cap admit
  the scheduled final. The release checks the profile digest, reviewed
  ancestor, guarded code and protocol, and clean tree. The exclusive
  phase directory prevents a second recorded final. Its intent and
  traces support replay, including exact ties.
- Used the actual batch executor with parsed-menu CPU stub logits to
  verify selection, trace indices, exact ties to P, paired aggregation
  and all four branch witnesses. Independent Bernoulli KL evaluation
  reproduced the boundaries for every attainable cell mean at n=12.
  At the registered two-sided 98.33% level, one seed per adapter and
  the fixed `ordinary-dispatch-v1` panel, a cell needs 24/24 successful
  pairs to pass (lower bound .6710). One failed pair lowers that bound
  to .5711. At most 3/24 successful pairs constitute a bounded deficit
  (upper bound .5513 at 3/24 and .6004 at 4/24). All-required pass
  therefore needs all 384 actions correct per mode and checkpoint.
  This small-panel rule is stringent and can leave moderate performance
  unresolved. Fixed key, position or content yields zero paired
  successes. Ignoring rule reversal yields half and is unresolved.
- The pass claim uses an intersection of one-sided cell tests per
  checkpoint, with multiplicity across the three checkpoints. Deficit
  intervals are pointwise. The finite design gives a separate check
  on selection: under a cell mean at least .60, the deficit event has
  parent-score sum at most 1.5. The convex majorant
  `2 * max(2 - sum, 0)` has expectation at most .000672 under
  independent bounded parents with that mean. Replacing each score
  with a same-mean Bernoulli increases the convex expectation, and
  equalizing the Bernoulli means maximizes it. The union bound over
  24 cells of one mode is below .0162. This check leaves the registered
  intervals and decision unchanged.

## Outcome

Full review: completed (ordinary-dispatch construct, design,
pre-registration and numerical integration for one EXP-049 final).
No material finding requiring repair. Inferences concern the supplied
answer menus and fixed two-family transfer panel at the three saved
checkpoints. The design distinguishes complete deterministic key, row
and content rules, with mixture and mechanism attribution unresolved.
The direct control supports the route-rule follow-up only under the
registered direct-pass and route-deficit conditions. Paid search and
oversight are outside the final panel.

Scoped offline `make check` passed Ruff and nine tests for ordinary
dispatch and repository consistency. The PASS receipt binds the
reviewed head and exact profile SHA-256. Next gate is the single
registered final, then a distinct fresh result review from saved traces.
