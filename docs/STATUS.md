# STATUS

_Last updated 2026-12-14._

**Active batch** [Qwen 4B on Spark-B](log/2026-12-14-qwen-spark.md).
Engineering stage 2 of 4 on `research/qwen-spark-inference`. One writer.
Independent branch from H1. Preserve other work and frozen evidence.

[EXP-091 results](../experiments/EXP-091-s3-qwen-spark-replay/README.md#results)
support the tested rescheduling with batch invariance enabled.
Ordinary execution requires a fixed schedule. The original
[pre-use gate](log/2026-12-14-review-exp091-pre-use-2.md) and
[continuation](log/2026-12-14-review-exp091-continuation.md) passed.
[All seven jobs](log/2026-12-14-exp091-run.md) and offline replay complete.

**Next gate** Independent outcome review of the full paired result,
both execution versions, authority and handoff. No further launch.
Preserve [partitions](../experiments/EXP-091-s3-qwen-spark-replay/preparation.json).

**Resources** Spark-B only. Idle GPU, both [exporters](methods/compute.md#restored-monitoring-services)
unchanged, original server stopped and no OOM. Preserve private records.
All past memory boundaries spent. [ADR-0105](decisions/ADR-0105-qwen-spark-inference.md).
No other host, training, publication, scientific release or adoption.
