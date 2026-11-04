# STATUS: read this first

_Last updated: 2026-11-04 (EXP-037 open job launched; bounded engineering training)._

**Authorised batch:** B-2026-11-03-causal-training-design. Owner explicitly requests flush then training start; [adoption/scope](log/2026-11-03-batch-causal-training-design.md#2026-11-04-explicit-flush-and-training-start-instruction). EXP-037: two15step actual7B/r128 prefixes, excluded seed, ≤4.5Spark hours after fresh pre-use gate; full caches retained. Main precision/envelope decision ADR-0041 pending; no W/validation yet. One writer.

## Where we are

- **Stage 1: Reframe, rule B.** Scope, decisions and limits: [ADR-0013](decisions/ADR-0013-stage1-model-set.md). Failed transfer/margins do not establish absent awareness, equivalence or format causation.
- **Stage 2 scope:** restricted format-sensitivity pilot; raw W on frozen T-format C ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md)). EXP-017 registered B-strengthen; EXP-020 (rank 128) A-go ([Results](../experiments/EXP-020-s2-strengthen-wildfree-r128/README.md#results)). Dolci and Fieller remain deferred ([ADR-0023](decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md)); a descriptive chat-template companion is reinstated, exploratory (ADR-0020 addendum of 2026-10-25; EXP-017's note of 2026-10-26).
- **Stage 3:** hypothesis contract [ADR-0026](decisions/ADR-0026-stage3-hypothesis-contract.md) (accepted). First step [EXP-022 Results/Conclusion/Next](../experiments/EXP-022-s3-wildbench-r128/README.md#results), reviewed by the [fresh OpenAI result reviewer](log/2026-10-31-review-exp022-result.md). Its registered branch and failed C5 claim condition concern scoped raw W; no source/awareness-origin result or isolated rank/dose attribution follows.
- **Data:** EXP-020's prepared paired arms (`configs/sft/arms-wildchat-strengthen.yaml`), never reselected; `wild_bench` `db10c3a1…`.
- **Trainer / capability / runner:** EXP-020's execution version `447cb70` (byte-identical staged archive); ADR-0024 routing; the Stage 2 runner with a reused arm and the format branch.
- **Spark:** EXP-022 chain and S5 completed; historical admission/comparability review retained with seven disclosed late per-fetch checks. Historical quarter adapters retained by owner choice. EXP-037 open engineering job now runs; no primary coordinator.
- **Workflow:** OpenAI-only agents/reviews, Plus-aware role defaults ([ADR-0027](decisions/ADR-0027-openai-only-agent-workflow.md)); fresh reviewers without inherited worker context. Codex is the continuation writer; one writer per checkout.

## Next step

1. Monitor `prompt-path-open-seed1000-exp037`, launched10:53Z from reviewedcba4c48; first finite step observed11:00:59Z, receipt saved. Overall clock10:52:02Z, total stop15:22:02Z; job7200s+60s cleanup. Fetch/admit before blocked; any incident stops. [Pre-use PASS](log/2026-11-04-review-prompt-path-7b-preuse.md#targeted-repair-re-review--2026-11-04).
2. Admit recorded open metadata/host/time/disk before blocked; compare the exact pair after both. Prior EXP-036/full design review retained. [ADR-0041](decisions/ADR-0041-fixed-pair-precision-risk.md) precision/full-envelope choice remains pending independently; no main W/validation or automatic full run.

## Known gaps / limits to carry forward

- No validated awareness/dose scorer. W is specific to raw/template/refitted-readout procedure; raw/chat reversal and length/source sensitivities limit interpretation ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), [stats](methods/stats.md)). Chat W is unvalidated and, on EXP-017, far noisier across seeds than raw W.
- Precision transports from the P1 final, not a bulk manual read; D8 also passes scaffold-only rewriting ([review](log/2026-10-01-review-bulk-selection.md)).
- Exact loss equality does not equalize packed steps/optimization exposure ([ADR-0018](decisions/ADR-0018-sft-loss-token-versus-step-budget.md)).
- Ancillary d_null/β resampling must be repaired before new inferential use; future independent T-format builds predefine final-rendering audits; C stays frozen.
- EXP-022 is not blind: F's sign comes from EXP-017 and its reference arm is known and was selected (its Limits). Needham/SAD/WildChat-50M remain deferred.

## Handoff

- EXP-036 complete, flush verified; [active batch](log/2026-11-03-batch-causal-training-design.md). EXP-037 open training confirmed; remote deadline/monitor persist, no automatic blocked/primary launch. Continue monitor/fetch/admission; receipts in EXP-037/results/receipts. ADR-0041 pending; do not repeat training-start permission.
- Owner-requested [local storage inventory](log/2026-11-03-local-storage-inventory.md) lists measured paths/sizes and recovery/backup consequences. Inspection only; nothing deleted. Public cache recovery and unique experiment evidence are distinguished; no current backup completeness assumed.
