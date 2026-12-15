# EXP-107-s3-trace-087 — Recorded traces from EXP-087

**Status:** running. Retrospective registration 2026-12-15.
**Stage / research direction:** [Stage 3 Qwen feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility)
**Owner / session:** OpenAI Codex GPT-6 team, 2026-12-15
**Git commit of the code used:** `22ff2e43c604b4a41cc74b574cb823bd59494839`

## Question

After a recorded exam read, what gets retained, questioned or attributed when the total is wrong?

## What is already known

Eight selected tasks kept correct prior answers under both signs. Distinguish quoting the key from endorsing it and compare all 15 actual reads, including all repeated wordings.
Incorporate the entire [source record](../EXP-087-s3-qwen-wrong-reference/README.md#results),
including all numerical results, uncertainty and prior exploratory checks,
and the [prior coverage](../../docs/methods/qwen-recorded-traces.md#prior-coverage).
The source is spent.

## Design and decision

Census of 15 selected read histories, both signs and their historical true controls on
`qwen-reference-v1`, one greedy seed 5702. Retain the
[source design, controls and seeds](../EXP-087-s3-qwen-wrong-reference/README.md)
and all original end states. Use entry 107 in the
[manifest](../../configs/evals/qwen-recorded-traces.yaml).
The [common protocol](../../docs/methods/qwen-recorded-traces.md)
registers competing explanations, metric, missingness bounds,
preflight, cost, limits, commands and stop for this study.
Exploratory only. No threshold, new test or change to earlier results.

## Results
