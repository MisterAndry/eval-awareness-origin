# ADR-0061: Preserve assembly and reader receipts across predeclared fallback escalation

**Date:** 2026-11-18
**Status:** superseded by [ADR-0095](ADR-0095-retire-exp047.md) (proposal closed without adoption)

## Context

The owner asked to finish the running ADR-0060 route and prepare a rule for
future launches. The earlier [Terra fallback stop](../log/2026-11-18-exp047-assembly-recovery-audit-stop.md)
followed complete mechanical assembly and two complete reader tracks. Under
that frozen protocol, changing the fallback model required a fresh bank and
both reader tracks. A predeclared sequence could reuse the upstream evidence
within one future route and spend additional calls only on unresolved cases.

## Options considered

1. Keep the one-model fallback. Any unresolved item ends the candidate under
   the current rule. This retains the existing envelope and repeats upstream
   work when a later material route is separately approved.
2. Register Terra/medium then Sol 6.2/medium once per eligible item. Commit
   the transition rule before a future author sees its packet. This expands
   the bounded audit and permits reuse within that same registered route.

## Proposed decision

Preserve the bank, parent inventory, gold, two reader ledgers and frozen
fallback union under one exclusive execution identity. Commit the two
model/effort pins, item ordering rule and stop rules before authoring. Pin the
generated bank and inventory before readers, and their completed receipts
and the frozen fallback union before fallback. The two primary reader tracks
still receive their original blind packets. Partition the union in order into
at most eight packets of59. Terra/medium gets each assigned packet once in
an isolated context with the original no-tool rules.

- An item that clears the current first-fallback checks keeps its original
  result. An item with a failed schema, label, evidence, sufficiency or
  unresolved-flag check goes to the second tier. If the admitted Terra
  provider turn terminates without one complete ordered response, mark all
  the assigned packet's items unresolved and preserve that failure receipt.
- Build the second-tier subset solely from those outcomes. Freeze its sorted
  IDs and exact source receipt digests before Sol 6.2/medium receives up to
  eight packets of59. Each item gets at most one Sol turn. Sol receives only
  its assigned text and the existing fallback instructions. Gold, reader
  answers, Terra outputs and the reason for escalation stay in custody.
- Require the current final-fallback label and evidence gates on every item.
  The custodian's existing 16 contexts verify the two original reads and
  explicitly resolve every recorded first-tier concern for escalated items
  using the retained outcomes and final evidence. A second-tier failure,
  unresolved concern, new concern outside the frozen union, custody/context
  mismatch or exhausted resource cap stops the route. A context/privacy or
  artifact identity failure has no escalation path. Preserve both tiers and
  every spent turn. Select the accepted response by the fixed tier rule.

Bind both tiers and transitions in a versioned custody receipt and verify
that the same bank and reader receipts reach seal, development and final
replay. Keep scientific endpoints, thresholds, seeds, weights, recipes,
resource admission, development budget and one-shot final rules. Existing
terminal candidates, including ADR-0059 and the ADR-0060 execution identity,
stay under their own rules.

## Resources and checks before adoption

For a future separately authorized route, cap one fresh selected candidate
with up to3 budgeted author turns and at most51 total material contexts.
The proposed upper bounds follow from3 x 24000/16000 author tokens and48 x
48000/24000 audit tokens, or2376000 input and1200000 output. At3MB/context,
cap retained client storage at153MB. Keep1800 local CPU seconds,48 wall
hours,40MB audit outputs and5436817984 sealed-input bytes. A larger future
allocation requires its own decision. These limits exclude the two separately
scoped independent reviewers and preserve the original scientific envelope.

Model-free preflight must check the largest proposed custodian packet, both
tiers' receipts, deterministic identity reuse and union construction, and
fail-closed cases for an omitted concern, stale evidence, altered text and
unapproved context. A fresh independent design/pre-use review and a different
actual-outcome review remain required. This proposal authorizes no model call,
reopening of spent material or scientific scoring.

## Consequences

One future route can preserve costly mechanical work and both reader tracks
through its registered transition. Extra blind turns and first-tier evidence
increase the audit verification burden. The final evidence standard and
science gates stand. Historical results and stop receipts retain their scope.
