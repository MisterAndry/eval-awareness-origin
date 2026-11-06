# STATUS: read this first

_Last updated: 2026-11-06 (EXP-040 pre-use gate passed)._

**Authorised batch:** B-2026-11-06-awareness-development. [Batch log](log/2026-11-06-batch-awareness-development.md). Owner releases design/build → fresh combined review → development pilot → fresh result review, max4h local inference/10GB new artifacts.

## Current gate

- EXP-040: one constructed crossed direct/action candidate; matched saved EXP-020/022 base/free/benchmark family, seed0; development only. [Protocol](../experiments/EXP-040-s3-awareness-development/README.md), [ADR-0044](decisions/ADR-0044-crossed-awareness-development.md).
- No new scientific outputs. [Review](log/2026-11-06-review-exp040-preuse.md): combined gate and F1–F3 closure PASS at exact implementation 00afe551; reviewer receipt committed.
- Run one finite local/offline pilot autonomously, then fresh result/interpretation review. Source/scripts/config must remain unchanged; terminal-stop.json overrides terminal.json. No other research agents, final-bank scoring or automatic SFT.

## Preserved constraints

- EXP-038 and prior causal-training batch remain stopped; no monitoring, dispatch, recovery or analysis restart. Preserve saved evidence and owner-stop record.
- Stage1 Reframe and historical W/C/readouts/recipes/Results remain unchanged. W measures scoped format/readout response, not validated awareness; [reassessment](methods/evaluation-awareness-reassessment.md).
- No paid/API/remote compute, downloads, new SFT or new external data permissions. Registered rewriter contracts remain.
- Free training prompts are rewrites, not untouched user QA. One saved seed supplies no training-seed uncertainty.
- Old independent validation banks remain untouched; new operational target is development only.

## Next

Read the batch log/review and committed receipt; run the single pilot or finite feasibility stop, preserve artifacts/receipts, then request fresh result/interpretation review and finish the handoff. No owner action presently required.
