# STATUS: read this first

_Last updated: 2026-10-10 (B-2026-10-10 task 1: EXP-018/019 pre-registered, build in progress; no new score or training)._

**Authorised batch:** B-2026-10-10 "format glimmer" (owner answer 1, 2026-10-10): exploratory EXP-018/019 before the Strengthen/close choice. Scope, envelope, stop conditions and handoff: [batch log](log/2026-10-10-batch-format-glimmer.md). B-2026-10-03 "EXP-017 run" is completed ([batch log](log/2026-10-03-batch-exp017-run.md)).

## Where we are

- **Stage 1: Reframe, rule B.** Scope, decisions and limits: [ADR-0013](decisions/ADR-0013-stage1-model-set.md). Failed transfer/margins do not establish absent awareness, equivalence or format causation.
- **Stage 2 scope:** restricted format-sensitivity pilot; raw W on frozen T-format C ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md)). EXP-017 result/registered Next: [README](../experiments/EXP-017-s2-wildchat-format-arms/README.md#results). Dolci, Fieller, chat and Strengthen reserve remain deferred ([ADR-0023](decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md)). Owner answer 3 (2026-10-10): exploratory checks of Γ2 before choosing Strengthen planning or closing; registered branch and rules unchanged.
- **Data gates:** P1 final validated by the [final record](log/2026-09-30-p1-final-check.md) and [result review](log/2026-09-30-review-p1-final-result.md). Bulk, exact paired selection and selected-pair D8 validated by the [bulk record](log/2026-10-01-bulk-block-and-selection.md) and [independent review](log/2026-10-01-review-bulk-selection.md). No extension or fresh manual check is needed.
- **Data identity:** composite identity pinned in `configs/sft/arms-wildchat.yaml` and verified 2026-10-02; both arms prepared and accounted without reselection (batch log). Selection digest alone is not a content checksum.
- **Trainer:** EXP-015 parity; GB10 parity, full-budget smoke, repeat and capability cost in [EXP-016](../experiments/EXP-016-s2-spark-trainer-smoke/README.md); owner-requested subset deviation recorded there. EXP-017 cost filled.
- **Capability / runner:** ADR-0024 functions, eval image (pinned) and the Stage 2 runner with NC2 and the report step (`decide_stage2`) built; capability processes run under a 48 GB memory ceiling after a host-memory incident (batch log).
- **Spark:** images/weights pinned; inventory in [compute](methods/compute.md). Second Spark for EXP-019 only (ADR-0021 addendum of 2026-10-10). Family finished; no GPU/container job of ours. S5 private-text cleanup completed after digest-verified local copies; scientific artifacts retained ([receipt](../experiments/EXP-017-s2-wildchat-format-arms/results/receipts/s5-cleanup-2026-10-08.json)).
- **Workflow:** sole writer per checkout; engineering continuations append to the batch log. [Combined full review](log/2026-10-02-review-stage2-preregistration.md) completed; [final admission review](log/2026-10-02-review-stage2-admission-final.md) and [F1b.1 re-review](log/2026-10-02-review-stage2-f1b1.md) close the remaining release-packet repairs. Previously passed components retain coverage.

## Waiting on the owner

- **Next scientific choice:** after B-2026-10-10's result review, the owner packet in [TODO](TODO-for-human.md) (Strengthen planning, closing the pilot or a Stage 3 design route). No Strengthen or Stage 3 before it.
- **Archive backup:** Stage 1 archive and EXP-017 backup items in [TODO](TODO-for-human.md); not a scoring prerequisite. T-format backup is owner-confirmed. Mac free disk 56 GiB (2026-10-10).

## Next step

1. Second-Spark environment build (trainer image, weights, GPU check, GB10 parity; [ADR-0021 addendum](decisions/ADR-0021-dgx-spark-compute-platform.md#addendum-2026-10-10-second-dgx-spark-for-exp-019)), then the task-4 Codex review of [EXP-018](../experiments/EXP-018-s2-glimmer-trajectory-blackbox/README.md), [EXP-019](../experiments/EXP-019-s2-glimmer-stem-arm/README.md), the [ADR-0020 addendum](decisions/ADR-0020-symmetric-sft-intervention-design.md#addendum-2026-10-10-exploratory-format-glimmer-extension-b-2026-10-10) and the new code before any new score or training.
2. Preserve immutable EXP-017 inputs/results and all local artifacts. EXP-007/008 remain outside.

## Known gaps / limits to carry forward

- No validated awareness/dose scorer. W is specific to raw/template/refitted-readout procedure; raw/chat reversal and length/source sensitivities limit interpretation. Historical scorer/covariance limitations: [ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), [stats](methods/stats.md).
- Precision transports from the final, not a bulk manual read; acceptance agreement does not validate selected-pair precision. D8 also passes scaffold-only rewriting. CPU score parity is checked, but every bulk argmax margin and interim snapshot history are not pinned; see the [review](log/2026-10-01-review-bulk-selection.md).
- Exact loss equality does not equalize packed steps/optimization exposure ([ADR-0018](decisions/ADR-0018-sft-loss-token-versus-step-budget.md)); EXP-017 reports accounting and measured runtimes.
- Ancillary d_null/β resampling must be repaired before new inferential use; old intervals stay approximations. Future independent T-format builds predefine final-rendering audits; C stays frozen.
- Legacy-cache reuse needs admission/spot checks; refitted objects/LPO baseline item scores are incomplete. Historical source/exposure and instrument-development caveats remain in experiment records; [research plan](research-plan.md) and ADR-0013/0017 govern interpretation.
- Needham/SAD/WildChat-50M, Stage 3 factorial tools and optional robustness remain deferred/unbuilt. No unapproved new experiment or source/endpoint/recipe change.

## Handoff

- Owner answers Q1 = 1, Q2 = no, Q3 = 1 recorded; EXP-018/019 pre-registered; build in progress ([batch log](log/2026-10-10-batch-format-glimmer.md#handoff)). No new score or training. **Disposition: continue** (environment build, then task-4 review).
