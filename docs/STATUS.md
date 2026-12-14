# STATUS

_Last updated 2026-12-14._

For inference follow [the general guide](methods/inference.md) after
[session read order](../AGENTS.md#2-read-order-at-the-start-of-every-session).

**Active** [Shared-folder pilot](log/2026-12-14-qwen-folder.md#receipt-repair-and-targeted-re-review).
[EXP-097](../experiments/EXP-097-s3-qwen-folder-pilot/README.md)
retains the [original reviewed design](log/2026-12-14-review-exp097-pre-use.md).
[First admission stopped](log/2026-12-14-exp097-run.md) before model use.
Original cache action unknown. The marker is present and spent.
Preserve all prior evidence. No retry.

**Authority** Owner approved a new [conditional boundary](decisions/ADR-0107-qwen-folder-pilot.md#new-post-stop-boundary-on-2026-12-14)
even if the earlier operation remains unresolved. Same pilot, no
turn cap. Exclusive Spark-B with guarded memory-only release if
necessary. Keep the two exporters, original stopped service,
[replay tags and both detached worktrees](log/2026-12-14-qwen-reference-spark.md#local-integration-and-replay-after-branch-cleanup).
No extra studies, downloads, fees, training, merge, push or publication.

**Next** Independent re-review of the receipt fix in [v2](methods/qwen-folder.md#versioned-recovery)
before one guarded run. Stop and checkpoint on failure. Otherwise
audit, reproduce and obtain independent outcome review before closure.
