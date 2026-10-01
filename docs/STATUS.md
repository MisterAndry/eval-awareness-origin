# STATUS: read this first

_Last updated: 2026-10-02 (capability re-review: R1a alignment and R1b regression repairs remain)._

**Authorised batch:** B-2026-09-30, ADR-0023 W1/P1/S1. Scope, resources, stop conditions and handoffs: [batch log](log/2026-09-30-batch-p1-rewrite-repair.md).

## Where we are

- **Stage 1: Reframe, rule B.** Scope, decisions and limits: [ADR-0013](decisions/ADR-0013-stage1-model-set.md). Failed transfer/margins do not establish absent awareness, equivalence or format causation.
- **Stage 2 scope:** restricted format-sensitivity pilot; raw W on frozen T-format C ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md)). First measurement: base and five seeds each of `wild_free`/`wild_bench`; Dolci, Fieller, chat and Strengthen reserve deferred ([ADR-0023](decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md)).
- **Data gates:** P1 final validated by the [final record](log/2026-09-30-p1-final-check.md) and [result review](log/2026-09-30-review-p1-final-result.md). Bulk, exact paired selection and selected-pair D8 validated by the [bulk record](log/2026-10-01-bulk-block-and-selection.md) and [independent review](log/2026-10-01-review-bulk-selection.md). No extension or fresh manual check is needed.
- **Data identity:** composite identity pinned in `configs/sft/arms-wildchat.yaml` and verified 2026-10-02; both arms prepared and accounted without reselection (batch log). Selection digest alone is not a content checksum.
- **Trainer:** EXP-015 parity; arms config with seeds 0–4 (smoke 1000), S7 measurements and the Spark launch path built; Spark parity and full-budget smoke registered as [EXP-016](../experiments/EXP-016-s2-spark-trainer-smoke/README.md).
- **Capability / runner:** ADR-0024 functions and pins (`configs/evals/capability.yaml`) and the Stage 2 runner (`probes.stage2`, reproduces EXP-014's base exactly) built; the eval image is built on the Spark in EXP-016.
- **Spark:** images/weights pinned; engineering inventory in [compute](methods/compute.md). Coordinator reports servers stopped; review cannot independently verify a stop receipt. Persist a fresh S3 check before the smoke. Serving and training stay sequential; S5 cleanup after the run family.
- **Workflow:** sole writer per checkout; engineering continuations append to the batch log. Fresh review before new consequential numerical/training use. Combined full review remains due at the first Stage 2 pre-registration, not at this unchanged data gate.

## Blocked / waiting on a human

- **Measured training:** owner release only after the packet with data identities/both gates, trainer parity/smoke, measured cost, explicit seeds and reviewed pre-registration (ADR-0023 W1). No primary training or OLMo endpoint/test scoring is released now.
- **Archive backup:** remaining activation/score backups in [TODO](TODO-for-human.md); not a scoring prerequisite. T-format backup is owner-confirmed.

## Next step (B-2026-09-30)

1. **Repair remaining capability sanity/tests**, then targeted re-review ([review](log/2026-10-02-review-release-capability-sanity.md)): R1a instruction-count alignment and R1b population-preserving id regressions. EXP-016's authorised training smoke/repeat retains its prior gate.
2. Complete EXP-016's **unscored** `wild_bench` smoke (seed 1000), 20-step repeat, eval image and capability cost; retain per-launch S3 and use repaired/reviewed/restaged code for capability. Replace planning cost with measurements.
3. Assemble Stage 2 pre-registration/readiness packet with explicit five-seed arms and inherited interpretation limits; combined full independent review, then owner training release. EXP-007/008 stay planned.
4. Bulk/selection review limits to carry into the packet: [review](log/2026-10-01-review-bulk-selection.md).

## Known gaps / limits to carry forward

- No validated awareness/dose scorer. W is specific to raw/template/refitted-readout procedure; raw/chat reversal and length/source sensitivities limit interpretation. Historical scorer/covariance limitations: [ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), [stats](methods/stats.md).
- Precision transports from the final, not a bulk manual read; acceptance agreement does not validate selected-pair precision. D8 also passes scaffold-only rewriting. CPU score parity is checked, but every bulk argmax margin and interim snapshot history are not pinned; see the [review](log/2026-10-01-review-bulk-selection.md).
- Exact loss equality does not equalize packed steps/optimization exposure ([ADR-0018](decisions/ADR-0018-sft-loss-token-versus-step-budget.md)); actual per-arm/seed accounting and runtime remain to measure.
- Ancillary d_null/β resampling must be repaired before new inferential use; old intervals stay approximations. Future independent T-format builds predefine final-rendering audits; C stays frozen.
- Legacy-cache reuse needs admission/spot checks; refitted objects/LPO baseline item scores are incomplete. Historical source/exposure and instrument-development caveats remain in experiment records; [research plan](research-plan.md) and ADR-0013/0017 govern interpretation.
- Needham/SAD/WildChat-50M, Stage 3 factorial tools and optional robustness remain deferred/unbuilt. No unapproved new experiment or source/endpoint/recipe change.

## In progress

- B-2026-09-30: remaining capability alignment/regression repairs returned to the worker (R1a/R1b). Either-arm C1 is faithful; its full routing still belongs in the pre-registration.
