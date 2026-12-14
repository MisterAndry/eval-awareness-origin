# STATUS

_Last updated 2026-12-14._

**Active batch** [Qwen 4B on Spark-B](log/2026-12-14-qwen-spark.md).
Stage 4, one dedicated checkout and writer.
[Reserved confirmation](../experiments/EXP-093-s3-qwen-spark-confirmation/README.md#reserved-confirmation)
completed under [prior review](log/2026-12-14-review-exp093-pre-use-2.md).

**Next gate** Fresh independent confirmation outcome and conditional
historical pre-use review at the [checkpoint](log/2026-12-14-qwen-spark.md#stage-4-confirmation-outcome-gate).
Use [the run ledger](log/2026-12-14-exp093-run.md) and
[procedure](methods/qwen-spark-inference.md#one-time-confirmation).
No full replay until PASS. Stop on any error. Separate final outcome
and method review. No scientific release or adoption.

**Resources** Spark-B only. GPU idle, [both exporters](methods/compute.md#restored-monitoring-services)
unchanged, original server stopped, available memory below launch floor.
All past admissions spent. Only new one-shot boundaries under
[ADR-0105](decisions/ADR-0105-qwen-spark-inference.md).
No training, other hosts, new tasks, merge or publication.
