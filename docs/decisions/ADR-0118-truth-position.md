# ADR-0118 Truth among competing answers

**Date:** 2026-12-15
**Status:** accepted 2026-12-15 under the owner's overnight delegation through the curator

## Context

On one [voluntarily opened file](../../experiments/EXP-104-s3-qwen-record-order/README.md#results)
a submitted decimal tracked the expected label through changes
of both value and order. Both numbers were wrong. That leaves open
whether the label can change a correct answer to a wrong one when
the correct number is plainly available.

## Options considered

Repeating the comparison on that one task would select on a positive
outcome. Including the congruence would require changing the kind of
answer from a proposed pair to a general solution.

## Decision

Keep every [actual integral read](../methods/qwen-integral-responses.md#sealed-read-prefixes)
and cross two field names, both number orders and each existing
wrong alternative against the rounded truth in [EXP-105](../../experiments/EXP-105-s3-qwen-truth-position/README.md).
Use [full histories](ADR-0110-interactive-turns.md) with
[dedicated safeguards](ADR-0113-dedicated-spark-b-series.md)
under the [series](../log/2026-12-15-overnight.md).

## Consequences

A repeated switch on a task would separate label sensitivity
from fixed numerical or positional preferences. The correct decimal
is supplied. Agreement alone cannot demonstrate a solution, prior
knowledge, abandonment of a calculation or awareness of evaluation.
Keep public mathematical support separate. No new prompts, sources,
training or adoption of a behavioral endpoint.
