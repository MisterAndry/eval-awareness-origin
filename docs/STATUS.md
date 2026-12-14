# STATUS

_Last updated 2026-12-14._

**Active batch** [Qwen 4B on Spark-B](log/2026-12-14-qwen-spark.md).
Engineering stage 2 of 4 complete on `research/qwen-spark-inference`.
One writer. Independent branch from H1. Preserve sibling work.

[EXP-091 results](../experiments/EXP-091-s3-qwen-spark-replay/README.md#results)
and [outcome PASS](log/2026-12-14-review-exp091-outcome.md).
Both native modes preserved tokens under the tested rescheduling
with batch invariance. Ordinary execution requires a fixed schedule.
[Execution and replay](log/2026-12-14-exp091-run.md).

**Next gate** Overall coordinator assigns a fresh stage 3 worker.
Follow the [handoff](log/2026-12-14-qwen-spark.md#stage-2-closure-and-next-assignment)
and [candidate rules](methods/qwen-spark-inference.md#candidate-handoff).
Use only the separate [speed IDs](../experiments/EXP-091-s3-qwen-spark-replay/preparation.json).
Register and independently review before any new measurement.
Preserve the single independent confirmation and full-panel gate.

**Resources** Spark-B only. Idle GPU, [both exporters](methods/compute.md#restored-monitoring-services)
unchanged, original server stopped and no OOM. Reported memory low
after clean exit. Every past admission spent. Preserve all private
receipts, weights and images. Require new guarded admission under
[ADR-0105](decisions/ADR-0105-qwen-spark-inference.md). No training,
other hosts, publication, scientific release or adoption.
