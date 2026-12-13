# STATUS

_Last updated 2026-12-14._

**Active batch** [Qwen 4B on the second Spark](log/2026-12-14-qwen-spark.md),
engineering only. Independent branch from H1. Do not continue the
sibling research batches. Preserve all historical experiments.

**Current gate** Stage 1 of 4. [EXP-090 smoke](../experiments/EXP-090-s3-qwen-spark-smoke/README.md).
Original services stopped gracefully, no restart. GPU empty, memory
below initial admission. No cache operation or generation yet.
Addressed the initial [review findings](log/2026-12-14-review-spark-admission.md).
Fresh targeted re-review of [exclusive admission](methods/compute.md#exclusive-spark-b-inference)
before use. One attempt only on a memory-only failure. Any unconfirmed
result blocks launches. Separate integration and smoke review required.

[ADR-0105](decisions/ADR-0105-qwen-spark-inference.md) and the batch
log define scope, host guard, evidence and subsequent fresh assignments.
[Scientific direction](research-plan.md#qwen35-behavioral-feasibility)
unchanged. No new tasks, training, paid services, other hosts, publication
or scientific use. Preserve private receipts and frozen inputs.
