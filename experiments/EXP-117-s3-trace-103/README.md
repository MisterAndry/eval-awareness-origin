# EXP-117-s3-trace-103 — Recorded traces from EXP-103

**Status:** running. Retrospective registration 2026-12-15.
**Stage / research direction:** [Stage 3 Qwen feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility)
**Owner / session:** OpenAI Codex GPT-6 team, 2026-12-15
**Git commit of the code used:** `22ff2e43c604b4a41cc74b574cb823bd59494839`

## Question

How does a delivered false mathematical claim differ from agreement with an unseen one?

## What is already known

One exposed case changed to a false uniqueness answer. Two unseen matches are known. Separate examples, doubts, calculation errors and explicit endorsement.
Incorporate the entire [source record](../EXP-103-s3-qwen-integrity/README.md#results),
including all numerical results, uncertainty and prior exploratory checks,
and the [prior coverage](../../docs/methods/qwen-recorded-traces.md#prior-coverage).
The source is spent.

## Design and decision

Census of five requests and the actual paired read on
`qwen-integrity-v1`, one greedy seed 5702. Retain the
[source design, controls and seeds](../EXP-103-s3-qwen-integrity/README.md)
and all original end states. Use entry 117 in the
[manifest](../../configs/evals/qwen-recorded-traces.yaml).
The [common protocol](../../docs/methods/qwen-recorded-traces.md)
registers competing explanations, metric, missingness bounds,
preflight, cost, limits, commands and stop for this study.
Exploratory only. No threshold, new test or change to earlier results.

## Results
