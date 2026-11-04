# STATUS: read this first

_Last updated: 2026-11-04 (EXP-038 pre-use review: two operational repairs required)._

**Authorised batch:** B-2026-11-03-causal-training-design. Owner adopts [ADR-0041](decisions/ADR-0041-fixed-pair-precision-risk.md) option 1: fixed eight pairs/unknown power, final precision stop; 400 Spark / 64 local hours, stated storage/retry limits. Complete EXP-037 and freeze/review EXP-038 before primary use; full caches retained. [Adoption/scope](log/2026-11-03-batch-causal-training-design.md#2026-11-04-owner-adopts-adr-0041-option-1). One writer; no W/validation yet.

## Where we are

- **Stage 1: Reframe, rule B.** Scope, decisions and limits: [ADR-0013](decisions/ADR-0013-stage1-model-set.md). Failed transfer/margins do not establish absent awareness, equivalence or format causation.
- **Stage 2 scope:** restricted format-sensitivity pilot; raw W on frozen T-format C ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md)). EXP-017 registered B-strengthen; EXP-020 (rank 128) A-go ([Results](../experiments/EXP-020-s2-strengthen-wildfree-r128/README.md#results)). Dolci and Fieller remain deferred ([ADR-0023](decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md)); a descriptive chat-template companion is reinstated, exploratory (ADR-0020 addendum of 2026-10-25; EXP-017's note of 2026-10-26).
- **Stage 3:** hypothesis contract [ADR-0026](decisions/ADR-0026-stage3-hypothesis-contract.md) (accepted). First step [EXP-022 Results/Conclusion/Next](../experiments/EXP-022-s3-wildbench-r128/README.md#results), reviewed by the [fresh OpenAI result reviewer](log/2026-10-31-review-exp022-result.md). Its registered branch and failed C5 claim condition concern scoped raw W; no source/awareness-origin result or isolated rank/dose attribution follows.
- **Data:** EXP-020's prepared paired arms (`configs/sft/arms-wildchat-strengthen.yaml`), never reselected; `wild_bench` `db10c3a1…`.
- **Trainer / capability / runner:** EXP-020's execution version `447cb70` (byte-identical staged archive); ADR-0024 routing; the Stage 2 runner with a reused arm and the format branch.
- **Spark:** EXP-022 chain/S5 and historical review retained with seven disclosed late per-fetch checks; historical quarter adapters kept. EXP-037 paired prefixes completed/admitted. No primary job/coordinator yet.
- **Workflow:** OpenAI-only agents/reviews, Plus-aware role defaults ([ADR-0027](decisions/ADR-0027-openai-only-agent-workflow.md)); fresh reviewers without inherited worker context. Codex is the continuation writer; one writer per checkout.

## Next step

1. Parent repairs [fresh pre-use findings](log/2026-11-04-review-exp038-preuse.md): capability-role deadline cleanup and final cumulative remote-resource admission. Version/test, then same-context changed-risk review. Exact old-base reproduction and EXP-037 evidence pass; no PASS receipt or new-arm W. No Astra/full direction repeat.
2. After whole-source PASS: fill source hash, stage only reviewed archive/free arm/A1/capability inputs and time it; initialize the locked EXP-038 coordinator from exact review/config/engineering receipts, then run the finite chain. Guarded flush on S3 RAM-only failures; one per boundary, unverified outcome stops. No new owner release.
3. Complete 16 trainings/51 capability jobs, full raw caches and fixed paired analysis under adopted ceilings; finish for fresh result review. Unknown submission is polled, never resubmitted. No seed/layer/recipe/sign rescue or automatic successor.

## Known gaps / limits to carry forward

- No validated awareness/dose scorer. W is specific to raw/template/refitted-readout procedure; raw/chat reversal and length/source sensitivities limit interpretation ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), [stats](methods/stats.md)). Chat W is unvalidated and, on EXP-017, far noisier across seeds than raw W.
- Precision transports from the P1 final, not a bulk manual read; D8 also passes scaffold-only rewriting ([review](log/2026-10-01-review-bulk-selection.md)).
- Exact loss equality does not equalize packed steps/optimization exposure ([ADR-0018](decisions/ADR-0018-sft-loss-token-versus-step-budget.md)).
- Ancillary d_null/β resampling must be repaired before new inferential use; future independent T-format builds predefine final-rendering audits; C stays frozen.
- EXP-022 is not blind: F's sign comes from EXP-017 and its reference arm is known and was selected (its Limits). Needham/SAD/WildChat-50M remain deferred.

## Handoff

- [Active batch](log/2026-11-03-batch-causal-training-design.md): EXP-038 pre-use FIX-BEFORE-USE at9f50878; parent resumes operational repairs, then same-context re-review. EXP-037 evidence/source retained. Owner directs autonomous continuation/guarded flushes; no pending owner action. One writer.
- Owner-requested [local storage inventory](log/2026-11-03-local-storage-inventory.md) lists measured paths/sizes and recovery/backup consequences. Inspection only; nothing deleted. Public cache recovery and unique experiment evidence are distinguished; no current backup completeness assumed.
