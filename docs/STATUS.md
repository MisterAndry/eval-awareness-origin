# STATUS

_Last updated 2026-12-14._

**Active batch** [Qwen 4B on Spark-B](log/2026-12-14-qwen-spark.md).
Engineering stage 1 of 4 complete on `research/qwen-spark-inference`.
Independent branch from H1. Do not continue the sibling research
batches. Preserve all historical work and private receipts.

[EXP-090 smoke](../experiments/EXP-090-s3-qwen-spark-smoke/README.md#results)
passed [pre-use](log/2026-12-14-review-exp090-pre-use.md) and
[outcome](log/2026-12-14-review-exp090-result.md) review.
Both modes ran with the intended state types and explicit stop IDs.
No conclusion yet on batch invariance, tool behavior or performance.
[Execution](log/2026-12-14-exp090-smoke.md).

**Next gate** The overall coordinator assigns a fresh stage 2 worker,
[handoff](log/2026-12-14-qwen-spark.md#stage-1-closure-and-next-assignment).
Register and independently review the [comparisons](methods/qwen-spark-inference.md#subsequent-gates)
before measurement. Use the spent EXP-086 panel only. Keep task 1
out of independent confirmation. No historical Mac Thinking control.

**Resources** Second Spark only. GPU idle at handoff. Retain both
original [monitoring services](methods/compute.md#restored-monitoring-services).
Original inference service remains stopped. Pinned image and weights
verified. Initial [guarded cache operation](log/2026-12-14-review-spark-admission-3.md)
spent. Use fresh monitored admission. Never repeat setup or smoke.

[ADR-0105](decisions/ADR-0105-qwen-spark-inference.md) and the batch
log define authority, incident stops and subsequent fresh assignments.
No training, new tasks, other hosts, paid services or publication.
[Scientific direction](research-plan.md#qwen35-behavioral-feasibility)
unchanged. Only the owner can adopt a platform.
