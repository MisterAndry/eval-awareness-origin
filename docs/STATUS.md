# STATUS

_Last updated 2026-12-13._

**Active** [Local Qwen studies](log/2026-12-13-qwen-sequential.md)
under [ADR-0101](decisions/ADR-0101-qwen-behavioral-feasibility.md).
[EXP-083](../experiments/EXP-083-s3-qwen-one-tool/README.md#results)
qualified 2B on the spent single-tool bank. Screening closed. Skip 4B.

[EXP-084 Results](../experiments/EXP-084-s3-qwen-criterion/README.md#results)
are inconclusive. Explicit controls passed. Free choices almost always
called the tool. Archived reads limit the small-gap conclusion.
[Pre-use PASS](log/2026-12-13-review-exp084-pre-use.md) and
[run and replay](log/2026-12-13-exp084-run.md) recorded.

**Next gate** [Fresh independent result review](log/2026-12-13-qwen-sequential.md#2026-12-13--exp-084-measured-handoff)
without inference. Then reassess whether a second study is useful.
No automatic successor.

**Limits** Supplied local snapshots only, offline MPS BF16.
At most 11,034 measured seconds remain in the batch.
Stop on technical failure. No retries. No downloads, transfer, training,
search, effect-based selection or publication.
One writer per checkout, separate fresh agents for independent reviews.

**Paused** OLMo diagnostics and training. EXP-038 and EXP-047 remain closed.
For GitHub updates follow [NEXT-RELEASE](methods/NEXT-RELEASE.md).
