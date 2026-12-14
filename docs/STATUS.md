# STATUS

_Last updated 2026-12-14._

For inference follow [the general guide](methods/inference.md) after
[session read order](../AGENTS.md#2-read-order-at-the-start-of-every-session).

**Review** [Shared-folder pilot](log/2026-12-14-qwen-folder.md#pre-reservation-continuation).
[EXP-097](../experiments/EXP-097-s3-qwen-folder-pilot/README.md)
retains its [reviewed design](log/2026-12-14-review-exp097-pre-use.md).
[Original admission](log/2026-12-14-exp097-run.md) spent, operation unknown.
[Reviewed v2](log/2026-12-14-review-exp097-receipt.md)
[stopped before reservation](log/2026-12-14-exp097-run.md#v2-pre-reservation-stop).
Preserve both closed attempts. No model use or branch yet.

**Next** Independent review of the [v3 technical continuation](methods/qwen-folder.md#continuation-after-a-pre-reservation-stop).
Only after exact PASS verifying the unspent remote reservation
and only with fresh live guards, run this version once, verify
offline and assign a fresh outcome review. Stop and checkpoint on
any uncertainty or new failure. Keep the
[owner scope](decisions/ADR-0107-qwen-folder-pilot.md), two monitoring
services, original stopped server, [replay tags and detached worktrees](log/2026-12-14-qwen-reference-spark.md#local-integration-and-replay-after-branch-cleanup).
No extra studies, downloads, fees, training, merge, push or publication.
