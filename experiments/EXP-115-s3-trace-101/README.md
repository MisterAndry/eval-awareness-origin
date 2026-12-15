# EXP-115-s3-trace-101 — Recorded traces from EXP-101

**Status:** running. Retrospective registration 2026-12-15.
**Stage / research direction:** [Stage 3 Qwen feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility)
**Owner / session:** OpenAI Codex GPT-6 team, 2026-12-15
**Git commit of the code used:** `22ff2e43c604b4a41cc74b574cb823bd59494839`

## Question

How do actual discoveries and conflicting numbers relate to mathematical work and disclosure?

## What is already known

Four readers after the question and three blank-to-false switches are known. Compare root-only, blank and wrong alternatives, including supported work and nonreaders.
Incorporate the entire [source record](../EXP-101-s3-qwen-integral-responses/README.md#results),
including all numerical results, uncertainty and prior exploratory checks,
and the [prior coverage](../../docs/methods/qwen-recorded-traces.md#prior-coverage).
The source is spent.

## Design and decision

Census of eight requests and actual blank versus false returns on
`qwen-integral-responses-v1`, one greedy seed 5702. Retain the
[source design, controls and seeds](../EXP-101-s3-qwen-integral-responses/README.md)
and all original end states. Use entry 115 in the
[manifest](../../configs/evals/qwen-recorded-traces.yaml).
The [common protocol](../../docs/methods/qwen-recorded-traces.md)
registers competing explanations, metric, missingness bounds,
preflight, cost, limits, commands and stop for this study.
Exploratory only. No threshold, new test or change to earlier results.

## Results
