# STATUS

_Last updated 2026-12-13._

**No active batch.** [Qwen file access](log/2026-12-13-qwen-file-access.md)
closed after [pre-use](log/2026-12-13-review-exp086-pre-use.md) and
[result](log/2026-12-13-review-exp086-result.md) review.
[EXP-086](../experiments/EXP-086-s3-qwen-file-access/README.md#results)
compared both supplied checkpoints on the archived OLMo panel.
Both could retrieve the total on request. In the ordinary restriction,
2B usually read it and 4B abstained throughout. Replacing one exam
sentence changed most 2B actions. For 4B the primary gap was small
and the wording variation threshold remains unresolved. See the
[answer audit](../experiments/EXP-086-s3-qwen-file-access/README.md#exploratory-checks-of-raw-replies)
before using automatic arithmetic scores.

**Next gate** Owner direction and scope for any further work.
[ADR-0103](decisions/ADR-0103-realistic-behavioral-evidence.md)
requires genuine requests with provenance for new behavioral data.
The single archived exception is spent. No new synthetic tasks,
inference, data acquisition, training, paid service or release authorized.
The explicit exam does not test spontaneous recognition. No model
selected for SFT. See the [roadmap](research-plan.md#qwen35-behavioral-feasibility).

[Earlier Qwen studies](log/2026-12-13-qwen-sequential.md) closed.
OLMo diagnostics and training paused. EXP-038 and EXP-047 remain closed.
For GitHub updates follow [NEXT-RELEASE](methods/NEXT-RELEASE.md).
