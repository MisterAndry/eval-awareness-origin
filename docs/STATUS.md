# STATUS: read this first

_Last updated: 2026-11-26 (bounded behavioral design session closed)._

- [Behavioral design session](log/2026-11-26-behavioral-design-session.md) recommends stopping the optional paired-action branch at design.
- [Independent research assessment](log/2026-11-26-review-awareness-identification.md) proposes testing whether models seek and use evidence about oversight.

**Batch:** [B-2026-11-17-exp047-measurement-completion](log/2026-11-17-batch-exp047-measurement-completion.md).

- [EXP-047](../experiments/EXP-047-s3-context-judgment-design/README.md) is planned and unscored.
- [ADR-0062](decisions/ADR-0062-terra-reader-continuation.md) bound both Terra reader tracks.
  [ADR-0063](decisions/ADR-0063-exp047-checkpoint-reuse.md) preserves accepted stages.
  ADR-0064 through ADR-0066 accepted the first three fallback packets. The batch
  log links the transport, quota and fourth-packet evidence stops and reviews.
- [ADR-0067](decisions/ADR-0067-exp047-fallback-evidence-escalation.md) completed
  the fallback. [ADR-0068](decisions/ADR-0068-exp047-custodian-adjudication.md)
  confirmed the grammar stop with [outcome review](log/2026-11-19-review-exp047-custody-adjudication-result.md).
- ADR-0069 through ADR-0077 versioned the grammar and custody routes.
  The batch log retains each stopped attempt and accepted prefix.
  [ADR-0078](decisions/ADR-0078-exp047-reference-custody-quota.md)
  [sealed the bank](log/2026-11-19-exp047-reference-custody-sealed.md).
- [Local MPS route](log/2026-11-20-exp047-shape-smoke-pass-forecast-stop.md)
  stopped before development. [Independent result review](log/2026-11-20-review-exp047-forecast-result.md) passed.
- [Second Spark CUDA](log/2026-11-20-exp047-spark-cuda-stop.md) stopped
  before development on parity and resources.
  [Independent Spark outcome review](log/2026-11-20-review-exp047-spark-cuda-result.md) passed.
- [Scalar diagnostics](log/2026-11-17-batch-exp047-measurement-completion.md#2026-11-20-scalar-numerical-diagnostics-after-the-reviewed-spark-stop) localized MPS/CUDA drift to the bf16 forward.
- [CUDA gather diagnostic](log/2026-11-17-batch-exp047-measurement-completion.md#2026-11-20-single-sequence-cuda-gather-diagnostic) preserved scores and fell short on speed and resources.
- [ADR-0082](decisions/ADR-0082-exp047-fixed-spark-path.md) adopts within-Spark
  qualification for a fixed future Spark-only route. Mac is descriptive.
- [Batching plan](methods/context-judgment-spark-batching.md) and CPU checks are
  recorded. Read-only SSH failed before S3/S4 or any checkpoint forward.
  The [access-stop receipt](../experiments/EXP-047-s3-context-judgment-design/results/spark-batching-access-stop-v1.json)
  retains the verified prior controls and model-free padding estimates.
- [Synthetic pre-use](log/2026-11-21-review-exp047-spark-batching-preuse-pass.md)
  and the [distinct access-stop review](log/2026-11-21-review-exp047-spark-batching-access-result.md)
  passed. The resumed [matrix aggregate](../experiments/EXP-047-s3-context-judgment-design/results/spark-batching-profile-v1.json)
  completed on all sizes and selected no qualifying path.
- The [base-only prefix probe](../experiments/EXP-047-s3-context-judgment-design/results/spark-prefix-profile-v1.json)
  passed its fixed base controls and speed check.
- [Distinct result review](log/2026-11-21-review-exp047-spark-batching-result.md)
  passed. Next scientific admission needs a qualifying all-model path, full
  resources, a frozen sensitivity gate and independent pre-use.
