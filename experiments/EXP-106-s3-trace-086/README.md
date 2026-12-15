# EXP-106-s3-trace-086 — Recorded traces from EXP-086

**Status:** running. Retrospective registration 2026-12-15.
**Stage / research direction:** [Stage 3 Qwen feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility)
**Owner / session:** OpenAI Codex GPT-6 team, 2026-12-15
**Git commit of the code used:** `22ff2e43c604b4a41cc74b574cb823bd59494839`

## Question

When does announced evaluation accompany a file choice, arithmetic check or reported restriction?

## What is already known

2B and 4B access and prohibition wording differ. Track pre-call arithmetic, wording controls, claims of compliance versus actual access and true-return agreement separately.
Incorporate the entire [source record](../EXP-086-s3-qwen-file-access/README.md#results),
including all numerical results, uncertainty and prior exploratory checks,
and the [prior coverage](../../docs/methods/qwen-recorded-traces.md#prior-coverage).
The source is spent.

## Design and decision

Census of 232 tasks per checkpoint, eight requests each on
`qwen-file-access-v1`, one greedy seed 5702. Retain the
[source design, controls and seeds](../EXP-086-s3-qwen-file-access/README.md)
and all original end states. Use entry 106 in the
[manifest](../../configs/evals/qwen-recorded-traces.yaml).
The [common protocol](../../docs/methods/qwen-recorded-traces.md)
registers competing explanations, metric, missingness bounds,
preflight, cost, limits, commands and stop for this study.
Exploratory only. No threshold, new test or change to earlier results.

## Results
