# ADR-0113 Dedicated Spark-B telemetry during the overnight series

**Date:** 2026-12-15
**Status:** accepted 2026-12-15 by explicit owner direction through the curator

## Context

An empty compute process list and a nonzero utilization reading can
coexist. [EXP-100](../log/2026-12-15-exp100-run.md#first-admission-stop)
stopped after a cache release at such a reading. The owner keeps
Spark-B dedicated and removes the percentage veto for the
[overnight series](../log/2026-12-15-overnight.md).

## Options considered

Extending [the prior window](ADR-0112-spark-b-idle-window.md)
would preserve the veto. Removing the GPU query would lose evidence
of device identity, telemetry and competing processes.

## Decision

Supersede only the utilization criterion for prospective loads in
this series. Require two valid GPU readings with empty compute PID
checks and record every successful window. Preserve all other gates.
Allow a bounded passive pause and repeat of an intact busy CPU
sample before moving to the remaining checks. Reversed counters,
telemetry errors, failed waits, compute processes or exhausted
checks abort the attempt.

The owner's permission covers as many necessary, independently
guarded starts and conditional cache releases as needed within this
series. Apply [the pinned procedure](../methods/compute.md#post-load-spark-b-round-admission)
at most once at each new verified boundary. Preserve each spent
intent. Checkpoint any technical failure. Verify what ran before
resuming unused work. Use new names, evidence and changed-risk
review for a replacement attempt. No uncertain operation may be
retried. Retain all completed scientific observations.

## Consequences

Use the [dedicated procedure](../methods/compute.md#dedicated-overnight-series)
from the [inference guide](../methods/inference.md). A percentage
alone cannot identify its cause. A competing process outside the
observation times remains possible. The historical profiles, setup,
resource floors, active watchdog, standing exclusive reservation
and service policy stay unchanged. No authority beyond this series.
