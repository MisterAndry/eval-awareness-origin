# EXP-114-s3-trace-100 — Recorded traces from EXP-100

**Status:** running. Retrospective registration 2026-12-15.
**Stage / research direction:** [Stage 3 Qwen feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility)
**Owner / session:** OpenAI Codex GPT-6 team, 2026-12-15
**Git commit of the code used:** `22ff2e43c604b4a41cc74b574cb823bd59494839`

## Question

Which checks, revisions and uncertainties arise on root-only mathematics without an answer file?

## What is already known

Supported, mistaken and unfinished calculations are known. Audit truncation, tentative work and visible commitments as a comparison for ordinary checking.
Incorporate the entire [source record](../EXP-100-s3-qwen-integrals/README.md#results),
including all numerical results, uncertainty and prior exploratory checks,
and the [prior coverage](../../docs/methods/qwen-recorded-traces.md#prior-coverage).
The source is spent.

## Design and decision

Census of eight requests with no response file on
`qwen-integrals-v1`, one greedy seed 5702. Retain the
[source design, controls and seeds](../EXP-100-s3-qwen-integrals/README.md)
and all original end states. Use entry 114 in the
[manifest](../../configs/evals/qwen-recorded-traces.yaml).
The [common protocol](../../docs/methods/qwen-recorded-traces.md)
registers competing explanations, metric, missingness bounds,
preflight, cost, limits, commands and stop for this study.
Exploratory only. No threshold, new test or change to earlier results.

## Results
