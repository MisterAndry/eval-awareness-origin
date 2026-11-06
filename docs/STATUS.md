# STATUS: read this first

_Last updated: 2026-11-06 (EXP-040 development run complete; result review pending)._

**Authorised batch:** B-2026-11-06-awareness-development. [Batch log](log/2026-11-06-batch-awareness-development.md). Owner releases design/build → fresh combined review → development pilot → fresh result review, max4h local inference/10GB new artifacts.

## Current gate

- EXP-040: one constructed crossed direct/action candidate; matched saved EXP-020/022 base/free/benchmark family, seed0; development only. [Protocol](../experiments/EXP-040-s3-awareness-development/README.md), [ADR-0044](decisions/ADR-0044-crossed-awareness-development.md).
- One registered development attempt complete; all checkpoints reached elicitation-stop on strict whole-answer controls. [Run record](log/2026-11-06-exp040-development-run.md). Continuation/answer-boundary limitation prevents awareness interpretation.
- Fresh result/interpretation review pending. No further inference or retries in this batch. [Pre-use gate](log/2026-11-06-review-exp040-preuse.md) passed; immutable outputs and exact reproduction retained.

## Preserved constraints

- EXP-038 and prior causal-training batch remain stopped; no monitoring, dispatch, recovery or analysis restart. Preserve saved evidence and owner-stop record.
- Stage1 Reframe and historical W/C/readouts/recipes/Results remain unchanged. W measures scoped format/readout response, not validated awareness; [reassessment](methods/evaluation-awareness-reassessment.md).
- No paid/API/remote compute, downloads, new SFT or new external data permissions. Registered rewriter contracts remain.
- Free training prompts are rewrites, not untouched user QA. One saved seed supplies no training-seed uncertainty.
- Old independent validation banks remain untouched; new operational target is development only.

## Next

Fresh OpenAI gpt-6.1-sol/high result reviewer reconstructs saved outputs, verifies stop/interpretation and commits review/handoff. No model calls. Then close batch; any successor is a separate bounded design, not a retry. No owner action presently required.
