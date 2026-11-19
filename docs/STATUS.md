# STATUS: read this first

_Last updated: 2026-11-19 (distinct legend-form continuation prepared)._

**Batch:** [B-2026-11-17-exp047-measurement-completion](log/2026-11-17-batch-exp047-measurement-completion.md).

- [EXP-047](../experiments/EXP-047-s3-context-judgment-design/README.md) is planned.
- ADR-0058 stopped during assembly and required a fixed Git path for review.
- The [actual-stop review attempt](log/2026-11-18-review-exp047-assembly-recovery-result.md)
  lacked mandatory verification. Its original record and custody are intact.
- The [fixed-path pre-use](log/2026-11-18-review-exp047-assembly-recovery-fixed-path.md)
  passed. The [detached run](log/2026-11-18-exp047-assembly-recovery-audit-stop.md)
  completed assembly and both reader tracks, then stopped in Terra fallback.
- The [actual-outcome review](log/2026-11-18-review-exp047-assembly-recovery-audit-stop.md)
  confirmed the stop. No seal, resource admission or score. Preserve custody.
- [ADR-0060](decisions/ADR-0060-sol-fallback-continuation.md) pins a fresh
  isolated route with Sol 6.2/medium fallback. Its [live run](log/2026-11-18-exp047-sol-fallback-reader-stop.md)
  stopped at reader1 JSON before fallback or scoring. The [result review](log/2026-11-18-review-exp047-sol-fallback-reader-stop.md)
  confirmed the stop. Retain the spent custody.
- [ADR-0062](decisions/ADR-0062-terra-reader-continuation.md) binds a fresh
  route with two Terra/medium reader tracks. Exact local previews match.
  [ADR-0063](decisions/ADR-0063-exp047-checkpoint-reuse.md) preserves accepted
  stages and bounds one reader format replacement. The [initial review](log/2026-11-18-review-exp047-terra-checkpoints-preuse.md)
  required three fixes. The [confirmation](log/2026-11-18-review-exp047-terra-checkpoints-corrections.md)
  passed. The [live run](log/2026-11-18-exp047-terra-checkpoints-sol-audit-stop.md)
  passed assembly and both Terra tracks, then stopped in the first Sol audit.
  The [actual-outcome review](log/2026-11-18-review-exp047-terra-checkpoints-sol-stop.md)
  confirmed the unresolved-flag stop. No active route, seal or score.
- ADR-0064 through ADR-0066 accepted the first three fallback packets
  across versioned continuations. The batch log links the transport,
  quota and fourth-packet evidence stops and their reviews.
- [ADR-0067](decisions/ADR-0067-exp047-fallback-evidence-escalation.md)
  completed the audit fallback. [ADR-0068](decisions/ADR-0068-exp047-custodian-adjudication.md)
  confirmed the grammar stop. [Final review](log/2026-11-19-review-exp047-custody-adjudication-result.md) passed.
- Candidate closed unsealed and unscored. See the batch log for prior attempts.
- [ADR-0069](decisions/ADR-0069-exp047-prospective-grammar-admission.md)
  introduced an isolated successor. The early grammar audit stopped
  before assembly. The [actual-outcome review](log/2026-11-19-review-exp047-grammar-successor-result.md)
  confirmed the stop. EXP-047 remains unscored.
- [ADR-0070](decisions/ADR-0070-exp047-reference-case-admission.md)
  confirmed the reference cases. Parallel legend wording blocked the candidate.
- [ADR-0071](decisions/ADR-0071-exp047-distinct-legend-forms.md)
  admits the isolated prose and decision-table candidate after exact review.

No SFT, downloads, paid API, remote science or EXP-038.
