# STATUS

_Last updated 2026-12-14._

**Active batch** [Qwen 4B on Spark-B](log/2026-12-14-qwen-spark.md).
Engineering stage 2 of 4 on `research/qwen-spark-inference`. One writer.
Independent branch from H1. Preserve sibling work and frozen evidence.

[EXP-091](../experiments/EXP-091-s3-qwen-spark-replay/README.md)
[pre-use PASS](log/2026-12-14-review-exp091-pre-use-2.md).
[First wave](log/2026-12-14-exp091-run.md) verified and immutable.
Admission stopped before the second wave on retained host memory.
Both original reports reproduced. No branch or release.

**Next gate** Independently review the [versioned continuation](methods/qwen-spark-inference.md#exp-091-continuation-after-the-host-stop)
with a dedicated new memory boundary. Preserve exact engine settings.
Reuse the first wave by offline replay only. No further launch until PASS.
Preserve [partitions](../experiments/EXP-091-s3-qwen-spark-replay/preparation.json).

**Resources** Spark-B only. Last guard found idle GPU, both unchanged
[exporters](methods/compute.md#restored-monitoring-services), original
server stopped and no OOM. Never repeat initial admission, setup or
smoke. Preserve ignored receipts and snapshots. No other hosts,
training, publication, scientific release or adoption.
