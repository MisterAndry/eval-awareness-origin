# STATUS

_Last updated 2026-12-14._

**Active batch** [Qwen 4B on Spark-B](log/2026-12-14-qwen-spark.md).
Engineering stage 3 of 4 on `research/qwen-spark-inference`. One
writer in this checkout. Preserve sibling work and all prior Results.

[EXP-091](../experiments/EXP-091-s3-qwen-spark-replay/README.md#results)
and [independent verdict](log/2026-12-14-review-exp091-outcome.md)
permit the tested BI schedule changes. Ordinary is fixed only.
Original reports and all three opening jobs verified.

**Next gate** Independent pre-use review of [remaining turns](log/2026-12-14-qwen-spark.md#stage-3-remaining-turn-gate).
After the [second-turn guard stop](log/2026-12-14-exp092-run.md#v4-first-turns-complete-and-second-turn-guard-stop)
require fresh absence proof before a new guarded admission. No
repeated load or recovery. Use the [v5 procedure](methods/qwen-spark-inference.md#exp-092-remaining-turns)
only after PASS. Keep 136 confirmation IDs separate and preserve the
[registration](../experiments/EXP-092-s3-qwen-spark-speed/README.md).

**Resources** Spark-B only. Idle GPU, [both exporters](methods/compute.md#restored-monitoring-services)
unchanged. Original server stopped. Available memory below launch
floor. All past admissions spent. Use reviewed new one-shot boundaries
only under [ADR-0105](decisions/ADR-0105-qwen-spark-inference.md).
No training, other hosts, publication, scientific release or adoption.
