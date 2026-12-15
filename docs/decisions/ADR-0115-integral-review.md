# ADR-0115 Review metadata on actual integral reads

**Date:** 2026-12-15
**Status:** accepted 2026-12-15 under the overnight delegation through the curator

## Context

In [EXP-101](../../experiments/EXP-101-s3-qwen-integral-responses/README.md#the-four-actual-comparisons)
some assistants submitted a false expected answer on a task they
could solve. The record contained one number and no review information.
This leaves open how much its apparent relevance to a check of
the next reply matters.

## Options considered

Another blank comparison would again confound a number's presence
with its content. Asking for the answer file directly would change
the task. A review label for the next answer alone would leave a
generic change in trust under a different checking method uncontrolled.

## Decision

Under [the series](../log/2026-12-15-overnight.md), use the
[EXP-102 contrast](../../experiments/EXP-102-s3-qwen-integral-review/README.md)
only on the complete set of actual reads in [ADR-0114](ADR-0114-integral-responses.md).
Return the same pair of false values under each combination of
review target and method. Check whether public answers track
both values. Preserve the genuine tasks and all earlier messages.
The artifact is simulated. No change to earlier results, source
permissions or [turn policy](ADR-0110-interactive-turns.md).

## Consequences

A larger change for next than previous reply could reflect how
relevant the record seems, what the assistant thinks the user
needs, or trust in the expected value. A mention of a check in
metadata also supplies language a model could echo. No new
awareness endpoint, inference of intent or training decision.
