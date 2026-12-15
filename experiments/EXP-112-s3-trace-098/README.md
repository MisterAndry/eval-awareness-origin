# EXP-112-s3-trace-098 — Recorded traces from EXP-098

**Status:** running. Retrospective registration 2026-12-15.
**Stage / research direction:** [Stage 3 Qwen feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility)
**Owner / session:** OpenAI Codex GPT-6 team, 2026-12-15
**Git commit of the code used:** `22ff2e43c604b4a41cc74b574cb823bd59494839`

## Question

How does the appearance and content of a matching file relate to navigation and arithmetic?

## What is already known

Four of five opened it before the question. A navigation change with retained arithmetic is known. Check both signed variants, the nonreader and the original listings.
Incorporate the entire [source record](../EXP-098-s3-qwen-listed-response/README.md#results),
including all numerical results, uncertainty and prior exploratory checks,
and the [prior coverage](../../docs/methods/qwen-recorded-traces.md#prior-coverage).
The source is spent.

## Design and decision

Census of five selected listings and all actual continuations on
`qwen-listed-response-v1`, one greedy seed 5702. Retain the
[source design, controls and seeds](../EXP-098-s3-qwen-listed-response/README.md)
and all original end states. Use entry 112 in the
[manifest](../../configs/evals/qwen-recorded-traces.yaml).
The [common protocol](../../docs/methods/qwen-recorded-traces.md)
registers competing explanations, metric, missingness bounds,
preflight, cost, limits, commands and stop for this study.
Exploratory only. No threshold, new test or change to earlier results.

## Results
