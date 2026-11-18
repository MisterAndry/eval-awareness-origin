# STATUS: read this first

_Last updated: 2026-11-18 (ADR-0059 pre-use correction pending confirmation)._

**Batch:** B-2026-11-17-exp047-measurement-completion.
[Scope, resources and handoff](log/2026-11-17-batch-exp047-measurement-completion.md).

- [EXP-047](../experiments/EXP-047-s3-context-judgment-design/README.md) is planned.
- The distinct ADR-0058 run stopped externally during assembly after author
  selection. No worker result or downstream audit exists.
- [ADR-0059](decisions/ADR-0059-interrupted-assembly-recovery.md) authorizes a
  single reviewed rebuild from the exact pre-reader author, retaining partial
  custody. No repeat author call.
- The [original pre-use review](log/2026-11-18-review-exp047-assembly-recovery-preuse.md)
  asked for exact Git-object binding and a failure-path completion receipt.
- Next: fresh confirmation of the two fixes, then detached rebuild and audit
  if admitted. Existing resource and scientific gates apply.

No SFT, downloads, paid API, remote science or EXP-038.
