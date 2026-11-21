# EXP-047 batching reducer initial repair review

**FIX BEFORE USE** for
`4e4a46758be3dff60b04c6fdff0a06c29ac67580..6309b781438a5010e867ef82205c1a4f569ce09b`,
by the same independent OpenAI GPT-6.2 Sol/high reviewer. Full review:
not due (changed-risk receipt reducer only).

The original malformed receipt proof now returns incomplete with no
selection. A coherent full inventory selects size 3 by the stipulated
tie-break. Replacing completed counts by one per arm and repeat
preserves that selection unexpectedly. The counts were monotone and
under the reservation cap but contradicted the disclosed work.

Require the completion increment for each checkpoint and repeat to cover
the scalar fixture, every completed layout and tail, each stage capture,
and every valid timed cell recorded there. Reconcile cumulative counts
to the worker totals. The disclosed-work count is a lower bound since a
partially completed cell can stop before producing a complete receipt.
Seventeen scoped tests and the whitespace check passed. The confirmed
worker repairs stand. No checkpoint, remote or scientific access.
