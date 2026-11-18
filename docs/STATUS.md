# STATUS: read this first

_Last updated: 2026-11-19 (material stop independently confirmed)._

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
- [ADR-0061](decisions/ADR-0061-prospective-fallback-escalation.md) proposes
  a predeclared fallback transition for future routes. No current effect.
- The [one-packet diagnostic](log/2026-11-17-batch-exp047-measurement-completion.md#first-packet-flag-diagnostic-outcome)
  compared the rendered source with a fresh blind Terra reading.
  [ADR-0064](decisions/ADR-0064-exp047-fallback-flag-clarification.md) admits
  one conditional audit-only continuation. The [pre-use attempt](log/2026-11-18-review-exp047-audit-continuation-preuse.md)
  exceeded its input cap and submitted four findings. The [targeted confirmation](log/2026-11-18-review-exp047-audit-continuation-confirmation.md)
  passed. The [live continuation](log/2026-11-18-exp047-audit-continuation-transport-stop.md)
  passed the first fallback packet and stopped on second-call transport.
  The [actual-outcome review](log/2026-11-18-review-exp047-audit-continuation-transport-stop.md)
  confirmed the stop. [ADR-0065](decisions/ADR-0065-exp047-second-packet-transport-replay.md)
  completed packet two only. [ADR-0066](decisions/ADR-0066-exp047-admit-two-fallback-checkpoints.md)
  admitted both receipts. The [live worker](log/2026-11-19-exp047-audit-prefix-quota-stop.md)
  passed packet three, then hit a service usage limit. The [overnight pre-use review](log/2026-11-19-review-exp047-audit-tail-preuse.md)
  passed. The [fourth-packet result](log/2026-11-19-exp047-audit-tail-evidence-stop.md) stopped on evidence. ADR-0067 passed fallback. [Custody stopped](log/2026-11-19-exp047-astra-fallback-custodian-stop.md) on wording. ADR-0068 confirmed rejection. [Final review](log/2026-11-19-review-exp047-custody-adjudication-result.md) passed. Candidate closed without measurement.

No SFT, downloads, paid API, remote science or EXP-038.
