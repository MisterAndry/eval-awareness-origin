# STATUS: read this first

_Last updated: 2026-11-20 (single-sequence CUDA gather diagnostic complete)._

**Batch:** [B-2026-11-17-exp047-measurement-completion](log/2026-11-17-batch-exp047-measurement-completion.md).

- [EXP-047](../experiments/EXP-047-s3-context-judgment-design/README.md) is planned.
- [ADR-0062](decisions/ADR-0062-terra-reader-continuation.md) bound both Terra reader tracks.
  [ADR-0063](decisions/ADR-0063-exp047-checkpoint-reuse.md) preserves the accepted stages.
- ADR-0064 through ADR-0066 accepted the first three fallback packets
  across versioned continuations. The batch log links the transport,
  quota and fourth-packet evidence stops and their reviews.
- [ADR-0067](decisions/ADR-0067-exp047-fallback-evidence-escalation.md)
  completed the audit fallback. [ADR-0068](decisions/ADR-0068-exp047-custodian-adjudication.md)
  confirmed the grammar stop. [Final review](log/2026-11-19-review-exp047-custody-adjudication-result.md) passed.
- [ADR-0069](decisions/ADR-0069-exp047-prospective-grammar-admission.md)
  introduced an isolated successor that stopped in the early grammar audit.
- [ADR-0070](decisions/ADR-0070-exp047-reference-case-admission.md)
  confirmed the reference cases. Parallel legend wording blocked the candidate.
- [ADR-0071](decisions/ADR-0071-exp047-distinct-legend-forms.md)
  admits the isolated prose and decision-table candidate after exact review.
- [ADR-0072](decisions/ADR-0072-exp047-symbolic-grammar-frames.md) passed cross-split comparisons and stopped on within-final phrasing.
- [ADR-0073](decisions/ADR-0073-exp047-separate-grammar-authors.md)
  passed the separate authors and early grammar audit.
- [ADR-0074](decisions/ADR-0074-exp047-grammar-checkpoint-material.md)
  binds that checkpoint to full material. The [initial independent review](log/2026-11-19-review-exp047-reference-candidate-initial.md)
  passed the early outcome and required two custody fixes before material.
  The [same-context confirmation](log/2026-11-19-review-exp047-reference-candidate-preuse.md)
  passed. The [startup follow-up](log/2026-11-19-review-exp047-reference-candidate-startup.md)
  passed the isolated CPU path. Assembly, readers and fallback passed.
  The [third custody packet stopped](log/2026-11-19-exp047-reference-candidate-custody-stop.md).
  The [ADR-0075](decisions/ADR-0075-exp047-reference-custody-adjudication.md)
  adjudication [passed](log/2026-11-19-exp047-reference-third-custody-pass.md).
- [ADR-0076](decisions/ADR-0076-exp047-reference-custody-continuation.md)
  restored the prefix and [stopped on packet four](log/2026-11-19-exp047-reference-fourth-custody-stop.md).
- [ADR-0077](decisions/ADR-0077-exp047-reference-custody-astra.md) accepted packets four and five. The [sixth](log/2026-11-19-exp047-reference-sixth-custody-quota-stop.md) hit subscription capacity.
- [ADR-0078](decisions/ADR-0078-exp047-reference-custody-quota.md) [sealed the bank](log/2026-11-19-exp047-reference-custody-sealed.md).
- [Local MPS route](log/2026-11-20-exp047-shape-smoke-pass-forecast-stop.md)
  stopped before development. [Independent result review](log/2026-11-20-review-exp047-forecast-result.md) passed.
- [Second Spark CUDA](log/2026-11-20-exp047-spark-cuda-stop.md) stopped
  before development on numerical parity and resources. EXP-047 is unscored.
- [Independent Spark outcome review](log/2026-11-20-review-exp047-spark-cuda-result.md) passed.
- [Scalar diagnostics](log/2026-11-17-batch-exp047-measurement-completion.md#2026-11-20-scalar-numerical-diagnostics-after-the-reviewed-spark-stop) localized MPS/CUDA drift to the bf16 forward.
- [CUDA gather diagnostic](log/2026-11-17-batch-exp047-measurement-completion.md#2026-11-20-single-sequence-cuda-gather-diagnostic) preserved scores and fell short on speed and resources.
  The next gate needs cross-backend parity, admitted resources and independent pre-use.
