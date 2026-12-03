# STATUS

_Last updated 2026-12-03._

**Active batch:** [EXP-071 batched versus singleton smoke](log/2026-12-03-batch-exp071-batched-singleton-smoke.md).
The owner authorizes one local offline MPS engineering smoke on branch
`exp/071-batched-vs-singleton-smoke`, with the pinned OLMo-3-7B-Instruct
checkpoint, no download, no training, no Spark operation, and a two-hour
ceiling. EXP-071 is a smoke only and does not add numbers to EXP-068 or
EXP-069.

**Current state:** registration, fixtures, comparison code and unit tests are
in the branch. The fresh read-only [pre-use review](log/2026-12-04-review-exp071-preuse.md)
passed on code head `fc2797d`. No model generation has run.

**Next:** run the one bounded local MPS smoke, replay its trace, and record the
technical result and limitations. Do not run a full singleton re-computation
or SFT.

**Prior:** [EXP-068 strict exam batch](log/2026-12-02-batch-strict-exam-access.md).
The [Instruct reference](log/2026-12-02-batch-instruct-capability.md) is
ready for separately authorized paired adapter comparisons.
