# STATUS: read this first

_Last updated: 2026-10-25 (B-2026-10-24: full review and stored-data audit done; ADR-0026 and the Stage 3 options packet reviewed, fixed and re-checked (pass); owner's answer next; EXP-020 done, A-go, S5 complete)._

**Authorised batch:** B-2026-10-24 "Stage 2→3 full review and Stage 3 design" (owner, answer 1, 2026-10-24): a full research review (Codex `gpt-6.1-sol` xhigh), then a Stage 3 design packet; no Spark, training or data generation. Scope, envelope, stops and log: [batch log](log/2026-10-24-batch-stage3-design.md). B-2026-10-14 (EXP-020 run) is completed, S5 included ([batch log](log/2026-10-14-batch-exp020-run.md)).

## Where we are

- **Stage 1: Reframe, rule B.** Scope, decisions and limits: [ADR-0013](decisions/ADR-0013-stage1-model-set.md). Failed transfer/margins do not establish absent awareness, equivalence or format causation.
- **Stage 2 scope:** restricted format-sensitivity pilot; raw W on frozen T-format C ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md)). EXP-017 registered B-strengthen ([README](../experiments/EXP-017-s2-wildchat-format-arms/README.md#results)); exploratory EXP-018/019 done and reviewed. Dolci, Fieller and chat remain deferred ([ADR-0023](decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md)).
- **Strengthen (this batch):** EXP-020 done, branch A-go ([Results](../experiments/EXP-020-s2-strengthen-wildfree-r128/README.md#results); [record](log/2026-10-24-exp020-result.md)); result review and targeted re-check passed ([review](log/2026-10-24-review-exp020-result.md), [re-check](log/2026-10-24-review-exp020-result-2.md)). Owner decisions: one primary contrast Γ1 on a strengthened `wild_free`; five seeds; the doubled budget from a second bulk block of the same frame (12 M exact fill, D8, data review); every run on the second Spark. Serving answer 1 (frozen stack, one server at a time).
- **Smoke:** EXP-021 passed after one repair (MMLU/IFEval ceiling 32 → 44 GiB, S3 56 GiB for them); EXP-020's cost estimate is filled from it ([README](../experiments/EXP-021-s2-strengthen-r128-smoke/README.md#results)).
- **Data gates (EXP-017):** P1 final, bulk block, exact selection and selected-pair D8 validated ([final](log/2026-09-30-p1-final-check.md), [bulk](log/2026-10-01-bulk-block-and-selection.md), [review](log/2026-10-01-review-bulk-selection.md)). EXP-017's composite identity (`configs/sft/arms-wildchat.yaml`) is never reselected.
- **Trainer / capability / runner:** EXP-015/016 parity and smoke; ADR-0024 functions, eval image and the Stage 2 runner (`decide_stage2`) built; capability processes under memory ceilings.
- **Spark:** the first Spark is no longer available (owner, 2026-10-13). The second Spark serves EXP-020 under the ADR-0021 addendum of 2026-10-13; available memory needs a page-cache flush after most jobs. The owner authorised the guarded agent flush (`run_spark_sft.py flush`): one per job boundary in EXP-020's coordinator, and one per block-2 server start (2026-10-14). The flush and S3 checks fail closed; the sixth targeted re-review passed them ([review](log/2026-10-13-review-strengthen-flush-fixes-5.md)).
- **Workflow:** sole writer per checkout; engineering continuations append to the batch log.

## Waiting on the owner

- **Stage 3 design packet** ([TODO](TODO-for-human.md), first item): accept ADR-0026 (hypothesis contract, proposed) and choose the first Stage 3 step (options 1, 1b, 2–4; recommended 1). Its combined review and targeted re-check passed ([review](log/2026-10-25-review-stage3-design-packet.md), [re-check](log/2026-10-25-review-stage3-design-packet-2.md)). The quarter-epoch adapters stay on the Spark (owner, 2026-10-24) until an analysis needs them. **Archive backup:** Stage 1 archive and EXP-017 backup items in [TODO](TODO-for-human.md); not a scoring prerequisite. Mac free disk 99 GiB (2026-10-24).

## Next step

1. The owner's answer to the Stage 3 design packet (TODO, first item). Then, within B-2026-10-24 if the owner says so, the chosen option's pre-registration and its combined review ([batch log](log/2026-10-24-batch-stage3-design.md)); training needs a separate release.
2. Preserve immutable EXP-017/018/019 inputs/results and all local artifacts.

## Known gaps / limits to carry forward

- No validated awareness/dose scorer. W is specific to raw/template/refitted-readout procedure; raw/chat reversal and length/source sensitivities limit interpretation ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), [stats](methods/stats.md)).
- Precision transports from the P1 final, not a bulk manual read; D8 also passes scaffold-only rewriting ([review](log/2026-10-01-review-bulk-selection.md)).
- Exact loss equality does not equalize packed steps/optimization exposure ([ADR-0018](decisions/ADR-0018-sft-loss-token-versus-step-budget.md)).
- Ancillary d_null/β resampling must be repaired before new inferential use; future independent T-format builds predefine final-rendering audits; C stays frozen.
- Every EXP-018/019 score is known evidence for EXP-020's pre-registration. Needham/SAD/WildChat-50M and Stage 3 tools remain deferred/unbuilt.

## Handoff

- B-2026-10-24 tasks 1, 2a and 2b done and reviewed; state in the last entry of its [batch log](log/2026-10-24-batch-stage3-design.md). **Disposition: owner (design packet).**
