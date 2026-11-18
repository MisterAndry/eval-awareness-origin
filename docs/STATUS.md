# STATUS: read this first

_Last updated: 2026-11-18 (ADR-0060 Sol fallback pre-use passed)._

**Batch:** B-2026-11-17-exp047-measurement-completion.
[Scope, resources and handoff](log/2026-11-17-batch-exp047-measurement-completion.md).

- [EXP-047](../experiments/EXP-047-s3-context-judgment-design/README.md) is planned.
- The distinct ADR-0058 run stopped externally during assembly after author
  selection. No worker result or downstream audit exists.
- The earlier [correction review](log/2026-11-18-review-exp047-assembly-recovery-correction.md)
  required a fixed Git path. No rebuild was launched.
- The [actual-stop review attempt](log/2026-11-18-review-exp047-assembly-recovery-result.md)
  lacked mandatory verification. Its original record and custody are intact.
- The [fixed-path pre-use](log/2026-11-18-review-exp047-assembly-recovery-fixed-path.md)
  passed. The [detached run](log/2026-11-18-exp047-assembly-recovery-audit-stop.md)
  completed assembly and both reader tracks, then stopped in Terra fallback.
- The [actual-outcome review](log/2026-11-18-review-exp047-assembly-recovery-audit-stop.md)
  confirmed the stop. No seal, resource admission or score. Preserve custody.
- [ADR-0060](decisions/ADR-0060-sol-fallback-continuation.md) pins a fresh
  isolated route with Sol 6.2/medium fallback. Actual model-free previews
  match, and the [independent pre-use](log/2026-11-18-review-exp047-sol-fallback-preuse.md)
  passed in its original context. The one fresh material run is in progress.
- [ADR-0061](decisions/ADR-0061-prospective-fallback-escalation.md) proposes
  a predeclared fallback transition for future routes. No current effect.

No SFT, downloads, paid API, remote science or EXP-038.
