# STATUS: read this first

_Last updated: 2026-11-18 (ADR-0058 interrupted before readers; exact recovery under review)._

**Batch:** B-2026-11-17-exp047-measurement-completion.
[Scope, resources and handoff](log/2026-11-17-batch-exp047-measurement-completion.md).

- [EXP-047](../experiments/EXP-047-s3-context-judgment-design/README.md) is planned.
- The distinct ADR-0058 run stopped externally during assembly after author
  selection. No worker result or downstream audit exists.
- [ADR-0059](decisions/ADR-0059-interrupted-assembly-recovery.md) authorizes a
  single reviewed rebuild from the exact pre-reader author, retaining partial
  custody. No repeat author call.
- Next: model-free identity proof and independent pre-use, then detached
  rebuild/audit if admitted. Existing resource and scientific gates apply.

No SFT, downloads, paid API, remote science or EXP-038.
