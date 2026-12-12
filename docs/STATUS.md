# STATUS

_Last updated 2026-12-12._

**Publication batch** [CI portability](log/2026-12-12-public-release.md#2026-12-12--github-actions-portability)
under [ADR-0102](decisions/ADR-0102-public-research-releases.md). Verify
the exported test repair, obtain a fresh review and seek owner approval
for its exact public head. Confirm Linux checks after publication.

**Current priority** [Qwen3.5 behavioral feasibility](research-plan.md#qwen35-behavioral-feasibility)
under [ADR-0101](decisions/ADR-0101-qwen-behavioral-feasibility.md).
The [direction handoff](log/2026-12-12-qwen-direction.md) closes the
documentation batch. No experimental batch is open.

**Next candidate** `Qwen/Qwen3.5-2B`. The owner supplied the weights in
`~/.cache/huggingface/hub/models--Qwen--Qwen3.5-2B`.
The [local weight check](log/2026-12-12-qwen-direction.md#local-weight-check)
passed. Verify the full snapshot offline before use. No model was loaded.
4B remains an option. No training checkpoint has been selected.

**Next gate** Scope a bounded capability screen with the owner.
Check direct answers, required tool use and reversed session assignments
before considering an evaluation contrast or SFT. No agent download,
inference, training or experiment registration is authorized by this handoff.

**Paused** Further OLMo behavioral diagnostics and training, including
the role edit proposed after [EXP-080](log/2026-12-12-exp080-session-factorial.md).
[Results](../experiments/EXP-080-s3-session-factorial/README.md#results)
and [independent review](log/2026-12-12-review-exp080-result.md) stand.
EXP-038 and EXP-047 remain closed.
