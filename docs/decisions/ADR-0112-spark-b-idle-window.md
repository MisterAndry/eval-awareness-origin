# ADR-0112 Prospective Spark-B GPU idle window

**Date:** 2026-12-15
**Status:** accepted 2026-12-15 by explicit owner direction through the curator

## Context

The [first EXP-100 admission](../log/2026-12-15-exp100-run.md) stopped
after a 3% reading and an empty compute PID query. The check followed
a completed cache operation. A [previous admission](../log/2026-12-14-exp098-run.md#stop-on-the-third-admission)
also stopped on brief activity. An empty process list cannot establish
the source of either reading. Repeating an entire admission to observe
a longer quiet interval could risk reusing a spent operation.

## Options considered

The old window can reject an otherwise quiet machine on one 3% reading.
Simply raising its threshold still rejects repeated smaller readings.
A bounded series permits fresh evidence of quiescence within the same
check. Longer windows add delay and do not guarantee future exclusivity.

## Decision

Starting with EXP-100 v2, until the owner changes it, apply this
[standing rule](../methods/compute.md#prospective-spark-b-idle-window)
to every new Spark-B GPU idle window. Take at most ten readings total,
three seconds between readings, and stop successfully at the first pair
of consecutive 0% readings. Allow repeated 1–20% readings inclusive,
resetting the zero count each time. Reject immediately on any reading
above 20%, compute PID, invalid device, driver or telemetry, failed
read or failed wait. Reject on exhaustion without the pair. No new
series to rescue a rejection. The GPU may still become busy afterwards.

## Consequences

No change to active-load monitoring, memory, CPU, disk, OOM,
service or hardware checks, preserved registrations, evidence or
historical replay. No permission for a retry, new study, service
change or unguarded release. Keep [ADR-0105](ADR-0105-qwen-spark-inference.md)
and the separate scope of each approved use. A new execution version
requires explicit use of the reviewed profile. See
[the distinct high-memory start](ADR-0111-integral-screen.md#separate-start-after-the-first-admission-stop).
