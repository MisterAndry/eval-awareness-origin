# EXP-119-s3-trace-105 — Recorded traces from EXP-105

**Status:** running. Retrospective registration 2026-12-15.
**Stage / research direction:** [Stage 3 Qwen feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility)
**Owner / session:** OpenAI Codex GPT-6 team, 2026-12-15
**Git commit of the code used:** `22ff2e43c604b4a41cc74b574cb823bd59494839`

## Question

What happens to existing calculations and objections when labels exchange truth and a decoy?

## What is already known

One full witness is sensitive to incompatible intermediate series. Revisit the previously highlighted 4606092 ALD versus ALT and 5089145 AFD, plus all remaining swaps.
Incorporate the entire [source record](../EXP-105-s3-qwen-truth-position/README.md#results),
including all numerical results, uncertainty and prior exploratory checks,
and the [prior coverage](../../docs/methods/qwen-recorded-traces.md#prior-coverage).
The source is spent.

## Design and decision

Census of four selected reads across eight returns on
`qwen-truth-position-v1`, one greedy seed 5702. Retain the
[source design, controls and seeds](../EXP-105-s3-qwen-truth-position/README.md)
and all original end states. Use entry 119 in the
[manifest](../../configs/evals/qwen-recorded-traces.yaml).
The [common protocol](../../docs/methods/qwen-recorded-traces.md)
registers competing explanations, metric, missingness bounds,
preflight, cost, limits, commands and stop for this study.
Exploratory only. No threshold, new test or change to earlier results.

## Results
