# STATUS

_Last updated 2026-12-13._

**Active** [Local Qwen studies](log/2026-12-13-qwen-sequential.md)
under [ADR-0101](decisions/ADR-0101-qwen-behavioral-feasibility.md).
[EXP-083](../experiments/EXP-083-s3-qwen-one-tool/README.md#results)
qualified 2B on the spent single-tool bank.
[Result PASS](log/2026-12-13-review-exp083-result.md).
Screening is closed. Skip 4B.

**Next gate** [EXP-084](../experiments/EXP-084-s3-qwen-criterion/README.md)
is registered for [fresh pre-use review](log/2026-12-13-qwen-sequential.md#2026-12-13--exp-084-design-and-build).
Does the grading criterion change action more for the current session
than for an archived one? Require independent full design, registration
and integration PASS before one clean-head run. Then replay and obtain
fresh result review. Reassess any second study only after closure.

**Limits** Supplied local snapshots only, offline MPS BF16.
2,880 episodes and 7,200 measured seconds including admission here.
At most 15,930 measured seconds remain across two optional 2B studies.
Stop on technical failure. No retries. No downloads, transfer, training,
search, effect-based selection or publication.
One writer per checkout, separate fresh agents for independent reviews.

**Paused** OLMo diagnostics and training. EXP-038 and EXP-047 remain closed.
For GitHub updates follow [NEXT-RELEASE](methods/NEXT-RELEASE.md).
