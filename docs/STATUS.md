# STATUS: read this first

_Last updated: 2026-11-18 (bounded technical continuation, independent pre-use pending)._

**Batch:** B-2026-11-17-exp047-measurement-completion.
[Scope, resources and handoff](log/2026-11-17-batch-exp047-measurement-completion.md).
Continuation starts clean main at a39d317; historical v5 stop is closed.

## Current gate

- [EXP-047](../experiments/EXP-047-s3-context-judgment-design/README.md)
  remains planned. The spent v4 author response stays unopened and unaccepted.
- [V5 pre-use FIX and stop](log/2026-11-17-exp047-clean-v5-preuse-stop.md)
  stand. The [v5 result review](log/2026-11-17-review-exp047-clean-v5-result.md)
  verified the stop with its original verdict and retained command completion.
- The new review-only profile uses the installed pinned host. Its inert local
  probe received stdout and exit status by polling the original command.
- Commit the correction, capture actual auth-ready review input and require the
  one new independent pre-use PASS before releasing the unused material attempt.

## Limits and next

- [ADR-0053](decisions/ADR-0053-procedural-ai-role-separation.md) and
  [ADR-0054](decisions/ADR-0054-clean-role-context-and-material-allocation.md)
  govern procedural blindness and the one unused material allocation.
- Conditional path: material, custody/audit/seal, original resource admission,
  development, eligible one-shot final, distinct actual-result review.
- Pre-read exact tests; uv offline/no-sync; external scratch/caches.
- No paid API, download, remote science, SFT or EXP-038. No model-under-test
  scores, new final material, scientific branch or SFT release.
