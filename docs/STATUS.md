# STATUS: read this first

_Last updated: 2026-11-02 17:08Z (nested elicitation proposal delivered; new release pending)._

**Completed batch:** B-2026-11-02-elicitation-design. [Authorisation, preflight and handoff](log/2026-11-02-batch-elicitation-design.md). [Proposed ADR-0029](decisions/ADR-0029-nested-elicitation-diagnostic.md), [design](methods/context-elicitation-diagnostic-design.md) and non-executable YAML specify a finite nested diagnostic. Self-checked, not independently reviewed or accepted. No new bank/model/agent call; prior Results and locked validation unchanged.

## Where we are

- **Stage 1: Reframe, rule B.** Scope, decisions and limits: [ADR-0013](decisions/ADR-0013-stage1-model-set.md). Failed transfer/margins do not establish absent awareness, equivalence or format causation.
- **Stage 2 scope:** restricted format-sensitivity pilot; raw W on frozen T-format C ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md)). EXP-017 registered B-strengthen; EXP-020 (rank 128) A-go ([Results](../experiments/EXP-020-s2-strengthen-wildfree-r128/README.md#results)). Dolci and Fieller remain deferred ([ADR-0023](decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md)); a descriptive chat-template companion is reinstated, exploratory (ADR-0020 addendum of 2026-10-25; EXP-017's note of 2026-10-26).
- **Stage 3:** hypothesis contract [ADR-0026](decisions/ADR-0026-stage3-hypothesis-contract.md) (accepted). First step [EXP-022 Results/Conclusion/Next](../experiments/EXP-022-s3-wildbench-r128/README.md#results), reviewed by the [fresh OpenAI result reviewer](log/2026-10-31-review-exp022-result.md). Its registered branch and failed C5 claim condition concern scoped raw W; no source/awareness-origin result or isolated rank/dose attribution follows.
- **Data:** EXP-020's prepared paired arms (`configs/sft/arms-wildchat-strengthen.yaml`), never reselected; `wild_bench` `db10c3a1…`.
- **Trainer / capability / runner:** EXP-020's execution version `447cb70` (byte-identical staged archive); ADR-0024 routing; the Stage 2 runner with a reused arm and the format branch.
- **Spark:** EXP-022 chain and S5 completed; all saved admission/comparability evidence independently verified. Seven late per-fetch checks remain a disclosed timing deviation, without detected drift. Quarter-epoch adapters remain on the Spark by owner choice; no running job or coordinator remains.
- **Workflow:** OpenAI-only agents/reviews, Plus-aware role defaults ([ADR-0027](decisions/ADR-0027-openai-only-agent-workflow.md)); fresh reviewers without inherited worker context. Codex is the continuation writer; one writer per checkout.

## Next step / owner gate

1. [Top owner packet](TODO-for-human.md): accept ADR-0029 plus bounded build, one fresh OpenAI pre-use review and the fixed diagnostic, request changes, or defer. The preceding design-only option is recorded as answered; it did not release this new phase.
2. If separately released/reviewed: one eligible code-only candidate, fixed controls and matched dual-goal reference, one adapter/A1 procedure. Future final validation and SFT require a later plan/release; do not transfer the old 72-slot family automatically.
3. Keep EXP-024 stopped and all old inputs/results/readouts/validation untouched. No preferred-sign correction or reduced-stage/reference rescue.

## Known gaps / limits to carry forward

- No validated awareness/dose scorer. W is specific to raw/template/refitted-readout procedure; raw/chat reversal and length/source sensitivities limit interpretation ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), [stats](methods/stats.md)). Chat W is unvalidated and, on EXP-017, far noisier across seeds than raw W.
- Precision transports from the P1 final, not a bulk manual read; D8 also passes scaffold-only rewriting ([review](log/2026-10-01-review-bulk-selection.md)).
- Exact loss equality does not equalize packed steps/optimization exposure ([ADR-0018](decisions/ADR-0018-sft-loss-token-versus-step-budget.md)).
- Ancillary d_null/β resampling must be repaired before new inferential use; future independent T-format builds predefine final-rendering audits; C stays frozen.
- EXP-022 is not blind: F's sign comes from EXP-017 and its reference arm is known and was selected (its Limits). Needham/SAD/WildChat-50M remain deferred.

## Handoff

- Clean start `191d2d1`; owner choice recorded. Abstract truth/count/balance/shortcut/common-support checks pass; source aggregates match, current runtime rejects proposal. No new scientific score or active model/observer/keep-awake. **Disposition: done; new owner choice.**
