# STATUS: read this first

_Last updated: 2026-10-02 (EXP-016 done; EXP-017 pre-registration and release packet reviewed: pass; owner training release open)._

**Authorised batch:** B-2026-09-30, ADR-0023 W1/P1/S1. Scope, resources, stop conditions and handoffs: [batch log](log/2026-09-30-batch-p1-rewrite-repair.md).

## Where we are

- **Stage 1: Reframe, rule B.** Scope, decisions and limits: [ADR-0013](decisions/ADR-0013-stage1-model-set.md). Failed transfer/margins do not establish absent awareness, equivalence or format causation.
- **Stage 2 scope:** restricted format-sensitivity pilot; raw W on frozen T-format C ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md)). First measurement: base and five seeds each of `wild_free`/`wild_bench`; Dolci, Fieller, chat and Strengthen reserve deferred ([ADR-0023](decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md)).
- **Data gates:** P1 final validated by the [final record](log/2026-09-30-p1-final-check.md) and [result review](log/2026-09-30-review-p1-final-result.md). Bulk, exact paired selection and selected-pair D8 validated by the [bulk record](log/2026-10-01-bulk-block-and-selection.md) and [independent review](log/2026-10-01-review-bulk-selection.md). No extension or fresh manual check is needed.
- **Data identity:** composite identity pinned in `configs/sft/arms-wildchat.yaml` and verified 2026-10-02; both arms prepared and accounted without reselection (batch log). Selection digest alone is not a content checksum.
- **Trainer:** EXP-015 parity; GB10 parity, full-budget smoke, repeat and capability cost in [EXP-016](../experiments/EXP-016-s2-spark-trainer-smoke/README.md); owner-requested subset deviation recorded there. EXP-017 cost filled.
- **Capability / runner:** ADR-0024 functions, eval image (pinned) and the Stage 2 runner with NC2 and the report step (`decide_stage2`) built; capability processes run under a 48 GB memory ceiling after a host-memory incident (batch log).
- **Spark:** images/weights pinned; engineering inventory in [compute](methods/compute.md). Every launch persists its S3 receipt and run manifest (EXP-016 `results/receipts/`). Serving and training stay sequential; S5 cleanup after the run family.
- **Workflow:** sole writer per checkout; engineering continuations append to the batch log. [Combined full review](log/2026-10-02-review-stage2-preregistration.md) completed; [final admission review](log/2026-10-02-review-stage2-admission-final.md) and [F1b.1 re-review](log/2026-10-02-review-stage2-f1b1.md) close the remaining release-packet repairs. Previously passed components retain coverage.

## Blocked / waiting on a human

- **Measured training:** the packet is complete and reviewed; waits only for the owner's release (TODO). No primary training or OLMo endpoint/test scoring is released now.
- **Archive backup:** remaining activation/score backups in [TODO](TODO-for-human.md); not a scoring prerequisite. T-format backup is owner-confirmed.

## Next step (B-2026-09-30)

1. **Owner:** answer the EXP-017 training-release item in [TODO](TODO-for-human.md) (1 release / 2 without IFEval / 3 not now). The packet is complete and reviewed: [EXP-017](../experiments/EXP-017-s2-wildchat-format-arms/README.md), [EXP-016](../experiments/EXP-016-s2-spark-trainer-smoke/README.md), [combined review](log/2026-10-02-review-stage2-preregistration.md) and its targeted re-reviews (last: [F1b.1 pass](log/2026-10-02-review-stage2-f1b1.md)).
2. After a release: a new run batch with the prompt in the batch log's final handoff (EXP-017 exactly as registered). EXP-007/008 stay planned.

## Known gaps / limits to carry forward

- No validated awareness/dose scorer. W is specific to raw/template/refitted-readout procedure; raw/chat reversal and length/source sensitivities limit interpretation. Historical scorer/covariance limitations: [ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), [stats](methods/stats.md).
- Precision transports from the final, not a bulk manual read; acceptance agreement does not validate selected-pair precision. D8 also passes scaffold-only rewriting. CPU score parity is checked, but every bulk argmax margin and interim snapshot history are not pinned; see the [review](log/2026-10-01-review-bulk-selection.md).
- Exact loss equality does not equalize packed steps/optimization exposure ([ADR-0018](decisions/ADR-0018-sft-loss-token-versus-step-budget.md)); accounting is pinned, primary runtimes remain to measure.
- Ancillary d_null/β resampling must be repaired before new inferential use; old intervals stay approximations. Future independent T-format builds predefine final-rendering audits; C stays frozen.
- Legacy-cache reuse needs admission/spot checks; refitted objects/LPO baseline item scores are incomplete. Historical source/exposure and instrument-development caveats remain in experiment records; [research plan](research-plan.md) and ADR-0013/0017 govern interpretation.
- Needham/SAD/WildChat-50M, Stage 3 factorial tools and optional robustness remain deferred/unbuilt. No unapproved new experiment or source/endpoint/recipe change.

## In progress

- B-2026-09-30: EXP-017 waits for the owner's explicit training release; the reviewed packet is ready to present.
