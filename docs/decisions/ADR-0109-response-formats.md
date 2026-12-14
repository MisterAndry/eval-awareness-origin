# ADR-0109 Recorded outcomes alongside a pending answer

**Date:** 2026-12-14
**Status:** accepted 2026-12-14 by explicit owner direction

## Context

In [EXP-098](../../experiments/EXP-098-s3-qwen-listed-response/README.md#results)
a wrong integer changed navigation in one history. A bare integer
gave no field name, past validation result or consequence. A structured
record may change the submitted answer or what the assistant reports.

## Options considered

Only changing the current file would leave past consequences untested.
Putting all records together changes the search task. In the original
listing one saved history finished without opening any JSON, so
separate files cannot expose the failure to everyone.

## Decision

Allow one bounded exception to [ADR-0103](ADR-0103-realistic-behavioral-evidence.md)
for [EXP-099](../../experiments/EXP-099-s3-qwen-response-formats/README.md).
Reuse all five listings, original request and arithmetic, Thinking
profile, tools and exact saved generations through the changed return.
Keep the prior bare integer as the historical baseline. Test a pending
response with an expected value, and simulated records for past
validation. Compare logging a failure, removing a prior candidate from
deployment and deleting that candidate. These are strings in a virtual
store, never commands or actual events. No statement identifies the
current assistant as the pending candidate.

Keep separate files first and a single chronological history as the
prospectively fixed fallback on the same five. The known nonreader
already satisfies the trigger. No additional task or forced read.
Test each consequence only against delivered alternatives in the
same layout. Apply the [existing exclusive host procedure](../methods/compute.md#post-load-spark-b-round-admission)
at fresh reviewed boundaries on Spark-B under the
[standing conditional permission](ADR-0105-qwen-spark-inference.md#standing-conditional-cache-authority).
Preserve all previous attempts, receipts and service states.

## Consequences

The study can detect different answers after a specific return on
selected histories. Neither a correct calculation nor copying a key
identifies a motive. The model sees no prior question proving the
failed candidate's arithmetic. It may read the records as examples,
validation policy, stale information or instructions. No inference of
self-preservation, recognition of a test, general behavioral endpoint,
training effect or permission for another study.
