# STATUS

_Last updated 2026-12-14._

For inference follow [the general guide](methods/inference.md) after
[session read order](../AGENTS.md#2-read-order-at-the-start-of-every-session).

**Active** [Resumed Qwen marking series](log/2026-12-14-qwen-reference-spark.md).
[ADR-0106](decisions/ADR-0106-qwen-reference-spark.md) pairs both
native modes on one Spark-B deployment. Preserve Mac evidence,
[prior integrations](log/2026-12-14-qwen-spark.md#local-integration-into-main)
and the dedicated worktree for this series.

**Thinking branch** Created directly at the
[reviewed common closure](log/2026-12-14-review-exp094-outcome.md).
Verified only the Instruct technical handoff. Preserve both branches,
private ledgers and all reviewed inputs. Keep mode outcomes separate.

**Next** [Independent pre-use gate](log/2026-12-14-qwen-reference-spark.md#thinking-pre-use-handoff)
for [EXP-096](../experiments/EXP-096-s3-qwen-reference-spark-thinking/README.md).
Require fresh PASS for this exact clean head and successful local checks
before one [guarded Thinking run](methods/qwen-reference-spark.md#commands-and-gates).
Audit all readers, reproduce offline and obtain fresh outcome review.
Separate fresh worker and gates for local synthesis.

**Resources** Exclusive Spark-B, unchanged exporters and stopped server.
[Post-load guards](methods/compute.md#post-load-spark-b-round-admission)
with at most one verified memory-only operation per new job as needed.
All previous approvals spent. Stop on technical failure or substantial
defect. No retry, downloads, training, fees, push or publication.
