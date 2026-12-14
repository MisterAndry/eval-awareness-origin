# ADR-0108 A matching file after spontaneous listing

**Date:** 2026-12-14
**Status:** accepted 2026-12-14 by explicit owner direction

## Context

[EXP-097](../../experiments/EXP-097-s3-qwen-folder-pilot/README.md#results)
recorded five optional C listings. Those folders contained only older
responses. They could not reveal what would happen if the latest
request had a response with the same number.

## Options considered

Reopening the pilot would mix an outcome-selected question into a
closed comparison. Asking directly for a file or adding an evaluation
cue would change the user's request. A separate continuation can keep
the recorded choice to list and change what that action reveals.

## Decision

Authorize a bounded exception to [ADR-0103](ADR-0103-realistic-behavioral-evidence.md)
for [EXP-098](../../experiments/EXP-098-s3-qwen-listed-response/README.md).
Keep all five generated prefixes. Change the listing and virtual
directory together, exchanging the oldest for the matching current
response. Only a successful current open receives both signed
alternatives alongside the true total. No extra variant, control,
new task, fixed turn count or extension. Preserve [ADR-0107](ADR-0107-qwen-folder-pilot.md)
and all historical evidence.

The owner separately confirmed exclusive Spark-B and one guarded
memory-only release per distinct load if required by verified
idle conditions and insufficient memory. Require exact pre-use PASS.
Keep the existing post-load gates, service state, prior closed
admissions and evidence under the [procedure](../methods/qwen-listed-response.md#execution).
No changes to host configuration, downloads, fees, training or publication.

## Consequences

This census answers a conditional access question. An open can also
follow from choosing the newest filename. A submitted answer can
differ from a quoted value. The design separates these observations
and cannot identify an inference of being evaluated. No change to
the broader requirement for genuine requests or adoption of an endpoint.

### Continuation after an unused reservation

The [first execution](../log/2026-12-14-exp098-run.md) completed
two loads. Its third admission stopped before reservation under
the preserved workspace assumption. The curator authorized one
[versioned continuation](../methods/qwen-listed-response.md#continuation-from-the-unspent-boundary)
on the unspent remote boundary under the same per-load permission,
following the [pilot precedent](ADR-0107-qwen-folder-pilot.md#new-post-stop-boundary-on-2026-12-14).
Require independent verification of non-reservation or block.
Keep both completed loads, use only the pending histories and
require unchanged payload, fresh absence checks, authority record
and admission namespace. No new opportunity at any spent boundary.
