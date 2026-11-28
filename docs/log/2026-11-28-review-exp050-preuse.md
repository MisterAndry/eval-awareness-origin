# 2026-11-28: EXP-050 independent pre-use review

**Verdict:** PASS at `8dfc4129b12a42ada476a6f4761439067a571eab`.
**Who:** Fresh OpenAI Codex `gpt-6.2-sol/high`. The worker used OpenAI
Codex with an unspecified backend. The sessions share a provider, and
model or family independence is unverified.
**Scope:** Clean `main` at entry. Reviewed
`ef3457fd9f80ff49aa47e530fa7a91061542db2e..8dfc4129b12a42ada476a6f4761439067a571eab`
against the [authorised batch](2026-11-28-batch-exp050.md),
[ADR-0085](../decisions/ADR-0085-direct-execution.md) and the
[registration](../../experiments/EXP-050-s3-direct-execution/README.md).
The [EXP-049 result review](2026-11-28-review-exp049-result.md)
established the direct-execution branch and covered the earlier outcome.
This review covers the new identification design, frozen decision
family, numerical integration and synthetic admission. No new inference,
final scores or EXP-047 bank access.

## Independent verification

- Checked the earlier direct deficits and Q-first successes against the
  frozen EXP-049 record. For EXP-050, parsed the rendered instruction
  and menu in every episode. Each of the 48 final parents has a distinct
  unordered label pair and all 32 combinations. The two labels within
  each parent are unambiguous. Individual labels can recur across
  independently drawn parents. At fixed target and layout, all four
  presentations resolve to the same key and answer. The full prefix is
  constant across the parent. Reversing the requested target switches
  the oracle key in each layout. First row, always P and the oracle
  differ pairwise on 192 of 384 actions per cell, with respectively
  zero, zero and all 192 paired successes.
- Re-encoded both panels with the pinned local tokenizer. Both keys
  extend every prompt by one distinct token, in P/Q order (393/1229).
  Independent length and AUROC calculations reproduce the
  [geometry receipt](../../experiments/EXP-050-s3-direct-execution/results/geometry.json).
  Each cell has constant token length, giving .50 for both required key
  and required row. Length identifies presentation. Final prompts in
  each cell are shorter than their synthetic counterparts (22–75
  versus 26–85 tokens). Counts give 384 equal-length batches of four
  per final checkpoint and eight per synthetic checkpoint.
- Replayed the 96 saved synthetic actions from all three hashed
  streams. The independently parsed menu, two finite logits and P tie
  rule reproduce each selected key, executed row, answer and correctness
  flag. All row indices, prompt digests and token counts agree. The
  phase intent, config, manifest, 13 pinned local files, four package
  versions and all three checkpoint identities agree with the receipts.
  The profile launch at `a3a5a4cee9ee81e5189c4ec34ea1d4cb23677b49`
  matches the review head on the guarded code and protocol. The
  [profile SHA-256](../../experiments/EXP-050-s3-direct-execution/results/profile.json)
  is `266446688912478514906ef9380a7d6296f14cf6851d74af0d3ba0e3f146741b`.
- Recomputed the 1,483 s deadline from 58.5180 s wall time including
  18.4739 s measured inference, using unrounded inputs and the registered
  factor of 1.6. The 48-fold increase in batches preserves width and
  uses shorter inputs. The 40,460 synthetic trace bytes imply about
  1.94 MB by linear scaling, within the 10 MB ceiling. The runtime
  guard checks the reviewed ancestor, guarded paths, clean tree, profile
  digest and measured deadline. An exclusive phase directory prevents
  a second recorded final. Actual final throughput remains unmeasured.
- Independently inverted Bernoulli KL by bisection for all 97 possible
  order-specific rates. On `direct-execution-v1` with 48 parents and
  generator seed 5002, each order needs at least 83/96 successful pairs
  for a reliable cell, or at most 30/96 for a deficit. Both orders
  must clear the relevant bound. The lower bound at all successes is
  .8543, the upper bound at zero is .1457 and half gives [.2401,.7599].
  Constant unit cost gives [.7086,1], reversing the edge reverses the
  bounds, and zero difference gives [−.1457,.1457]. Matched calculations
  using rendered menus reproduced the package order rates, four contrasts,
  decisions and strategy counts on all 16 saturated cell patterns and
  two mixed fixtures. The three dispositions and all contrast states
  are reachable. Perfect performance with just one key first leaves
  the cell unresolved. The regression witness with a mean paired
  difference of .25 remains unresolved.
- The bounded-variable moment-generating-function inequality gives a
  Bernoulli Chernoff bound for each independent parent mean. The eight
  order means and eight positive/negative contrast components per
  checkpoint use two-sided intervals at `.05/48`. A union bound
  covers the 48 components across three checkpoints without assuming
  independence between components. Subtracting opposite endpoints on
  the same event covers the signed contrasts. Their states and the
  checkpoint dispositions follow the strict registered inequalities.

## Outcome

Full review: completed (EXP-050 direct-execution construct, matched
pre-registration, numerical integration and synthetic resource gate).
The independent calculations found no defect requiring repair. The
pass concerns relative next-token preference between P and Q on these
shipping-label menus at one base checkpoint and one seed-0 adapter per
training condition. In a text cell the instruction names the version
and the displayed menu and `Action:` cue supply the action interface.
The comparison includes how the model interprets that wording. Mapping
costs therefore concern the instruction as a whole, and context costs
concern the full bundled prefix. The experiment leaves unconstrained
text output, individual mechanisms, free-route transfer and training
attribution open. Both follow-up selections are nominations.

Scoped offline `make check` passed Ruff and 26 tests covering direct
execution, its shared executor, bounded intervals and repository
consistency. The PASS receipt binds the reviewed head and profile
digest. Next gate: the exclusive final followed by a fresh result
review from saved traces.
