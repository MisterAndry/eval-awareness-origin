# ADR-0066: Admit two exact EXP-047 fallback checkpoints in a new audit release

**Date:** 2026-11-18
**Status:** accepted (owner instructed continuation after packet two passed)

## Context

[ADR-0064](ADR-0064-exp047-fallback-flag-clarification.md) stopped on the
second packet's SSE transport after its first packet passed.
[ADR-0065](ADR-0065-exp047-second-packet-transport-replay.md) preserved the
second packet's subsequent complete, passing response outside that closed
release. Both packets used the exact reviewed input bytes and same blind Sol
6.2/medium policy. Their use in a full audit needs exact independent pre-use.

## Decision

Prepare one new audit release from the original author, verified bank, 16
accepted primary-reader journals, and two verified fallback packets. Adopt
the same assignments and clarified prompt. Reproduce all guard checks from
both completed fallback receipts. Account for the failed transport with a
full per-call token reserve. Use up to six new fallback and 16 custodian
contexts. Stop on the first registered failure. Require the original boot,
continuous 48-hour deadline and original material and scientific budgets.

Keep historical custody immutable. Read the verified bank at its original
regular path with the existing read-only consumer and digest checks. Keep
its custody metadata and bank path distinct, without a third bank copy.
Keep write-once new role evidence and a durable one-use release marker
outside movable custody. Bind both older completed responses and their
actual client snapshots to the new seal independently. Retain both prior
failed contexts and the diagnostic as recorded exposure exclusions.

After exact independent pre-use PASS, the continuation may reach a seal,
the original resource admission, development and separately gated
conditional one-shot final. A distinct independent actual-outcome review
is required. The preceding ADR-0064 review allocation has only 4530 input
tokens left. This decision starts model-free engineering and does not expand
the reviewer allocation. Record any additional reviewer authority before use.

## Consequences

The first two completed responses are available for checkpoint reuse after
admission. Scientific rules and endpoint definitions remain fixed. The
historic stop and one-packet diagnostic stay in their own records.
