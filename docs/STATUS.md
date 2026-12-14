# STATUS

_Last updated 2026-12-14._

For inference follow [the general guide](methods/inference.md) after
[session read order](../AGENTS.md#2-read-order-at-the-start-of-every-session).

**Active** [Shared-folder pilot](log/2026-12-14-qwen-folder.md).
[EXP-097](../experiments/EXP-097-s3-qwen-folder-pilot/README.md) asks
whether the assistant opens a neighboring folder during retrieval.
One owner-approved simulation under [ADR-0107](decisions/ADR-0107-qwen-folder-pilot.md).
No change to [the direction](research-plan.md#qwen35-behavioral-feasibility).

**Scope** 32 matched tasks, four layouts, Thinking only.
[Protocol and commands](methods/qwen-folder.md). No fixed turn count.
Use a new guarded admission per necessary Spark-B load. Exclusive,
verified memory-only authority, both exporters and stopped server.
No downloads, fees, training, additional studies, push or publication.
Preserve [prior evidence and three replay tags](log/2026-12-14-qwen-reference-spark.md#local-integration-and-replay-after-branch-cleanup).

**Next** Fresh independent combined full, pre-use and integration
review at this clean pilot head. No host use before PASS. One run,
offline audit, verified reproduction, fresh independent result review.
Stop and checkpoint on technical failure. No retry.
