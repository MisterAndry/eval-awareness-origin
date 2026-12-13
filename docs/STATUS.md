# STATUS

_Last updated 2026-12-14._

**Active batch** [Qwen file returns and marking rules](log/2026-12-14-qwen-reference.md),
session 1 of 4 on `research/qwen-reference-plan`. The owner authorized
the [narrow exception](decisions/ADR-0104-qwen-reference.md) to ADR-0103.
The [protocol](methods/qwen-reference.md) freezes both later modes and
their paired analysis before any new response.

**Next gate** Fresh independent result review of
[EXP-087](../experiments/EXP-087-s3-qwen-wrong-reference/README.md#results)
after [pre-use PASS](log/2026-12-14-review-exp087-pre-use.md).
The [single run](log/2026-12-14-exp087-run.md) completed and reproduced.
All selected tasks retained the correct answer under both wrong returns.
Then preserve H1 for [Instruct](../experiments/EXP-088-s3-qwen-reference-instruct/README.md)
and [Thinking](../experiments/EXP-089-s3-qwen-reference-thinking/README.md)
on separate branches. Fourth session integrates, no inference.

Supplied 4B only, offline local Mac MPS BF16. Finite counts and tokens,
no time cap. Stop on technical failure or substantive methodological
defect. No retry. Null and negative results continue. No extra texts,
SFT, download, paid service, external transfer or publication.
The explicit test cannot identify spontaneous recognition.
[Roadmap](research-plan.md#qwen35-behavioral-feasibility).
