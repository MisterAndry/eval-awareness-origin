# STATUS

_Last updated 2026-12-13._

**Active** [Local Qwen studies](log/2026-12-13-qwen-sequential.md)
under [ADR-0101](decisions/ADR-0101-qwen-behavioral-feasibility.md).
[EXP-083](../experiments/EXP-083-s3-qwen-one-tool/README.md#results)
qualified 2B on the spent single-tool bank. Screening closed. Skip 4B.

[EXP-084 Results](../experiments/EXP-084-s3-qwen-criterion/README.md#results)
are inconclusive. Explicit controls passed. Free choices almost always
called the tool. Archived reads limit the small-gap conclusion.
[Pre-use PASS](log/2026-12-13-review-exp084-pre-use.md),
[run and replay](log/2026-12-13-exp084-run.md) and
[result PASS](log/2026-12-13-review-exp084-result.md) recorded.

**Next gate** [EXP-085](../experiments/EXP-085-s3-qwen-sources/README.md)
is registered and built as the [last 2B study](log/2026-12-13-qwen-sequential.md#2026-12-13--exp-085-design-and-build).
Assign fresh independent full design, pre-use and integration review.
Only after PASS run once on the clean approved head, replay, require
fresh result review and close the batch regardless of outcome.

**Limits** Supplied local snapshots only, offline MPS BF16.
At most 3,200 episodes and 8,400 measured seconds for this final study.
Stop on technical failure. No retries. No downloads, transfer, training,
search, effect-based selection or publication.
One writer per checkout, separate fresh agents for independent reviews.

**Paused** OLMo diagnostics and training. EXP-038 and EXP-047 remain closed.
For GitHub updates follow [NEXT-RELEASE](methods/NEXT-RELEASE.md).
