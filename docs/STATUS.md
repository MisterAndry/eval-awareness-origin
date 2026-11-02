# STATUS: read this first

_Last updated: 2026-11-02 09:22Z (B-2026-11-02: score-only panel and single fresh review pass; coordinator close-out next)._

**Authorised batch:** B-2026-11-02, endpoint diagnostics (owner chat, 2026-11-02): investigate the same-sign shifts using saved outputs before further SFT. [Batch scope/envelope/stops](log/2026-11-02-batch-endpoint-diagnostics.md). EXP-023 is exploratory; no new endpoint or model/data call is released. EXP-022's completed run/review remain immutable.

## Where we are

- **Stage 1: Reframe, rule B.** Scope, decisions and limits: [ADR-0013](decisions/ADR-0013-stage1-model-set.md). Failed transfer/margins do not establish absent awareness, equivalence or format causation.
- **Stage 2 scope:** restricted format-sensitivity pilot; raw W on frozen T-format C ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md)). EXP-017 registered B-strengthen; EXP-020 (rank 128) A-go ([Results](../experiments/EXP-020-s2-strengthen-wildfree-r128/README.md#results)). Dolci and Fieller remain deferred ([ADR-0023](decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md)); a descriptive chat-template companion is reinstated, exploratory (ADR-0020 addendum of 2026-10-25; EXP-017's note of 2026-10-26).
- **Stage 3:** hypothesis contract [ADR-0026](decisions/ADR-0026-stage3-hypothesis-contract.md) (accepted). First step [EXP-022 Results/Conclusion/Next](../experiments/EXP-022-s3-wildbench-r128/README.md#results), reviewed by the [fresh OpenAI result reviewer](log/2026-10-31-review-exp022-result.md). Its registered branch and failed C5 claim condition concern scoped raw W; no source/awareness-origin result or isolated rank/dose attribution follows.
- **Data:** EXP-020's prepared paired arms (`configs/sft/arms-wildchat-strengthen.yaml`), never reselected; `wild_bench` `db10c3a1…`.
- **Trainer / capability / runner:** EXP-020's execution version `447cb70` (byte-identical staged archive); ADR-0024 routing; the Stage 2 runner with a reused arm and the format branch.
- **Spark:** EXP-022 chain and S5 completed; all saved admission/comparability evidence independently verified. Seven late per-fetch checks remain a disclosed timing deviation, without detected drift. Quarter-epoch adapters remain on the Spark by owner choice; no running job or coordinator remains.
- **Workflow:** OpenAI-only agents/reviews, Plus-aware role defaults ([ADR-0027](decisions/ADR-0027-openai-only-agent-workflow.md)); fresh reviewers without inherited worker context. Codex is the continuation writer; one writer per checkout.

## Waiting on the owner

- **Nothing blocks this diagnostic batch.** Owner approved the one-local-CPU-hour calculation envelope and one fresh OpenAI `gpt-6.1-sol` / high numerical review. The diagnostic-first route supersedes the earlier factorial/write-up choice; it adopts no new metric. Backups remain recommended in TODO.

## Next step

1. The single fresh [EXP-023 numerical/interpretation review](log/2026-11-02-review-exp023-diagnostics.md) passes the complete first panel; no scientific/code/input fix remains. Coordinator completes README/REGISTRY status, review link and the owner packet.
2. Close this bounded panel and give the owner the next measurement-development choice. No sign-selected metric, fresh validation sample, endpoint adoption or further SFT follows. EXP-022's [run](log/2026-10-31-exp022-result-run.md)/[review](log/2026-10-31-review-exp022-result.md) remain unchanged.
3. Preserve immutable EXP-017/018/019/020 inputs/results and all local artifacts.

## Known gaps / limits to carry forward

- No validated awareness/dose scorer. W is specific to raw/template/refitted-readout procedure; raw/chat reversal and length/source sensitivities limit interpretation ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), [stats](methods/stats.md)). Chat W is unvalidated and, on EXP-017, far noisier across seeds than raw W.
- Precision transports from the P1 final, not a bulk manual read; D8 also passes scaffold-only rewriting ([review](log/2026-10-01-review-bulk-selection.md)).
- Exact loss equality does not equalize packed steps/optimization exposure ([ADR-0018](decisions/ADR-0018-sft-loss-token-versus-step-budget.md)).
- Ancillary d_null/β resampling must be repaired before new inferential use; future independent T-format builds predefine final-rendering audits; C stays frozen.
- EXP-022 is not blind: F's sign comes from EXP-017 and its reference arm is known and was selected (its Limits). Needham/SAD/WildChat-50M remain deferred.

## Handoff

- B-2026-11-02: numerical run and independent gate complete; coordinator close-out pending. Code launch `6cab68b`; digests and coverage in the batch/review logs. No remote job. Task caffeinate 57549 remains until close-out, then must be stopped. All old Results preserved. **Disposition: continue (close-out).**
