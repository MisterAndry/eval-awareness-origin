# STATUS

_Last updated 2026-12-14._

**Active batch** [Qwen 4B on the second Spark](log/2026-12-14-qwen-spark.md),
engineering only. Independent branch from H1. Do not continue the
sibling research batches. Preserve all historical experiments.

**Current gate** Stage 1 of 4. [EXP-090 smoke](../experiments/EXP-090-s3-qwen-spark-smoke/README.md).
[Admission PASS](log/2026-12-14-review-spark-admission-3.md). Spent
one verified cache release. No further flush. Original GPU service
stopped, both original monitoring services restored by owner instruction.
Retain both. GPU empty, host memory sufficient. Preserve the private
admission receipts, service baseline and original recovery inventory.

Next check pinned download and [service guard](methods/compute.md#restored-monitoring-services)
then prepare weights and frozen ARM64 image. No model execution before
a separate integration PASS. Review actual smoke after use.

[ADR-0105](decisions/ADR-0105-qwen-spark-inference.md) and the batch
log define scope, host guard, evidence and subsequent fresh assignments.
[Scientific direction](research-plan.md#qwen35-behavioral-feasibility)
unchanged. No new tasks, training, paid services, other hosts, publication
or scientific use. Preserve private receipts and frozen inputs.
