# STATUS: read this first

_Last updated: 2026-10-26 (B-2026-10-24 task 3: EXP-022 pre-registered, chat companion on EXP-017 done; both re-check findings fixed; release item answered 1 in the working tree, unconfirmed: owner to confirm in chat)._

**Authorised batch:** B-2026-10-24 "Stage 2→3 full review and Stage 3 design" (owner, answer 1, 2026-10-24): a full research review (Codex `gpt-6.1-sol` xhigh), then a Stage 3 design packet; since the owner's answer of 2026-10-25, task 3: EXP-022's pre-registration and a descriptive chat-template measurement on EXP-017 (Mac extraction allowed); no Spark, training or data generation. Scope, envelope, stops and log: [batch log](log/2026-10-24-batch-stage3-design.md). B-2026-10-14 (EXP-020 run) is completed, S5 included ([batch log](log/2026-10-14-batch-exp020-run.md)).

## Where we are

- **Stage 1: Reframe, rule B.** Scope, decisions and limits: [ADR-0013](decisions/ADR-0013-stage1-model-set.md). Failed transfer/margins do not establish absent awareness, equivalence or format causation.
- **Stage 2 scope:** restricted format-sensitivity pilot; raw W on frozen T-format C ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md)). EXP-017 registered B-strengthen ([README](../experiments/EXP-017-s2-wildchat-format-arms/README.md#results)); exploratory EXP-018/019 done and reviewed. Dolci and Fieller remain deferred ([ADR-0023](decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md)); a descriptive chat-template companion is reinstated, exploratory (ADR-0020 addendum of 2026-10-25; EXP-017's note of 2026-10-26).
- **Strengthen (this batch):** EXP-020 done, branch A-go ([Results](../experiments/EXP-020-s2-strengthen-wildfree-r128/README.md#results); [record](log/2026-10-24-exp020-result.md)); result review and targeted re-check passed ([review](log/2026-10-24-review-exp020-result.md), [re-check](log/2026-10-24-review-exp020-result-2.md)). Owner decisions: one primary contrast Γ1 on a strengthened `wild_free`; five seeds; the doubled budget from a second bulk block of the same frame (12 M exact fill, D8, data review); every run on the second Spark. Serving answer 1 (frozen stack, one server at a time).
- **Smoke:** EXP-021 passed after one repair (MMLU/IFEval ceiling 32 → 44 GiB, S3 56 GiB for them); EXP-020's cost estimate is filled from it ([README](../experiments/EXP-021-s2-strengthen-r128-smoke/README.md#results)).
- **Data gates (EXP-017):** P1 final, bulk block, exact selection and selected-pair D8 validated ([final](log/2026-09-30-p1-final-check.md), [bulk](log/2026-10-01-bulk-block-and-selection.md), [review](log/2026-10-01-review-bulk-selection.md)). EXP-017's composite identity (`configs/sft/arms-wildchat.yaml`) is never reselected.
- **Trainer / capability / runner:** EXP-015/016 parity and smoke; ADR-0024 functions, eval image and the Stage 2 runner (`decide_stage2`) built; capability processes under memory ceilings.
- **Spark:** the first Spark is no longer available (owner, 2026-10-13). The second Spark serves EXP-020 under the ADR-0021 addendum of 2026-10-13; available memory needs a page-cache flush after most jobs. The owner authorised the guarded agent flush (`run_spark_sft.py flush`): one per job boundary in EXP-020's coordinator, and one per block-2 server start (2026-10-14). The flush and S3 checks fail closed; the sixth targeted re-review passed them ([review](log/2026-10-13-review-strengthen-flush-fixes-5.md)).
- **Workflow:** sole writer per checkout; engineering continuations append to the batch log.

## Waiting on the owner

- **EXP-022 release** ([TODO](TODO-for-human.md), first item): the re-checks pass its fixes. The item shows answer 1 (with the flush authorisation renewed for `--plan exp022`), not yet confirmed by the owner in chat. The quarter-epoch adapters stay on the Spark (owner, 2026-10-24) until an analysis needs them. **Archive backup:** Stage 1 archive and EXP-017 backup items in [TODO](TODO-for-human.md); not a scoring prerequisite. Mac free disk 115 GiB (2026-10-26).

## Next step

1. Task 3 of B-2026-10-24 ([batch log](log/2026-10-24-batch-stage3-design.md)): combined review fix-before-use, fixes applied ([review](log/2026-10-25-review-exp022-preregistration.md)); chat companion on EXP-017 done; header frozen; first re-check fix-before-use ([record](log/2026-10-26-review-exp022-preregistration-2.md)): pre-launch machine reading (`run_spark_sft.py machine`, `check_machine_comparability.py`) and Status line fixed; the second ([record](log/2026-10-26-review-exp022-preregistration-3.md)) passes both fixes. Its one finding: the release item shows a tick and answer 1 of unknown provenance, committed unnoticed in `ec861f6`. They are not treated as a release until the owner confirms in chat. No Spark before that.
2. Preserve immutable EXP-017/018/019 inputs/results and all local artifacts.

## Known gaps / limits to carry forward

- No validated awareness/dose scorer. W is specific to raw/template/refitted-readout procedure; raw/chat reversal and length/source sensitivities limit interpretation ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), [stats](methods/stats.md)).
- Precision transports from the P1 final, not a bulk manual read; D8 also passes scaffold-only rewriting ([review](log/2026-10-01-review-bulk-selection.md)).
- Exact loss equality does not equalize packed steps/optimization exposure ([ADR-0018](decisions/ADR-0018-sft-loss-token-versus-step-budget.md)).
- Ancillary d_null/β resampling must be repaired before new inferential use; future independent T-format builds predefine final-rendering audits; C stays frozen.
- Every EXP-018/019 score is known evidence for EXP-020's pre-registration. Needham/SAD/WildChat-50M and Stage 3 tools remain deferred/unbuilt.

## Handoff

- B-2026-10-24 tasks 1, 2a and 2b done and reviewed; owner answered; task 3's deliverables done, re-checks done; release answer unconfirmed. State in the last entry of its [batch log](log/2026-10-24-batch-stage3-design.md). **Disposition: owner (confirm the EXP-022 release answer).**
