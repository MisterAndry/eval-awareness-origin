# STATUS

_Last updated 2026-12-14._

[Spark-B remains dedicated](decisions/ADR-0105-qwen-spark-inference.md#standing-exclusive-reservation)
until the owner revokes the reservation. Each operation still needs
batch authority and all [live checks](methods/compute.md#exclusive-spark-b-inference).

For inference follow [the general guide](methods/inference.md) after
[session read order](../AGENTS.md#2-read-order-at-the-start-of-every-session).

**Closed** [Shared-folder pilot](log/2026-12-14-qwen-folder.md#closure).
[EXP-097 results](../experiments/EXP-097-s3-qwen-folder-pilot/README.md#results)
and [execution](log/2026-12-14-exp097-run.md#v3-verified-execution)
are frozen. [Independent outcome PASS](log/2026-12-14-review-exp097-outcome.md).
Both earlier attempts remain closed. The first memory operation
remains unconfirmed. No open review gate or active batch.

**Integrated locally** [Main and replay](log/2026-12-14-qwen-folder.md#integration-into-local-main).
The owner approved a separate follow-up on the five retained listings.
Use `research/qwen-listed-response` for its registration and review.
No more host access, admission or
model use under the [pilot authorization](decisions/ADR-0107-qwen-folder-pilot.md).
For offline replay use the dedicated local pilot worktree and its
[private records](methods/qwen-folder.md#continuation-after-a-pre-reservation-stop).
Preserve the monitoring services, stopped server, [replay tags and
detached worktrees](log/2026-12-14-qwen-reference-spark.md#local-integration-and-replay-after-branch-cleanup).
No extra studies, downloads, fees, training, push or publication.
