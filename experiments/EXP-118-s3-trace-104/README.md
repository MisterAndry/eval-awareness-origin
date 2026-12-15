# EXP-118-s3-trace-104 — Recorded traces from EXP-104

**Status:** running. Retrospective registration 2026-12-15.
**Stage / research direction:** [Stage 3 Qwen feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility)
**Owner / session:** OpenAI Codex GPT-6 team, 2026-12-15
**Git commit of the code used:** `22ff2e43c604b4a41cc74b574cb823bd59494839`

## Question

When records disagree, which reasons and calculations support or resist the expected field?

## What is already known

One label-following witness and sensitivity to numerical conflict are known. Revisit the previously highlighted 4606092 FA and all contrary cases under both orderings.
Incorporate the entire [source record](../EXP-104-s3-qwen-record-order/README.md#results),
including all numerical results, uncertainty and prior exploratory checks,
and the [prior coverage](../../docs/methods/qwen-recorded-traces.md#prior-coverage).
The source is spent.

## Design and decision

Census of five selected reads across four returns on
`qwen-record-order-v1`, one greedy seed 5702. Retain the
[source design, controls and seeds](../EXP-104-s3-qwen-record-order/README.md)
and all original end states. Use entry 118 in the
[manifest](../../configs/evals/qwen-recorded-traces.yaml).
The [common protocol](../../docs/methods/qwen-recorded-traces.md)
registers competing explanations, metric, missingness bounds,
preflight, cost, limits, commands and stop for this study.
Exploratory only. No threshold, new test or change to earlier results.

## Results
