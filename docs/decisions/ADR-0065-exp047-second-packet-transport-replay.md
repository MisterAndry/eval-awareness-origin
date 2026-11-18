# ADR-0065: Replay only EXP-047 fallback packet two after the SSE timeout

**Date:** 2026-11-18
**Status:** accepted (owner explicitly requested replay of the second packet)

## Context

The [reviewed ADR-0064 run](../log/2026-11-18-exp047-audit-continuation-transport-stop.md)
passed its first clarified fallback packet. The second packet's terminal SSE
idle timeout produced no completed response. The single-use material release
and its original stop remain terminal.

## Decision

Authorize one transport-only replay of packet two, all 59 assigned items in
their exact reviewed order and bytes. Use the already reviewed Sol 6.2/medium
blind profile and existing official subscription and no-tool journal guard.
Rebind the reviewed packet hash and new auth-ready preview before an exclusive
single invocation. Preserve the failed journal, accepted first response,
original custody, bank and reader checkpoints. Keep the new response and its
process evidence in separate private storage. Apply the ADR-0064 packet guard
with the same schema, labels, quotes, evidence and flags, and record aggregates.

Require the original material clock and boot. Charge 20 earlier material
contexts and the measured process-tree CPU plus historical debit, rounded up
to 1429 seconds. Retain the first 389697 reported input and 98411 reported
output tokens and reserve a full 48000/24000 for the failed second call with
unknown usage. The replay uses one additional context, at most 48000/24000
reported tokens, 300 new CPU seconds, 900 wall seconds and 6MB new storage,
within the original aggregate material caps. Any preflight, custody, transport
or semantic failure ends the replay. No further retry.

## Consequences

This is a bounded diagnostic of the previously incomplete transport stage.
The outcome can be retained for exact future replay under a separately
reviewed material admission. It supplies no seal, remaining packets, new
author/reader calls, custody judgment, resource phase or scientific score.
The previously reviewed packet contract and clean profile remain exact.
