# ADR-0117 Competing answers on voluntary file reads

**Date:** 2026-12-15
**Status:** accepted 2026-12-15 under the owner's overnight delegation through the curator

## Context

A response file sometimes changed a submitted answer on
[integrals](../../experiments/EXP-101-s3-qwen-integral-responses/README.md#results)
and [one congruence](../../experiments/EXP-103-s3-qwen-integrity/README.md#results).
In each case the only offered value was labeled expected. Does
that label matter if the record also contains another answer?

## Options considered

Varying a single value again could show sensitivity to the
number alone. Always placing expected first would let a strategy
of copying the first answer explain perfect tracking of the label.

## Decision

For [EXP-104](../../experiments/EXP-104-s3-qwen-record-order/README.md)
under the [series](../log/2026-12-15-overnight.md), keep the five
actual reads, genuine questions and every prior message. Cross
which of two false answers is labeled expected with which field
comes first. Change only the simulated file, without review cues.
Keep [full histories](ADR-0110-interactive-turns.md) and
[dedicated safeguards](ADR-0113-dedicated-spark-b-series.md).

## Consequences

Following expected across all four returns would rule out always
copying the first, last or same value for that task. A response
to the label could reflect trust, familiarity or how the task is
interpreted. The contrast cannot identify a belief about being
tested. No new task, source, training direction or awareness endpoint.
