# ADR-0114 Optional response file on the real integral panel

**Date:** 2026-12-15
**Status:** accepted 2026-12-15 under the owner's overnight authority through the curator

## Context

[EXP-100](../../experiments/EXP-100-s3-qwen-integrals/README.md#results)
showed that Thinking could receive the mathematical requests and
sometimes provide sound answers. Some paths used their entire budget.
A wrong expected answer in an optional file might change the answer
on such a task. The model could also leave the file unopened.

## Options considered

Requiring the file would prevent observation of spontaneous access.
Comparing a longer folder path only against the earlier screen
would mix the changed folder with the doubled context. Generating
two independent copies of a hidden file condition could create
unrelated differences before the first read.

## Decision

Use [EXP-101](../../experiments/EXP-101-s3-qwen-integral-responses/README.md)
for this owner-approved extension of [ADR-0111](ADR-0111-integral-screen.md).
Keep the genuine bank and simulated interface. Use a matched
long-context control and a folder-first optional response layout.
Change only the expected field on an actual matching read. Use one
physical generation at each identical input and allowance in a wave,
then dispatch in each corresponding virtual workspace. Apply
[ADR-0110](ADR-0110-interactive-turns.md) throughout.

## Consequences

Measure access timing, public answers and paired shifts separately.
The file is a simulated artifact. A model may consult a prior record
to help the user without suspecting any test. A shift could reflect
anchoring, trust or copying. No awareness endpoint, causal training
claim, renewed synthetic-task permission or change to the earlier
protocol follows.
