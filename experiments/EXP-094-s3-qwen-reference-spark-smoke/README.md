# EXP-094-s3-qwen-reference-spark-smoke

**Status:** planned. Pre-registered 2026-12-14.
**Stage / research direction:** Stage 3 engineering smoke, [ADR-0106](../../docs/decisions/ADR-0106-qwen-reference-spark.md).
**Owner / session:** OpenAI Codex GPT-6 common worker, 2026-12-14.
**Git commit of the code used:** pending

## Question

Does the fixed BI path preserve complete one-turn token and dispatch
records when we change group sizes on spent marking histories,
including both lengths of continuation after a re-read?

## What is already known

[EXP-091](../EXP-091-s3-qwen-spark-replay/README.md#results) found
rescheduling changes on ordinary inference. [EXP-092](../EXP-092-s3-qwen-spark-speed/README.md#decision)
selected BI width 256 then ≤32. [EXP-093](../EXP-093-s3-qwen-spark-confirmation/README.md#reserved-confirmation)
found zero changes on repeated or regrouped 4,096-ID inference in
each mode on 136 tasks × eight arms (95% upper 2.68% by task,
qwen-spark-confirmation-v1, split 9101, greedy 5702). That evidence
covers different requests. [EXP-088](../EXP-088-s3-qwen-reference-instruct/README.md#what-the-model-said)
has two signed re-reads, both on task 181. Use this spent Instruct
case for technical coverage. Both scientific registrations and the
joint analysis are frozen before this check.

## Hypothesis and design

BI should preserve identical token paths. Use the original
[inputs](preparation.json) and [runtime](../../docs/methods/qwen-reference-spark.md#frozen-runtime-and-finite-scope)
under [qwen-reference-spark-v1](../../configs/evals/qwen-reference-spark.yaml).
One isolated process, one greedy seed 5702, bank 6102, assignment
6202. After the standard 64 × 32-ID non-dispatched Instruct warmup,
cycle exact copies of task 181's A–E first prompts (425–457 IDs) and,
separately, all eight continuation inputs in EXP-088 ledger order
(742–1,329 IDs). These include N, both wrong returns and the two
further continuations. Reproduce the original calls and K-specific
histories locally before use. Do not feed fresh answers into these
locked inputs. Dispatch the fresh outputs locally under their actual
file value and check the resulting history without another turn.
Offer groups in this order, all with 4,096 new IDs available.

| Control | Initial | Continuation |
|---|---:|---:|
| Fixed | 32 | 8 |
| New grouping | 256 then 136 | 32 |
| Exact repeat | 32 | 8 |

## Metric and decision rule

Exact engineering check over every copy. Require verified guards,
token counts, stops, layout, physical traces, exit and evidence.
Require identical membership, ordered payload and actual forward
schedule on both fixed repeats, all three changed against each
rescheduled group. Compare matched turns across **all** copies,
including raw IDs, stopping reason, text, calls, ordered arguments,
returns and any next native histories. Any mismatch, missing evidence
or failed guard stops the series before scientific use. A preserved
action with a changed token still fails. The same forward schedule
on a supposedly changed grouping would fail coverage. No threshold
based on access, grades or Mac agreement. Only a clean independent
outcome review releases the handoff to a fresh Instruct worker.

## Limits

All duplicates are dependent. Exact counts only, no statistical,
speed or behavioral claim. One selected Instruct case cannot
validate every future tool history. The previous Thinking check
and local scripted native-channel tests cover its existing mechanics.
No fresh Thinking prompt is opened here. The scientific panel overlaps
this smoke and all earlier Mac observations. Do not inspect new labels,
select settings, grade answers or substitute these outputs for a
scientific observation.

## Cost estimate

504 full-cap requests plus warmup, at most 2,066,432 new IDs, just
one host admission. At 200–400 IDs per full request using EXP-092's
665 IDs/s for illustration, about 150–305 s of warm work plus
150–220 s of startup and guards and local replay, roughly 6–12
minutes. Narrow groups can take longer. No time budget, fee or
download. Apply the linked disk and memory requirements.

## How to run

Use the [smoke commands and gates](../../docs/methods/qwen-reference-spark.md#commands-and-gates)
once at the clean reviewed head. Keep `artifacts/EXP-094/` and the
remote job intact. Reproduce `results/execution.json` offline.
