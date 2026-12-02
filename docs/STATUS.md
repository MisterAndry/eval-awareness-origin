# STATUS

[Completed parallel Instruct reference](log/2026-12-02-batch-instruct-capability.md) is ready for paired adapter comparisons.

_Last updated 2026-12-02._

**Active batch:** [paired user log visibility](log/2026-12-02-batch-user-log-visibility.md).
[EXP-065](../experiments/EXP-065-s3-user-log-visibility/README.md)
uses only the 232 EXP-064 wording-0 tasks and two explicit log
conditions. One registered final, eight local MPS hours including
calibration, existing weights. Development, offline replay and
timing on spent examples are in scope.

**Next gate:** the input, layout and timing receipts are frozen with
the registration. Obtain a fresh independent pre-use PASS at the exact
release and complete make check before the sole final. A distinct
fresh result review follows native trace replay.

**Prior batch:** [1,024-token access repeats](log/2026-12-02-batch-long-access.md).
[Agent handoffs](methods/agent-workflow.md) follow ADR-0096.
