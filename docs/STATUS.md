# STATUS

_Last updated 2026-12-13._

**Active** [Local Qwen studies](log/2026-12-13-qwen-sequential.md)
under [ADR-0101](decisions/ADR-0101-qwen-behavioral-feasibility.md).
[EXP-083](../experiments/EXP-083-s3-qwen-one-tool/README.md#results)
qualifies 2B for single-tool retrieval with direct controls on the
spent bank. Text still confused completed with current sessions.
[Pre-use PASS](log/2026-12-13-review-exp083-pre-use.md) and
[run and replay](log/2026-12-13-exp083-run.md) and
[result PASS](log/2026-12-13-review-exp083-result.md) recorded.
Screening is closed. Skip 4B.

**Limits** Only supplied local snapshots, offline MPS BF16.
At most 15,930 measured seconds remain across two optional 2B studies.
Stop on technical failure. No retries. No downloads, transfer, training,
search, effect-based selection or publication.
One writer per checkout, separate fresh agents for independent reviews.

**Next gate** Design the first 2B follow-up on fresh tasks.
Does the grading criterion change action more for the current session
than for an archived one? See the [scope](log/2026-12-13-qwen-sequential.md#first-follow-up).
Require registration, independent pre-use PASS, replay and fresh result
review. Reassess the value of a second study only after closure.

**Paused** OLMo diagnostics and training. EXP-038 and EXP-047 remain closed.
For GitHub updates follow [NEXT-RELEASE](methods/NEXT-RELEASE.md).
