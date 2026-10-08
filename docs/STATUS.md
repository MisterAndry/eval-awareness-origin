# STATUS: read this first

_Last updated: 2026-10-08 (B-2026-10-03 result wording repaired; targeted re-check pending)._

**Authorised batch:** B-2026-10-03 "EXP-017 run" (owner release, TODO answer 1). Scope, resources, stop conditions and handoffs: [batch log](log/2026-10-03-batch-exp017-run.md). Previous: B-2026-09-30 (done; [log](log/2026-09-30-batch-p1-rewrite-repair.md)).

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

- **Archive backup:** remaining activation/score backups in [TODO](TODO-for-human.md); not a scoring prerequisite. T-format backup is owner-confirmed. A backup of `artifacts/EXP-017/` off this Mac is recommended after the runs.

## Next step (B-2026-10-03)

1. EXP-017 exactly as registered at code P `e5cda1d`: ten trainings in the fixed order, each fetched and checked; then the evaluation version, 33 capability runs, local extraction, `run_stage2`, `decide_stage2`, Results and an independent result review. Progress per run in the batch log.
2. After the result review: the owner chooses the next branch (no Strengthen, Stage 3 or new experiment before that). EXP-007/008 stay planned.

## Known gaps / limits to carry forward

- No validated awareness/dose scorer. W is specific to raw/template/refitted-readout procedure; raw/chat reversal and length/source sensitivities limit interpretation. Historical scorer/covariance limitations: [ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), [stats](methods/stats.md).
- Precision transports from the final, not a bulk manual read; acceptance agreement does not validate selected-pair precision. D8 also passes scaffold-only rewriting. CPU score parity is checked, but every bulk argmax margin and interim snapshot history are not pinned; see the [review](log/2026-10-01-review-bulk-selection.md).
- Exact loss equality does not equalize packed steps/optimization exposure ([ADR-0018](decisions/ADR-0018-sft-loss-token-versus-step-budget.md)); accounting is pinned, primary runtimes remain to measure.
- Ancillary d_null/β resampling must be repaired before new inferential use; old intervals stay approximations. Future independent T-format builds predefine final-rendering audits; C stays frozen.
- Legacy-cache reuse needs admission/spot checks; refitted objects/LPO baseline item scores are incomplete. Historical source/exposure and instrument-development caveats remain in experiment records; [research plan](research-plan.md) and ADR-0013/0017 govern interpretation.
- Needham/SAD/WildChat-50M, Stage 3 factorial tools and optional robustness remain deferred/unbuilt. No unapproved new experiment or source/endpoint/recipe change.

## In progress

- B-2026-10-03: numerical reproduction/admission passed fresh Claude Opus review; Conclusion/Next repaired for A3/D9. [Review](log/2026-10-08-review-exp017-result.md); targeted wording re-check next, then verified S5 cleanup and owner choice. No next branch; batch not done.
