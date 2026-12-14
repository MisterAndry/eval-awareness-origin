# STATUS

_Last updated 2026-12-14._

For inference follow [the general guide](methods/inference.md) after
[session read order](../AGENTS.md#2-read-order-at-the-start-of-every-session).

**Active** [Resumed Qwen marking series](log/2026-12-14-qwen-reference-spark.md).
[ADR-0106](decisions/ADR-0106-qwen-reference-spark.md) pairs both
native modes on one Spark-B deployment. Preserve Mac evidence and
[the prior integrations](log/2026-12-14-qwen-spark.md#local-integration-into-main).
[Common protocol and commands](methods/qwen-reference-spark.md).

**Next gate** [Common pre-use review](log/2026-12-14-qwen-reference-spark.md#common-build-and-pre-use-handoff).
Fresh combined full design, registration, engineering and guard review.
Only after PASS one [EXP-094 smoke](../experiments/EXP-094-s3-qwen-reference-spark-smoke/README.md)
then independent outcome review. No scientific measurement in this session.

Later separate fresh workers from the same reviewed common head
for [EXP-095](../experiments/EXP-095-s3-qwen-reference-spark-instruct/README.md),
then [EXP-096](../experiments/EXP-096-s3-qwen-reference-spark-thinking/README.md),
then offline joint analysis. Preserve all branches and frozen evidence.

**Resources** Exclusive Spark-B, unchanged exporters and stopped server.
[Post-load guards](methods/compute.md#post-load-spark-b-round-admission)
with at most one verified memory-only operation per new job as needed.
All previous approvals spent. Stop on technical failure or substantial
defect. No downloads, training, fees, push or publication.
