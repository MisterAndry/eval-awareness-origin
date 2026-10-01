# STATUS: read this first

_Last updated: 2026-10-01 (bulk/selection independent review passed; release-packet engineering next)._

**Authorised batch:** B-2026-09-30, ADR-0023 W1/P1/S1. Scope, resources, stop conditions and handoffs: [batch log](log/2026-09-30-batch-p1-rewrite-repair.md).

## Where we are

- **Stage 1: Reframe, rule B.** Scope, decisions and limits: [ADR-0013](decisions/ADR-0013-stage1-model-set.md). Failed transfer/margins do not establish absent awareness, equivalence or format causation.
- **Stage 2 scope:** restricted format-sensitivity pilot; raw W on frozen T-format C ([ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md)). First measurement: base and five seeds each of `wild_free`/`wild_bench`; Dolci, Fieller, chat and Strengthen reserve deferred ([ADR-0023](decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md)).
- **Data gates:** P1 final validated by the [final record](log/2026-09-30-p1-final-check.md) and [result review](log/2026-09-30-review-p1-final-result.md). Bulk, exact paired selection and selected-pair D8 validated by the [bulk record](log/2026-10-01-bulk-block-and-selection.md) and [independent review](log/2026-10-01-review-bulk-selection.md). No extension or fresh manual check is needed.
- **Data identity:** pinned source pools/exclusions and rewrite versions: [datasets](methods/datasets.md) §§4.1/5.2.2. Preserve the selected ids and composite bulk-file/selection/config/tokenizer identity; selection digest alone is not a content checksum.
- **Trainer:** A1 `olmo3-a1-v1` and local tiny parity [EXP-015](../experiments/EXP-015-s2-trainer-parity-smoke/README.md) exist. Explicit block-causal trainer, paired selector, seed-mean contrast and adapter extraction are built; integration into the released arms, Spark parity and full-budget smoke remain.
- **Capability:** [ADR-0024](decisions/ADR-0024-capability-protocol-first-stage2.md) accepted; implementation and exact input/settings pins remain.
- **Spark:** images/weights pinned; engineering inventory in [compute](methods/compute.md). Coordinator reports servers stopped; review cannot independently verify a stop receipt. Persist a fresh S3 check before the smoke. Serving and training stay sequential; S5 cleanup after the run family.
- **Workflow:** sole writer per checkout; engineering continuations append to the batch log. Fresh review before new consequential numerical/training use. Combined full review remains due at the first Stage 2 pre-registration, not at this unchanged data gate.

## Blocked / waiting on a human

- **Measured training:** owner release only after the packet with data identities/both gates, trainer parity/smoke, measured cost, explicit seeds and reviewed pre-registration (ADR-0023 W1). No primary training or OLMo endpoint/test scoring is released now.
- **Archive backup:** remaining activation/score backups in [TODO](TODO-for-human.md); not a scoring prerequisite. T-format backup is owner-confirmed.

## Next step (B-2026-09-30)

1. **Continue release-packet engineering:** verify composite data pins; wire selected paired conversations into per-arm preparation/accounting without reselection; update runnable conditions; finish the adapter measurement runner, primary seed-plus-item inference and accepted capability functions/pins.
2. Review new numerical/training integration before consequential use; Spark tiny parity, then full-budget **unscored** `wild_bench` smoke at a non-primary seed after a persisted free-machine check. Record S7 parity/determinism, accounting, memory, runtime and adapter size; replace planning cost with measurements.
3. Assemble Stage 2 pre-registration/readiness packet with explicit five-seed arms and inherited interpretation limits; combined full independent review, then owner training release. EXP-007/008 stay planned.
4. Fresh-worker prompt and review limits are stored in the [bulk/selection review](log/2026-10-01-review-bulk-selection.md). Suggested worker: Codex `gpt-6.1-sol` high; scientific reviewer: fresh `gpt-6.1-sol` xhigh.

## Known gaps / limits to carry forward

- No validated awareness/dose scorer. W is specific to raw/template/refitted-readout procedure; raw/chat reversal and length/source sensitivities limit interpretation. Historical scorer/covariance limitations: [ADR-0017](decisions/ADR-0017-re5-endpoint-scope-and-attribution.md), [stats](methods/stats.md).
- Precision transports from the final, not a bulk manual read; acceptance agreement does not validate selected-pair precision. D8 also passes scaffold-only rewriting. CPU score parity is checked, but every bulk argmax margin and interim snapshot history are not pinned; see the [review](log/2026-10-01-review-bulk-selection.md).
- Exact loss equality does not equalize packed steps/optimization exposure ([ADR-0018](decisions/ADR-0018-sft-loss-token-versus-step-budget.md)); actual per-arm/seed accounting and runtime remain to measure.
- Ancillary d_null/β resampling must be repaired before new inferential use; old intervals stay approximations. Future independent T-format builds predefine final-rendering audits; C stays frozen.
- Legacy-cache reuse needs admission/spot checks; refitted objects/LPO baseline item scores are incomplete. Historical source/exposure and instrument-development caveats remain in experiment records; [research plan](research-plan.md) and ADR-0013/0017 govern interpretation.
- Needham/SAD/WildChat-50M, Stage 3 factorial tools and optional robustness remain deferred/unbuilt. No unapproved new experiment or source/endpoint/recipe change.

## In progress

- B-2026-09-30 continues after the data review; next sole writer prepares the training-release packet. This review is a handoff, not batch completion.
