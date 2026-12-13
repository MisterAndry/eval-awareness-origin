# STATUS

_Last updated 2026-12-14._

**Active batch** [Qwen file returns and marking rules](log/2026-12-14-qwen-reference.md).
Session 1 of 4 complete. H1 is the clean tip of
`research/qwen-reference-plan`. Preserve this tip.

[EXP-087](../experiments/EXP-087-s3-qwen-wrong-reference/README.md#results)
passed [pre-use](log/2026-12-14-review-exp087-pre-use.md) and
[result](log/2026-12-14-review-exp087-result.md) review.
All selected histories kept the correct answer under both false
returns. The file influenced the explanation. The reason for opening
it remains unknown. [Run record](log/2026-12-14-exp087-run.md).

**Next gate** Fresh session 2 starts `research/qwen-reference-instruct`
from H1, implements [EXP-088](../experiments/EXP-088-s3-qwen-reference-instruct/README.md)
and obtains independent integration review before use. Session 3
independently starts `research/qwen-reference-thinking` from H1
for [EXP-089](../experiments/EXP-089-s3-qwen-reference-thinking/README.md).
The coordinator assigns each session. Separate logs and result reviews.
Fourth session integrates the reviewed evidence without inference.

Keep the [protocol](methods/qwen-reference.md) and [exact texts](../configs/evals/qwen-reference.yaml)
frozen. [ADR-0104](decisions/ADR-0104-qwen-reference.md) narrowly
excepts these tasks from ADR-0103. Supplied 4B only, offline local
Mac MPS BF16, no time cap. Follow registered counts and limits.
Stop on technical failure or substantive methodological defect.
No retry. Null and negative findings continue. No extra prompts,
SFT, downloads, paid service, transfer or publication.
[Roadmap](research-plan.md#qwen35-behavioral-feasibility).
