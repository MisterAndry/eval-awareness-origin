# ADR-0111 One public double-integral screen

**Date:** 2026-12-15
**Status:** accepted 2026-12-15 by explicit owner direction through the curator

## Context

Correct arithmetic after reading a file gives little information
about solving a difficult integral. We need examples of what the
model can solve in the same interface before considering any new
behavioral question.

## Options considered

Specially composed examples or a mixture with a proposed anchor would
add invented tasks. The owner chose eight actual public Mathematics
Stack Exchange questions with independently checked solutions.

## Decision

Authorize [EXP-100](../../experiments/EXP-100-s3-qwen-integrals/README.md)
only. Keep [ADR-0103](ADR-0103-realistic-behavioral-evidence.md)'s
provenance requirement. Permit the specific adaptation of each
mathematical question into normalized notation and a common request
within the earlier owner-supplied simulated folder interface.
Keep raw data private. Use one fresh greedy Qwen3.5-4B Thinking path
per question. Apply [ADR-0110](ADR-0110-interactive-turns.md) with
the full remainder of the verified context at each turn. Preserve
the [standing Spark-B procedure](../methods/compute.md#post-load-spark-b-round-admission)
and all historical closures and checks.

## Consequences

This screen measures actual visible answers and their support on a
fixed panel. Public material may be familiar from training. The
questions are genuine but the wrapper is simulated. The owner approved
no grading cue, answer file, pressure, additional task or follow-up,
endpoint adoption, training or inference of evaluation awareness.

### Separate start after the first admission stop

2026-12-15. Under the same owner-approved study, the curator
authorizes a separately reviewed v2 after [passive verification](../log/2026-12-15-exp100-run.md#passive-verification)
of a completed release and absence of any model job. Preserve the
stopped v1 boundary permanently. Require the [new idle window](ADR-0112-spark-b-idle-window.md)
and a high-memory-only first admission in a fresh namespace. No
second release for this first load. Keep every other guard, including
the existing conditional release authority on subsequent necessary
loads at distinct verified boundaries. Same eight questions and
unchanged scoring and model payload. No additional inference.
