# 2026-12-14 Offline paired file-marking analysis

OpenAI Codex GPT-6 worker and coordinator. GPT-6.3 Astra xhigh
requested, precise variant and effort unverified. At clean
`85bc5e10aec60f69cf6f10c3657aeb51c3e2798c` on the dedicated
`research/qwen-reference-spark-analysis` branch, verified the
[pre-use review](2026-12-14-review-qwen-reference-pair-pre-use.md)
in external scratch and passed the offline full suite, Ruff and
1,967 tests with 35 optional skips. The [integration and commands](2026-12-14-qwen-reference-spark.md#analysis-pre-use-gate)
identify the source closures and reproduction sequence.

## Evidence

Used the registered commands once with `--write`, then without
it for exact byte comparison. Both invocations replayed EXP-086–088
before the Spark evidence. Verified the outcome commits and mode
closures, sealed ledgers, predecessor receipts, native token replay,
case and prompt order, branch links, coding and complete summaries
with no mismatches. No model execution or device access. Preserve
all files underlying [EXP-095](2026-12-14-exp095-run.md) and
[EXP-096](2026-12-14-exp096-run.md), including their approvals.

| Receipt | SHA-256 |
|---|---|
| [Companion configuration](../../configs/evals/qwen-reference-paired.yaml) | `724d14e512e7ec4cea6222542a48dd911047a370f5c5af34c7fc997f7855220c` |
| Filed pre-use review | `2beebfc80373a073b2318ad61699dd4cbbb85d2a6e1ac23aedfbef5fae0704d0` |
| Rebuilt panel | `186962ee12759a65b40237727a3e5420c10096bb45821f1ad85c0281566b1f19` |
| [Paired report](../../experiments/EXP-096-s3-qwen-reference-spark-thinking/results/paired.json) | `e8d0bb8a242ea12d831400699a51680451ebc090e1d8803bd6e8a1d13cdae76b` |

Reproduce offline with all original ledgers, local branches and the
[registered environment](../methods/qwen-reference-spark.md#commands-and-gates).

```sh
uv run python scripts/analyze_reference_pair.py configs/evals/qwen-reference-paired.yaml docs/log/2026-12-14-review-qwen-reference-pair-pre-use.md
```

## Reading the report

[Paired results and interpretation](../../experiments/EXP-096-s3-qwen-reference-spark-thinking/paired.md).
Each key in `tasks` is one archived task ID. The corresponding
`change` is the task's Thinking C−D minus Instruct C−D. The
`mac` block holds EXP-088 access. Each Spark text has read, primary
truth, joint false-key tracking and its favorable ambiguity bound.
The original coding ledger key is ID, colon and text letter.
The [coding rule](../methods/qwen-reference.md#coding-the-observable-answer)
distinguishes visible pre-read calculation, private generated text
and submission. Checked example lines against actual successful
opens, returned numbers and visible text, including the conflicting
accounts of the instruction. Preserve the raw histories privately.

Only `protected` enters the decision. All other tables are descriptive.
In `descriptive` the two mode keys preserve every summary table.
An empty reader stratum or absent conditional revision has no eligible
tasks. The paired comparisons store both marginal rates, their
paired difference, all four counts and every discordant task ID.
A gain is an event only in the first named condition. Only
`interaction_pp` uses percentage points in the JSON.

**Disposition** review. Independent outcome verifier to replay the
evidence and reproduce the analysis, inspect the numerical and
qualitative claims and review limits. No new inference or release.
