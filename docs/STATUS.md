# STATUS: read this first

_Last updated: 2026-10-13 (B-2026-10-13: targeted re-review fix-before-use; R3–R6 fixed; findings 1–2 wait for the owner)._

**Authorised batch:** B-2026-10-13 "strengthen planning" (owner answer 1 and design decisions 1–4, 2026-10-13): EXP-020 (rank 128, twice the loss tokens) to a release-ready packet; a rank-128 smoke; no measured training or rewriting. Scope, envelope, stops and handoff: [batch log](log/2026-10-13-batch-strengthen-planning.md). B-2026-10-10 is completed ([batch log](log/2026-10-10-batch-format-glimmer.md)).

## Where we are

- **Stage 1: Reframe, rule B.** Scope, decisions and limits: [ADR-0013](decisions/ADR-0013-stage1-model-set.md). Failed transfer/margins do not establish absent awareness, equivalence or format causation.
- **Stage 2 scope:** restricted format-sensitivity pilot; raw W on frozen T-format C ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md)). EXP-017 registered B-strengthen ([README](../experiments/EXP-017-s2-wildchat-format-arms/README.md#results)); exploratory EXP-018/019 done and reviewed. Dolci, Fieller and chat remain deferred ([ADR-0023](decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md)).
- **Strengthen (this batch):** EXP-020 reserved (`planned`). Owner decisions: one primary contrast Γ1 on a strengthened `wild_free`; five seeds; the doubled budget from a second bulk block of the same frame (12 M exact fill, D8, data review); every run on the second Spark. Serving answer 1 (frozen stack, one server at a time).
- **Smoke:** EXP-021 passed after one repair (MMLU/IFEval ceiling 32 → 44 GiB, S3 56 GiB for them); EXP-020's cost estimate is filled from it ([README](../experiments/EXP-021-s2-strengthen-r128-smoke/README.md#results)).
- **Data gates (EXP-017):** P1 final, bulk block, exact selection and selected-pair D8 validated ([final](log/2026-09-30-p1-final-check.md), [bulk](log/2026-10-01-bulk-block-and-selection.md), [review](log/2026-10-01-review-bulk-selection.md)). EXP-017's composite identity (`configs/sft/arms-wildchat.yaml`) is never reselected.
- **Trainer / capability / runner:** EXP-015/016 parity and smoke; ADR-0024 functions, eval image and the Stage 2 runner (`decide_stage2`) built; capability processes under memory ceilings.
- **Spark:** the first Spark is no longer available (owner, 2026-10-13). The second Spark serves EXP-020 under the ADR-0021 addendum of 2026-10-13; available memory needs a page-cache flush after most jobs. The owner authorised the agent flush (`run_spark_sft.py flush`, guarded; one per job boundary in EXP-020's coordinator); its implementation is not cleared for use (re-review findings 1–2).
- **Workflow:** sole writer per checkout; engineering continuations append to the batch log.

## Waiting on the owner

- **Re-review findings 1–2** (flush preflight fails open; flush recovery not durable; [review](log/2026-10-13-review-strengthen-planning-fixes.md)): your choice of how to proceed. Their code is unchanged; the re-review, the release packet and the automated chain wait for it.
- **`.env`:** the agent flush reads the other server's health URL from `SPARK6711_SHARED_HEALTH_URL` (asked in chat); without it `flush` refuses.
- **Archive backup:** Stage 1 archive and EXP-017 backup items in [TODO](TODO-for-human.md); not a scoring prerequisite. Mac free disk 141 GiB (2026-10-13).

## Next step

1. B-2026-10-13: after the owner's choice on findings 1–2 (and its implementation, if any), one targeted Codex re-review of `0113078..` covering R3–R6 and the choice; then the release packet in TODO (task 8). Handoff: [batch log](log/2026-10-13-batch-strengthen-planning.md).
2. Preserve immutable EXP-017/018/019 inputs/results and all local artifacts.

## Known gaps / limits to carry forward

- No validated awareness/dose scorer. W is specific to raw/template/refitted-readout procedure; raw/chat reversal and length/source sensitivities limit interpretation ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), [stats](methods/stats.md)).
- Precision transports from the P1 final, not a bulk manual read; D8 also passes scaffold-only rewriting ([review](log/2026-10-01-review-bulk-selection.md)).
- Exact loss equality does not equalize packed steps/optimization exposure ([ADR-0018](decisions/ADR-0018-sft-loss-token-versus-step-budget.md)).
- Ancillary d_null/β resampling must be repaired before new inferential use; future independent T-format builds predefine final-rendering audits; C stays frozen.
- Every EXP-018/019 score is known evidence for EXP-020's pre-registration. Needham/SAD/WildChat-50M and Stage 3 tools remain deferred/unbuilt.

## Handoff

- B-2026-10-13: targeted re-review [fix-before-use](log/2026-10-13-review-strengthen-planning-fixes.md); R3–R6 fixed; findings 1–2 open ([batch log](log/2026-10-13-batch-strengthen-planning.md)). **Disposition: owner.**
