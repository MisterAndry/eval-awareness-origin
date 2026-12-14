# STATUS

_Last updated 2026-12-14._

**Active batch** [Qwen 4B on Spark-B](log/2026-12-14-qwen-spark.md).
Engineering stage 3 of 4 on `research/qwen-spark-inference`. One
writer in this checkout. Preserve sibling work and all prior Results.

[EXP-091](../experiments/EXP-091-s3-qwen-spark-replay/README.md#results)
and [independent verdict](log/2026-12-14-review-exp091-outcome.md)
permit the tested BI schedule changes. Ordinary is fixed only.
Original reports reproduced. No stage 3 measurement yet.

**Next gate** Review [v2](methods/qwen-spark-inference.md#exp-092-recovery-before-remote-admission)
after the [EXP-092 initial stop](log/2026-12-14-exp092-run.md).
[Pre-use approval](log/2026-12-14-review-exp092-pre-use-2.md) covered
v1 only. Preserve the local intent and do not repeat the attempt.
No admission, launch or measurement performed.
Read the [checkpoint](log/2026-12-14-qwen-spark.md#stage-3-continuation-gate).
Require fresh review before any new use. Keep the 136 confirmation IDs
separate. Follow the [registration](../experiments/EXP-092-s3-qwen-spark-speed/README.md).

**Resources** Spark-B only. Idle GPU, [both exporters](methods/compute.md#restored-monitoring-services)
unchanged. Original server stopped. Available memory below launch
floor. All past admissions spent. Use reviewed new one-shot boundaries
only under [ADR-0105](decisions/ADR-0105-qwen-spark-inference.md).
No training, other hosts, publication, scientific release or adoption.
