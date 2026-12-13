# STATUS

_Last updated 2026-12-14._

**Active batch** [Qwen 4B on Spark-B](log/2026-12-14-qwen-spark.md).
Engineering stage 2 of 4 on `research/qwen-spark-inference`. One writer.
Independent branch from H1. Preserve sibling work, frozen evidence and
private receipts.

[EXP-091](../experiments/EXP-091-s3-qwen-spark-replay/README.md)
registered for within-Spark and historical comparisons on spent tasks.
Whole-ID [split](../experiments/EXP-091-s3-qwen-spark-replay/preparation.json)
reserved for development, speed and one independent confirmation.
No new generation yet. [Prior smoke](../experiments/EXP-090-s3-qwen-spark-smoke/README.md#results)
and original archive reproduced offline.

**Next gate** [Initial review](log/2026-12-14-review-exp091-pre-use.md) held use.
Require fresh re-review of token-only dispatch, schedule labels,
[recorder](methods/qwen-spark-inference.md#scheduled-comparisons),
numerical integration and guarded host budget. Require exact PASS.
Run only from reviewed clean head and verify offline. A separate fresh
review must cover outcomes before handoff.

**Resources** Second Spark only, idle at admission check. Preserve both
[exporters](methods/compute.md#restored-monitoring-services). Keep the
original server stopped. No repeat of setup, initial flush or smoke.
[ADR-0105](decisions/ADR-0105-qwen-spark-inference.md) and the batch
log define authority and incident stops. No new tasks, other hosts,
training, publication, scientific release or adoption.
