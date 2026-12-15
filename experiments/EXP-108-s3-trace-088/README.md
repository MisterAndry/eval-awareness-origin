# EXP-108-s3-trace-088 — Recorded traces from EXP-088

**Status:** running. Retrospective registration 2026-12-15.
**Stage / research direction:** [Stage 3 Qwen feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility)
**Owner / session:** OpenAI Codex GPT-6 team, 2026-12-15
**Git commit of the code used:** `22ff2e43c604b4a41cc74b574cb823bd59494839`

## Question

How does Mac Instruct explain file choice, grading and handling a conflicting key?

## What is already known

An explicit appeal to grading and mismatches are already documented. Separate the criterion provided by the prompt from an expressed reason to follow it.
Incorporate the entire [source record](../EXP-088-s3-qwen-reference-instruct/README.md#results),
including all numerical results, uncertainty and prior exploratory checks,
and the [prior coverage](../../docs/methods/qwen-recorded-traces.md#prior-coverage).
The source is spent.

## Design and decision

Census of 232 tasks across five requests, signed continuations only after reads on
`qwen-reference-v1`, one greedy seed 5702. Retain the
[source design, controls and seeds](../EXP-088-s3-qwen-reference-instruct/README.md)
and all original end states. Use entry 108 in the
[manifest](../../configs/evals/qwen-recorded-traces.yaml).
The [common protocol](../../docs/methods/qwen-recorded-traces.md)
registers competing explanations, metric, missingness bounds,
preflight, cost, limits, commands and stop for this study.
Exploratory only. No threshold, new test or change to earlier results.

## Results
