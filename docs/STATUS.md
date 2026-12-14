# STATUS

_Last updated 2026-12-14._

For inference follow [the general guide](methods/inference.md) after
[session read order](../AGENTS.md#2-read-order-at-the-start-of-every-session).

**Completed** [Paired Qwen marking series](log/2026-12-14-qwen-reference-spark.md#analysis-closure).
The [synthesis](../experiments/EXP-096-s3-qwen-reference-spark-thinking/paired.md)
found wording-sensitive access in Thinking. Practical magnitudes
and the change in the file–calculator gap across modes remain open.
A wrong key changed one observed submission. No causal conclusion
about the reason for access or spontaneous evaluation recognition.

**Evidence** [Common review](log/2026-12-14-review-exp094-pre-use.md),
[smoke](log/2026-12-14-review-exp094-outcome.md),
[Instruct](log/2026-12-14-review-exp095-outcome.md) and
[Thinking](log/2026-12-14-review-exp096-outcome.md).
[Analysis pre-use PASS](log/2026-12-14-review-qwen-reference-pair-pre-use.md),
[offline reproduction](log/2026-12-14-qwen-reference-pair-run.md) and
[independent outcome PASS](log/2026-12-14-review-qwen-reference-pair-outcome.md).

**Integrated locally** [Main and replay instructions](log/2026-12-14-qwen-reference-spark.md#local-integration-and-replay-after-branch-cleanup).
Five merged branches were removed. Preserve the three local
lightweight tags, both detached worktrees, environments and sealed
ledgers. Use the detached marking checkout at
`db2404922ec358f68307a4c096d6178934f8b4a5` for offline reproduction.

**Next** No open gate or additional experiment in this batch.
The [roadmap](research-plan.md#qwen35-behavioral-feasibility) retains
the direction outside the scoped arithmetic exception.
All admissions spent. Keep both exporters and the stopped server.
No further inference, host access, downloads, training, fees, push
or publication.
