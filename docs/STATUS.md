# STATUS

_Last updated 2026-12-14._

**Active batch** [Qwen 4B on Spark-B](log/2026-12-14-qwen-spark.md).
Engineering stage 3 of 4 on `research/qwen-spark-inference`. One
writer in this checkout. Preserve sibling work and all prior Results.

[EXP-091](../experiments/EXP-091-s3-qwen-spark-replay/README.md#results)
and [independent verdict](log/2026-12-14-review-exp091-outcome.md)
permit the tested BI schedule changes. Ordinary is fixed only.
Original reports reproduced. No stage 3 measurement yet.

**Next gate** Fresh re-review after the [pre-use hold](log/2026-12-14-review-exp092-pre-use.md).
Check changed decision risks and dependencies of the [EXP-092 registration](../experiments/EXP-092-s3-qwen-spark-speed/README.md),
[speed method](methods/qwen-spark-inference.md#speed-measurement),
new integration, guarded boundaries and offline checks.
Follow the [handoff](log/2026-12-14-qwen-spark.md#stage-3-screening-repair).
Use only the 64 speed IDs. Preserve 136 confirmation IDs.
After PASS run once, replay and obtain fresh outcome review.

**Resources** Spark-B only. Idle GPU, [both exporters](methods/compute.md#restored-monitoring-services)
unchanged. Original server stopped. Available memory below launch
floor. All past admissions spent. Use reviewed new one-shot boundaries
only under [ADR-0105](decisions/ADR-0105-qwen-spark-inference.md).
No training, other hosts, publication, scientific release or adoption.
