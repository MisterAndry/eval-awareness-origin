# ADR-0063: Reuse accepted EXP-047 stages in the same execution

**Date:** 2026-11-18
**Status:** accepted (owner selected checkpoint implementation before the Terra launch)

## Context

The owner asked to keep completed work across later EXP-047 failures and
chose to implement this before launching the Terra reader route. In ADR-0060,
the bank and nine accepted reader packets were already available when a
single response failed JSON and returned only 29 of 59 items. The completed
work stays in the historical terminal custody. [ADR-0061](ADR-0061-prospective-fallback-escalation.md)
is a separate proposal for future semantic fallback after the reader tracks.

## Decision

Enable checkpoint reuse only in the not-yet-started [ADR-0062](ADR-0062-terra-reader-continuation.md)
Terra reader route. Bind resumption to the same committed material release,
original intent, exact runtime, source, role identities, packets and custody.
Allow one active local worker. Use `--resume` after an interrupted worker to
verify and reuse the selected author, finished assembly and private audit
inputs, and any complete earlier reader, fallback or custodian response.
Rebind each original journal and response to the same assigned packet and
validate it under the original acceptance rules. Rewriting model output or
re-asking a completed accepted packet is ineligible. A partial unaccepted
assembly can be archived once while keeping its accepted author. A started
turn without a completed trustworthy journal and process receipt stops
without a replacement. A terminal stop stays terminal.

Predeclare one possible replacement across both primary reader tracks. A
strict JSON or ordered item coverage failure after a complete, verified
response permits one fresh Terra/medium context for exactly the same packet.
Preserve the original response, journal and role context with the reason
and charge. Keep earlier accepted results. A semantic/evidence concern uses
the existing fallback or stop rules. A second malformed/incomplete packet,
a nonreader failure or a custody/context/privacy mismatch stops the route.
Permit the replacement only with at most two author trials and sufficient
room in the existing material context, token and byte ceilings. The seal
records the original failure and the distinct accepted replacement and is
verified against both journals. Historical receipts require zero retries.

Keep original 43 contexts,1992000 input and1008000 output tokens,1800 local
CPU seconds,48 hours,40MB audit outputs,129MB client storage and bound bank
bytes. Charge the original wall clock and all counted calls and tokens. A
crash leaves a conservative CPU bound using the elapsed unobserved interval.
If the remaining bound is exhausted, retain the stop. Archived partial
assembly counts against original storage and remains in custody.

The accepted seal, resource dry, smoke, development and final can be
verified and reused from their exact receipts. Reuse never reruns accepted
scoring, changes a frozen selection or admits a partial scientific attempt.
Scientific endpoints, thresholds, seeds, weights, recipes, resource forecast,
blindness and conditional one-shot final all stand. Obtain one combined
independent Terra and checkpoint pre-use review before launch, then a distinct
actual-outcome review. No new inference before pre-use or beyond the finite
route. No live reuse of previously stopped banks.

## Consequences

An eligible downstream interruption or one completed malformed reader packet
can preserve accepted upstream work within this identity. Resource and exact
provenance checks may still stop a resumed attempt. The unstarted alternate
model and historical measurement claims remain separate.

### Targeted pre-use confirmation

Preserve the [initial FIX verdict](../log/2026-11-18-review-exp047-terra-checkpoints-preuse.md).
Bind original elapsed time and the unresolved CPU interval to the same
macOS boot and its continuous raw monotonic clock. Recheck the verified
author count on replacement resume and seal verification. Verify a reused
seal against independently derived procedure identities from its exact
release and runtime. Test the three differences locally. The original
review has7751 input tokens left; its retained packet alone exceeds that
allowance. Use the same profile for one separate scoped OpenAI confirmation
of these corrections and the original independent actual-outcome review.
Keep the original combined128000/16000 token authorization, bounded safe
packets, and maximum600 review CPU seconds/40MB across this route. No
second correction confirmation or broader change.
