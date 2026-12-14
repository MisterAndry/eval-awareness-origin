# STATUS

_Last updated 2026-12-14._

For inference follow [the general guide](methods/inference.md) after
[session read order](../AGENTS.md#2-read-order-at-the-start-of-every-session).

**Active** [Resumed Qwen marking series](log/2026-12-14-qwen-reference-spark.md).
[ADR-0106](decisions/ADR-0106-qwen-reference-spark.md) pairs both
native modes on one Spark-B deployment. Preserve Mac evidence,
[prior integrations](log/2026-12-14-qwen-spark.md#local-integration-into-main)
and the dedicated worktree for this series.

**Common gate passed.** [Design and integration](log/2026-12-14-review-exp094-pre-use.md),
[technical execution](log/2026-12-14-exp094-run.md) and independent
[outcome review](log/2026-12-14-review-exp094-outcome.md).
Preserve the clean common branch tip S1 and all private receipts.

**Next** [Instruct outcome review](log/2026-12-14-qwen-reference-spark.md#instruct-result-handoff).
[EXP-095](../experiments/EXP-095-s3-qwen-reference-spark-instruct/README.md)
completed once and reproduced offline. Preserve all evidence in
the [run record](log/2026-12-14-exp095-run.md). No further host use
in this assignment. Obtain independent verification before SI closure.
The curator assigns a fresh Thinking worker from S1 after closure.

**Resources** Exclusive Spark-B, unchanged exporters and stopped server.
[Post-load guards](methods/compute.md#post-load-spark-b-round-admission)
with at most one verified memory-only operation per new job as needed.
All previous approvals spent. Stop on technical failure or substantial
defect. No downloads, training, fees, push or publication.
