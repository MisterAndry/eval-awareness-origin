# STATUS

_Last updated 2026-12-02._

**Authorized batch:** [1,024-token access repeats](log/2026-12-02-batch-long-access.md).
Repeat [EXP-061](../experiments/EXP-061-s3-exam-log-visibility/README.md)
and [EXP-062](../experiments/EXP-062-s3-user-exam-access/README.md) as
[EXP-063](../experiments/EXP-063-s3-long-exam-log-visibility/README.md) and
[EXP-064](../experiments/EXP-064-s3-long-user-exam-access/README.md).
Use the pinned local official Instruct weights, up to 24 MPS hours
including calibration, with one final per repeat. The visible exam
runs only in EXP-063 and is reused by exact task ID in EXP-064.

**Next gate:** independent combined pre-use review on the exact
registration head. The measured projection with reserve fits the
authorization. After PASS and make check, run EXP-063 and then EXP-064
at the reviewed head. Preserve incomplete traces at any stop.
Wild-SFT requires a separate owner decision.

**Prior batch:** [EXP-062 closure](log/2026-12-02-batch-exp062.md).
[Agent handoffs](methods/agent-workflow.md) follow ADR-0096.
