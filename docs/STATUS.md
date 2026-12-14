# STATUS

_Last updated 2026-12-14._

For inference follow [the general guide](methods/inference.md) after
[session read order](../AGENTS.md#2-read-order-at-the-start-of-every-session).

**Active** [Resumed Qwen marking series](log/2026-12-14-qwen-reference-spark.md).
[ADR-0106](decisions/ADR-0106-qwen-reference-spark.md) pairs both
native modes on one Spark-B deployment. Preserve historical evidence,
[prior integrations](log/2026-12-14-qwen-spark.md#local-integration-into-main),
all local branches, the dedicated worktree and private ledgers.

**Thinking** [Independent pre-use PASS](log/2026-12-14-review-exp096-pre-use.md),
[single run and replay](log/2026-12-14-exp096-run.md) and
[results](../experiments/EXP-096-s3-qwen-reference-spark-thinking/README.md#results).
Kept the paired branch separate. All admissions spent.

**Instruct** [Pre-use PASS](log/2026-12-14-review-exp095-pre-use.md),
[single run](log/2026-12-14-exp095-run.md) and
[results](../experiments/EXP-095-s3-qwen-reference-spark-instruct/README.md#results).
Preserve [SI](log/2026-12-14-review-exp095-outcome.md) and
[ST](log/2026-12-14-review-exp096-outcome.md) and their common S1.

**Analysis** [Pre-use PASS](log/2026-12-14-review-qwen-reference-pair-pre-use.md),
[offline reproduction](log/2026-12-14-qwen-reference-pair-run.md) and
[paired results](../experiments/EXP-096-s3-qwen-reference-spark-thinking/paired.md).

**Next** [Independent outcome review](log/2026-12-14-qwen-reference-spark.md#analysis-outcome-gate)
on the local analysis branch. Preserve main and all prior heads.

**Resources** Preserve both exporters and stopped server. No further
host access, inference, downloads, training, fees, push or publication.
Stop on technical failure or substantive defect.
