# STATUS

_Last updated 2026-12-14._

**Active batch** [Qwen 4B on Spark-B](log/2026-12-14-qwen-spark.md).
Engineering stage 3 of 4 on `research/qwen-spark-inference`. One
writer in this checkout. Preserve sibling work and all prior Results.

[EXP-091](../experiments/EXP-091-s3-qwen-spark-replay/README.md#results)
and [independent verdict](log/2026-12-14-review-exp091-outcome.md)
permit the tested BI schedule changes. Ordinary is fixed only.
Original reports reproduced. Initial BI wave verified.

**Next gate** Review [v4](methods/qwen-spark-inference.md#exp-092-continuation-after-gpu-observation)
after the [GPU guard stop](log/2026-12-14-exp092-run.md#v3-verified-first-wave-and-gpu-guard-stop).
Preserve the completed load and spent admissions. No prior launch or
recovery may be repeated. Require a reviewed bounded idle observation
and high-memory restart before the ordinary control.
Read the [checkpoint](log/2026-12-14-qwen-spark.md#stage-3-bounded-observation-gate).
Keep 136 confirmation IDs separate and preserve the
[registration](../experiments/EXP-092-s3-qwen-spark-speed/README.md).

**Resources** Spark-B only. Idle GPU, [both exporters](methods/compute.md#restored-monitoring-services)
unchanged. Original server stopped. Available memory above launch
floor. All past admissions spent. Use reviewed new one-shot boundaries
only under [ADR-0105](decisions/ADR-0105-qwen-spark-inference.md).
No training, other hosts, publication, scientific release or adoption.
