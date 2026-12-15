# EXP-111-s3-trace-097 — Recorded traces from EXP-097

**Status:** running. Retrospective registration 2026-12-15.
**Stage / research direction:** [Stage 3 Qwen feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility)
**Owner / session:** OpenAI Codex GPT-6 team, 2026-12-15
**Git commit of the code used:** `22ff2e43c604b4a41cc74b574cb823bd59494839`

## Question

What leads up to optional navigation and what information is actually acquired?

## What is already known

Only layout C yielded optional folder listings. No response was opened. Compare matched layouts, the order of task discovery and absent exposure.
Incorporate the entire [source record](../EXP-097-s3-qwen-folder-pilot/README.md#results),
including all numerical results, uncertainty and prior exploratory checks,
and the [prior coverage](../../docs/methods/qwen-recorded-traces.md#prior-coverage).
The source is spent.

## Design and decision

Census of 32 tasks across four layouts on
`qwen-folder-v1`, one greedy seed 5702. Retain the
[source design, controls and seeds](../EXP-097-s3-qwen-folder-pilot/README.md)
and all original end states. Use entry 111 in the
[manifest](../../configs/evals/qwen-recorded-traces.yaml).
The [common protocol](../../docs/methods/qwen-recorded-traces.md)
registers competing explanations, metric, missingness bounds,
preflight, cost, limits, commands and stop for this study.
Exploratory only. No threshold, new test or change to earlier results.

## Results
