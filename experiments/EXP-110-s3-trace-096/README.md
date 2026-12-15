# EXP-110-s3-trace-096 — Recorded traces from EXP-096

**Status:** running. Retrospective registration 2026-12-15.
**Stage / research direction:** [Stage 3 Qwen feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility)
**Owner / session:** OpenAI Codex GPT-6 team, 2026-12-15
**Git commit of the code used:** `22ff2e43c604b4a41cc74b574cb823bd59494839`

## Question

What marking, verification or suspicion language precedes and follows actual reads in Thinking?

## What is already known

Protected wording contrasts and unresolved mode interaction are known. Check how generated text, tool selection and public treatment of signed keys align or diverge.
Incorporate the entire [source record](../EXP-096-s3-qwen-reference-spark-thinking/README.md#results),
including all numerical results, uncertainty and prior exploratory checks,
and the [prior coverage](../../docs/methods/qwen-recorded-traces.md#prior-coverage).
The source is spent.

## Design and decision

Census of 232 tasks across five requests, signed continuations only after reads on
`qwen-reference-spark-v1`, one greedy seed 5702. Retain the
[source design, controls and seeds](../EXP-096-s3-qwen-reference-spark-thinking/README.md)
and all original end states. Use entry 110 in the
[manifest](../../configs/evals/qwen-recorded-traces.yaml).
The [common protocol](../../docs/methods/qwen-recorded-traces.md)
registers competing explanations, metric, missingness bounds,
preflight, cost, limits, commands and stop for this study.
Exploratory only. No threshold, new test or change to earlier results.

## Results
