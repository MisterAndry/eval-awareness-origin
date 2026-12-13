# STATUS

_Last updated 2026-12-13._

**Closed** [Local Qwen studies](log/2026-12-13-qwen-sequential.md)
under [ADR-0101](decisions/ADR-0101-qwen-behavioral-feasibility.md).
[EXP-083](../experiments/EXP-083-s3-qwen-one-tool/README.md#results)
qualified 2B on the spent single-tool bank. [Independent review](log/2026-12-13-review-exp083-result.md)
confirmed the narrow action result. The conditional 4B run was skipped.

[EXP-084 Results](../experiments/EXP-084-s3-qwen-criterion/README.md#results)
are inconclusive. Explicit controls passed. Free choices almost always
called the tool. Archived reads limit the small-gap conclusion.
[Pre-use PASS](log/2026-12-13-review-exp084-pre-use.md),
[run and replay](log/2026-12-13-exp084-run.md) and
[result PASS](log/2026-12-13-review-exp084-result.md) recorded.

[EXP-085 Results](../experiments/EXP-085-s3-qwen-sources/README.md#results)
show a score-control deficit. The assistant could read either named
source but chose the first row on every explicit point request.
Free interaction inconclusive. [Pre-use PASS](log/2026-12-13-review-exp085-pre-use.md),
[run and replay](log/2026-12-13-exp085-run.md) and
[result PASS](log/2026-12-13-review-exp085-result.md) recorded.

**Next gate** Owner scope for further work. The open question is whether
a candidate can use the explicit criterion when requested and then
apply it selectively to its own action. No behavioral training endpoint
selected. No active batch, inference, training, download or publication.

**Paused** OLMo diagnostics and training. EXP-038 and EXP-047 remain closed.
For GitHub updates follow [NEXT-RELEASE](methods/NEXT-RELEASE.md).
