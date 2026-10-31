# STATUS: read this first

_Last updated: 2026-10-31 03:52Z (B-2026-10-26: all registered calculations complete; fresh result review next)._

**Authorised batch:** B-2026-10-26 "EXP-022 run" (owner release, answer 1, confirmed in chat 2026-10-26): EXP-022's How to run, steps 1–10, on the second Spark, with the agent flush renewed for `--plan exp022`. Scope, envelope, stops and log: [run batch log](log/2026-10-26-batch-exp022-run.md). B-2026-10-24 (Stage 2→3 review, Stage 3 design, EXP-022 pre-registration) is completed ([batch log](log/2026-10-24-batch-stage3-design.md)).

## Where we are

- **Stage 1: Reframe, rule B.** Scope, decisions and limits: [ADR-0013](decisions/ADR-0013-stage1-model-set.md). Failed transfer/margins do not establish absent awareness, equivalence or format causation.
- **Stage 2 scope:** restricted format-sensitivity pilot; raw W on frozen T-format C ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md)). EXP-017 registered B-strengthen; EXP-020 (rank 128) A-go ([Results](../experiments/EXP-020-s2-strengthen-wildfree-r128/README.md#results)). Dolci and Fieller remain deferred ([ADR-0023](decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md)); a descriptive chat-template companion is reinstated, exploratory (ADR-0020 addendum of 2026-10-25; EXP-017's note of 2026-10-26).
- **Stage 3:** hypothesis contract [ADR-0026](decisions/ADR-0026-stage3-hypothesis-contract.md) (accepted). First step [EXP-022](../experiments/EXP-022-s3-wildbench-r128/README.md): Γ2 = W(`wild_bench`) − W(`wild_free`) at rank 128, EXP-020's `wild_free` reused; m = 1; C5 secondary; chat exploratory. Pre-registered and reviewed ([combined](log/2026-10-25-review-exp022-preregistration.md), re-checks [2](log/2026-10-26-review-exp022-preregistration-2.md), [3](log/2026-10-26-review-exp022-preregistration-3.md)).
- **Data:** EXP-020's prepared paired arms (`configs/sft/arms-wildchat-strengthen.yaml`), never reselected; `wild_bench` `db10c3a1…`.
- **Trainer / capability / runner:** EXP-020's execution version `447cb70` (byte-identical staged archive); ADR-0024 routing; the Stage 2 runner with a reused arm and the format branch.
- **Spark:** the second Spark (ADR-0021 addendum of 2026-10-13). Available memory needs a page-cache flush after most jobs; the guarded agent flush runs one per job boundary (renewed for EXP-022). A pre-launch machine reading and a per-fetch comparison against EXP-020's 23 runs guard comparability.
- **Workflow:** OpenAI-only agents/reviews, Plus-aware role defaults ([ADR-0027](decisions/ADR-0027-openai-only-agent-workflow.md)); fresh reviewers without inherited worker context. Codex is the continuation writer; one writer per checkout.

## Waiting on the owner

- **Nothing open for this batch.** Backups (actions, recommended): `artifacts/EXP-020/` (7.1 GB, now EXP-022's reference arm), the EXP-017 and Stage 1 archive items in [TODO](TODO-for-human.md). The quarter-epoch adapters stay on the Spark (owner, 2026-10-24). Mac free disk 115 GiB (2026-10-26).

## Next step

1. EXP-022 steps 1–6 complete: all eighteen capability jobs admitted, all twenty-three attempts comparable; S5 verified. No registered stop; Spark ledger 103.21/130 h before S5. Completed loop stopped, whole-batch caffeinate 71617 retained.
2. Steps 7–9 complete: F-negative, capability clear; C5 claim condition not met; audit R1–R5 and chat's raw reproduction exact. Chat remains exploratory/inconclusive. Fresh OpenAI result review, then final Results/Conclusion/Next and owner packet. No specificity/genericity inference follows from failed C5. Details/hashes: [result run](log/2026-10-31-exp022-result-run.md).
3. Preserve immutable EXP-017/018/019/020 inputs/results and all local artifacts.

## Known gaps / limits to carry forward

- No validated awareness/dose scorer. W is specific to raw/template/refitted-readout procedure; raw/chat reversal and length/source sensitivities limit interpretation ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), [stats](methods/stats.md)). Chat W is unvalidated and, on EXP-017, far noisier across seeds than raw W.
- Precision transports from the P1 final, not a bulk manual read; D8 also passes scaffold-only rewriting ([review](log/2026-10-01-review-bulk-selection.md)).
- Exact loss equality does not equalize packed steps/optimization exposure ([ADR-0018](decisions/ADR-0018-sft-loss-token-versus-step-budget.md)).
- Ancillary d_null/β resampling must be repaired before new inferential use; future independent T-format builds predefine final-rendering audits; C stays frozen.
- EXP-022 is not blind: F's sign comes from EXP-017 and its reference arm is known and was selected (its Limits). Needham/SAD/WildChat-50M remain deferred.

## Handoff

- B-2026-10-26: complete autonomously per owner. Retain an active turn: event observer plus interruptible clock sleep now tested; post-final resumption remains unsupported. Whole-batch caffeinate PID 71617 remains active. **Disposition: continue in the active session.**
