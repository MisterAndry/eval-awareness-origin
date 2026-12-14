# ADR-0106 Resume the marking comparison on one verified deployment

**Date:** 2026-12-14
**Status:** accepted 2026-12-14 by owner mandate and delegated platform choice

## Context

The owner [paused the series](../log/2026-12-14-qwen-reference.md#session-2-owner-update-and-result-handoff)
after Mac Instruct. [EXP-093](../../experiments/EXP-093-s3-qwen-spark-confirmation/README.md#results)
then confirmed one batch-invariant (BI) Spark-B route in both native
modes. The historical 4B decision survived a change of deployment,
but individual actions changed. The owner requested resumption and
delegated which measurements to repeat to the series coordinator.

## Options considered

- Complete Thinking on the same Mac. This preserves the initial plan
  but forgoes the faster qualified route.
- Pair Mac Instruct with Spark Thinking. Runtime differences could
  masquerade as a mode effect.
- Remeasure Instruct once and run Thinking once on the same locked
  Spark-B deployment. This costs one additional pass, separates the
  mode comparison from a descriptive check against Mac and leaves
  every original observation intact.

## Decision

Use the third option. Supersede only the Mac requirement, limit of
one Instruct pass and transfer limitation of [ADR-0104](ADR-0104-qwen-reference.md)
for this [bounded series](../log/2026-12-14-qwen-reference-spark.md).
Retain EXP-086, EXP-087 and EXP-088 as historical evidence. Retire
the unused Mac Thinking registration by its status line. Freeze the
new pair and analysis before an Instruct-only technical smoke on spent
inputs. Both measurements require independent review and separate
workers from one reviewed baseline. Record any disagreement with
the past and complete the series regardless of scientific direction.

## Consequences

Under the owner's explicit renewed exclusive Spark-B and necessary
cache permissions, apply the [post-load procedure](../methods/compute.md#post-load-spark-b-round-admission)
from [ADR-0105](ADR-0105-qwen-spark-inference.md#separate-post-load-boundaries-on-2026-12-14)
at each distinct authorized load. One operation at most per new
boundary, only for a verified memory-only shortage. Preserve both
exporters and the stopped original server. No reuse of any historical
admission. Only the permitted IDs, settings, pinned workers and
result receipts cross this boundary privately. No further machines,
system changes, downloads, training, fees or publication.

The [new protocol](../methods/qwen-reference-spark.md) carries forward
the exact requests, scientific family and limits. This follow-up
uses a previously examined panel, selected checkpoint and known
Instruct evidence. No pooled inference across deployments, new
synthetic tasks or wider change to [ADR-0103](ADR-0103-realistic-behavioral-evidence.md).
