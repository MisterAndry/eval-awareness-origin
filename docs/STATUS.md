# STATUS: read this first

_Last updated: 2026-11-06 (owner accepts measurement-pilot direction; fresh-session handoff prepared)._

**Completed advisory batch:** B-2026-11-06-awareness-reassessment, owner-requested literature/artifact reassessment. [Report](methods/evaluation-awareness-reassessment.md); [batch log](log/2026-11-06-batch-awareness-reassessment.md). No new scientific procedure or execution release.

**Prior owner stop stands:** B-2026-11-03-causal-training-design remains halted. EXP-038 was cancelled before family completion; training, monitoring, dispatch and local analysis remain stopped. Preserve artifacts, W/C/readout/recipes and immutable Results. [Stop record](../experiments/EXP-038-s3-prompt-path-training/results/owner-stop-v1.json).

## Where we are

- **Stage 1: Reframe, rule B.** Scope, decisions and limits: [ADR-0013](decisions/ADR-0013-stage1-model-set.md). Failed transfer/margins do not establish absent awareness, equivalence or format causation.
- **Stage 2 scope:** restricted format-sensitivity pilot; raw W on frozen T-format C ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md)). EXP-017 registered B-strengthen; EXP-020 (rank 128) A-go ([Results](../experiments/EXP-020-s2-strengthen-wildfree-r128/README.md#results)). Dolci and Fieller remain deferred ([ADR-0023](decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md)); a descriptive chat-template companion is reinstated, exploratory (ADR-0020 addendum of 2026-10-25; EXP-017's note of 2026-10-26).
- **Stage 3:** hypothesis contract [ADR-0026](decisions/ADR-0026-stage3-hypothesis-contract.md) (accepted). First step [EXP-022 Results/Conclusion/Next](../experiments/EXP-022-s3-wildbench-r128/README.md#results), reviewed by the [fresh OpenAI result reviewer](log/2026-10-31-review-exp022-result.md). Its registered branch and failed C5 claim condition concern scoped raw W; no source/awareness-origin result or isolated rank/dose attribution follows.
- **Data:** EXP-020's prepared paired arms (`configs/sft/arms-wildchat-strengthen.yaml`), never reselected; `wild_bench` `db10c3a1…`.
- **Trainer / capability / runner:** EXP-020's execution version `447cb70` (byte-identical staged archive); ADR-0024 routing; the Stage 2 runner with a reused arm and the format branch.
- **Spark:** EXP-038 owned trainer/container and wrapper stopped; resident watchdog ended with cleanup verified. Local coordinator-v6 stopped. First open0 endpoint and saved recovery states remain; [owner-stop evidence](../experiments/EXP-038-s3-prompt-path-training/results/owner-stop-v1.json). No scientific branch or W conclusion.
- **Workflow:** OpenAI-only agents/reviews, Plus-aware role defaults ([ADR-0027](decisions/ADR-0027-openai-only-agent-workflow.md)); fresh reviewers without inherited worker context. Codex is the continuation writer; one writer per checkout.

## Next step

1. Owner accepts starting the measurement-development direction and requests a fresh-session launch prompt; [scope and handoff](log/2026-11-06-batch-awareness-reassessment.md#2026-11-06-owner-accepts-measurement-development-and-requests-launch-prompt). Prepare one finite protocol/build on saved OLMo base/free/benchmark models, then required fresh review before development inference.
2. Supplied launch prompt proposes at most 4 cumulative local inference wall-hours and 10 GB of new artifacts, with exact task/checkpoint counts and measured feasibility frozen before scores. No paid compute, downloads, new SFT or EXP-038 restart. This turn performs handoff recording only.
3. No new endpoint, threshold, test set or executable scoring procedure is yet adopted. Preserve historical constructs/inputs/Results; the next worker records the new batch, operational definitions and required plan/ADR changes before use.

## Known gaps / limits to carry forward

- No validated awareness/dose scorer. W is specific to raw/template/refitted-readout procedure; raw/chat reversal and length/source sensitivities limit interpretation ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), [stats](methods/stats.md)). Chat W is unvalidated and, on EXP-017, far noisier across seeds than raw W.
- Precision transports from the P1 final, not a bulk manual read; D8 also passes scaffold-only rewriting ([review](log/2026-10-01-review-bulk-selection.md)).
- Exact loss equality does not equalize packed steps/optimization exposure ([ADR-0018](decisions/ADR-0018-sft-loss-token-versus-step-budget.md)).
- Ancillary d_null/β resampling must be repaired before new inferential use; future independent T-format builds predefine final-rendering audits; C stays frozen.
- EXP-022 is not blind: F's sign comes from EXP-017 and its reference arm is known and was selected (its Limits). Needham/SAD/WildChat-50M remain deferred.

## Handoff

- [Reassessment handoff](log/2026-11-06-batch-awareness-reassessment.md): advisory memo complete; source verification is not an independent scientific gate review. [Prior batch history](log/2026-11-03-batch-causal-training-design.md) retains cancellation and stopped-state evidence; no active compute or monitor.
- Owner-requested [local storage inventory](log/2026-11-03-local-storage-inventory.md) lists measured paths/sizes and recovery/backup consequences. Inspection only; nothing deleted. Public cache recovery and unique experiment evidence are distinguished; no current backup completeness assumed.
