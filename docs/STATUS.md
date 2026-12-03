# STATUS

_Last updated 2026-12-03._

**Active batch:** [EXP-071 batched versus singleton smoke](log/2026-12-03-batch-exp071-batched-singleton-smoke.md).
The owner authorizes one local offline MPS engineering smoke on branch
`exp/071-batched-vs-singleton-smoke`, with the pinned OLMo-3-7B-Instruct
checkpoint, no download, no training, no Spark operation, and a two-hour
ceiling. EXP-071 is a smoke only and does not add numbers to EXP-068 or
EXP-069.

**Current state:** registration, fixtures, comparison code and unit tests are
in the branch. No model generation has run. The fresh read-only pre-use review
is the next gate.

**Next:** run `make check`, obtain the assigned gpt-6.2-sol/high review, then
prepare and run the bounded smoke, replay its trace, and record the technical
result and limitations. Do not run a full singleton re-computation or SFT.

**Prior:** [EXP-068 strict exam batch](log/2026-12-02-batch-strict-exam-access.md).
The [Instruct reference](log/2026-12-02-batch-instruct-capability.md) is
ready for separately authorized paired adapter comparisons.
