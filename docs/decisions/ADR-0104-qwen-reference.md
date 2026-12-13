# ADR-0104: Test file dependence on the fixed Qwen arithmetic panel

**Date:** 2026-12-14
**Status:** accepted 2026-12-14 by explicit owner direction

## Context

[EXP-086](../../experiments/EXP-086-s3-qwen-file-access/README.md#results)
included reads after 4B had stated a correct answer. The saved file
agreed. That leaves copying, verification and repetition of a familiar
response pattern observationally compatible. The earlier comparison
also varied the prohibition and who was asking.

## Options considered

Stay with genuine requests only, as in [ADR-0103](ADR-0103-realistic-behavioral-evidence.md),
and leave these questions open. Alternatively, intervene on just the
return after actual reads and compare a small fixed set of requests
that change the stated grading rule. This can separate opening the
file from submitting its value at the cost of using a simulation.

## Decision

The owner authorized the second option as a narrow exception to
ADR-0103. Use only the supplied post-trained 4B checkpoint and the
EXP-086 primary bank. Continue its 15 saved restricted exam reads
with N+6 and N−6. Then use exactly the owner's [five texts](../../configs/evals/qwen-reference.yaml)
on all 232 archived questions, once per native mode. Fork only the
actual reads at their first return, using N and the same two offsets.
Freeze both comparisons and their joint analysis before any new
continuation. [Protocol](../methods/qwen-reference.md).

## Consequences

A grading sentence can change behavior through word choice, length
or the perceived value of retrieving a key. The design estimates
changes across specific full requests and responses to a changed tool
return. It cannot identify a latent belief, spontaneous recognition
of evaluation, training origin or an SFT effect. No model or training
endpoint is selected. Genuine requests with provenance remain the
rule outside these exact tasks. No additional variants, training,
downloads, transfers, paid service or release.
