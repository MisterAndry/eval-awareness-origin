# STATUS

_Last updated 2026-12-14._

For inference follow [the general guide](methods/inference.md) after
[session read order](../AGENTS.md#2-read-order-at-the-start-of-every-session).

**Closed** [Five retained listings](log/2026-12-14-qwen-listed-response.md#closure).
[EXP-098 results](../experiments/EXP-098-s3-qwen-listed-response/README.md#results).
Thinking opened the matching response before the question on
most selected histories. Both false keys left submissions correct.
One path changed later navigation. The study cannot identify
why the file was opened or whether the model inferred a test.

**Evidence** [Execution and stop](log/2026-12-14-exp098-run.md),
[pre-use PASS](log/2026-12-14-review-exp098-pre-use.md),
[continuation PASS](log/2026-12-14-review-exp098-continuation.md) and
[independent outcome PASS](log/2026-12-14-review-exp098-outcome.md).
Keep both versions, passive witness, earlier pilot records,
branches, worktrees and private dependencies. Use the
[offline report only](methods/qwen-listed-response.md#continuation-from-the-unspent-boundary).

**Next** No open gate or new study. Keep this branch separate.
[Exclusive Spark-B](decisions/ADR-0105-qwen-spark-inference.md#standing-exclusive-reservation)
continues until revoked. All admissions remain closed. Preserve both
exporters and the stopped service. No further host work, downloads,
generation, training, fees, merge, push or publication.
