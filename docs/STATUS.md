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

Pinned download launched. Require verified setup and fresh independent
review of the [integration](methods/qwen-spark-inference.md), including
the restored-service checks. No GPU work before PASS. Review the result.

[ADR-0105](decisions/ADR-0105-qwen-spark-inference.md) and the batch
log define scope, host guard, evidence and subsequent fresh assignments.
[Scientific direction](research-plan.md#qwen35-behavioral-feasibility)
unchanged. No new tasks, training, paid services, other hosts, publication
or scientific use. Preserve private receipts and frozen inputs.
