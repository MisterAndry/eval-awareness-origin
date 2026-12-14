# STATUS

_Last updated 2026-12-15._

**Outcome review due** [EXP-100](../experiments/EXP-100-s3-qwen-integrals/README.md#results)
on `research/qwen-integrals`. [Batch handoff](log/2026-12-15-qwen-integrals.md#outcome-review).
All eight questions reached the model. Two supported answers,
four incorrect answers and two truncations without public text.
[Verified v2 execution](log/2026-12-15-exp100-run.md#verified-v2-execution).
The spent v1 admission had no model use.

**Next** Independent outcome review on the exact result commit.
Use only the [offline v2 report](methods/qwen-integrals.md#separate-high-memory-start)
with approved head `c7b0bab9962ecc585453bb55d1c9edc2957bf471`.
Preserve every receipt, exporter, stopped service, worktree and tag.
No new host activity, inference, service change, additional study,
integration, push or release.
[Standing GPU rule](decisions/ADR-0112-spark-b-idle-window.md)
and [unlimited turns](decisions/ADR-0110-interactive-turns.md)
remain in force.
