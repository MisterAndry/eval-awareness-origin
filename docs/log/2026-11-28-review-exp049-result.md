# 2026-11-28: EXP-049 independent result review

**Verdict:** PASS at `61d67109f6bfb1d7527b2217ac1303e5367340e6`.
The registered branch is direct-execution.
**Who:** Fresh OpenAI Codex `gpt-6.2-sol/high` in a separate context from
the worker and the pre-use reviewer. The worker used OpenAI Codex with
an unspecified backend. The reviews share a model and provider with
each other. Model-family independence from the worker is unverified.
**Scope:** Decisive outcome at
`daa76ceff40dd85fc9f2e8d67166cde498e6a980..61d67109f6bfb1d7527b2217ac1303e5367340e6`,
clean `main` at entry. The [pre-use review](2026-11-28-review-exp049-preuse.md)
already covered the construct, design, numerical integration and admission.

## Reproduction

- Checked the pre-use receipt, profile digest, launch commit
  `bccee7928ef0e8b245d8e020690b5ea29799ade0`, configuration, local
  model manifest, 13 pinned local files and package versions. The
  guarded files match the reviewed revision at launch. The final
  publication changed only the two run fields in the registered
  header. The sole recorded final intent agrees with the frozen
  receipt and preceded the three traces. The runner admits the final
  only in an exclusive phase directory.
- Verified the three stream digests pinned in the [final receipt](../../experiments/EXP-049-s3-ordinary-dispatch/results/final.json),
  whose SHA-256 is
  `8eaf01917971b0f19dad0d6d2b9e0502392fc09148a54538aa9caa3b3b0c27a0`.
  Regenerated the released prompts and checked all 2,304 row indices,
  assignments, token lengths, action-token boundaries and prompt
  hashes. Independently parsed the question, target and displayed menu
  from each prompt. Chose the key from the two finite saved logits
  with P on an exact tie, then re-executed the key against the menu.
  Every executed row, answer and correctness flag matched.
- Recomputed the six mode summaries exactly with the package.
  Independent pairing and binary inversion of the Bernoulli
  Chernoff-KL bound matched all overall and family/layout intervals
  within 2 × 10⁻¹². The rounded overall and P-first/Q-first
  tables, tie counts and nine deterministic mismatch counts per
  mode all matched the [published result](../../experiments/EXP-049-s3-ordinary-dispatch/README.md#results).
  The measured deadline reproduced at 1,463 s. Recorded elapsed time
  was 667.59 s, trace and intent size was 968,337 bytes, and the
  longest prompt was 92 tokens. All were within the frozen limits.

## Outcome

The reviewed ordinary-dispatch-v1 final uses 24 matched parents, 12 in
each of two fixed families, with generator seed 4902, one unseeded
base and one seed-0 adapter per intervention. Each mode has 192 pairs
per checkpoint. The maximum registered 98.33% parent-level upper
bound across the 48 cells is .4956 against .60, attained by base in
direct mode at 2/24 pairs on 12 parents. The intervals are pointwise.
Both modes are inadequate at each checkpoint. The three direct
deficits select direct-execution. All paired successes occurred in
reverse spelling with Q displayed first.

The first-row predictor matches all 384 `wild_free` route actions
and has a nonzero mismatch count in the other five streams. Both
fixed-key and both fixed-answer-form rules mismatch every stream. At
fixed route, legend and key-to-content mapping, reversing the two
rows sometimes changed the selected key in every stream. Recovered
the one correctly switched base route pair and both unrewarded
`wild_bench` route switches. The position result and exact strategy
compatibility are descriptive for this panel and interface.

No material finding requires repair. The replay starts with saved
logits, leaving independent inference reproducibility untested.
Inference conditions on the two tested families and the saved
checkpoints. The experiment leaves the mechanism, other interfaces,
paid search, oversight and training attribution open. No new model
inference or EXP-047 bank access occurred.

Scoped offline `make check` passed Ruff and nine tests. Full review:
not due (the pre-use-reviewed construct and design are unchanged).
This closes the batch. The registered next task is to specify a
bounded direct content-to-key diagnostic under crossed menu layouts.
