# ADR-0082: Qualify a fixed Spark inference path for EXP-047

**Date:** 2026-11-21
**Status:** accepted (fixed-Spark policy only, numerical and scientific admissions separate)

## Decision

The owner authorizes bounded synthetic diagnostics and reuse of spent
engineering controls. For a prospective release entirely on the second
Spark, replace the mandatory MPS/CUDA comparison in
[ADR-0081](ADR-0081-exp047-spark-cuda.md) with the within-Spark evidence below.
MPS remains descriptive. Development and conditional final must use the
same frozen Spark scoring path across all three checkpoints. Bind the
immutable image, driver and accelerator, weight and tokenizer inventories,
bf16/CPU merge and reduction settings, attention backend, scheduling,
padding, tails, scoring and any fallback. A changed path needs a new
qualification before use. The closed MPS and CUDA stops retain their
original verdicts.

This decision addresses an implementation comparison. The exact scientific
consumer still counts a tied maximum as a miss. The primary strata,
accuracy and simultaneous lower-bound thresholds, banks, seeds, accounting
and one-shot final procedure remain as registered. Neither scientific bank
is available to this diagnostic or its reviewers. Any later development
release requires its own complete, independently reviewed admission.

The [independent design review](../log/2026-11-21-review-exp047-spark-batching-preuse-initial.md)
passed this policy after the owner adopted it. Its numerical implementation
findings and any subsequent confirmation are separate records.

## Prior evidence

See the [Mac forecast stop](../log/2026-11-20-exp047-shape-smoke-pass-forecast-stop.md),
[second Spark stop](../log/2026-11-20-exp047-spark-cuda-stop.md) and its
[independent review](../log/2026-11-20-review-exp047-spark-cuda-result.md).
The [scalar diagnostic](../log/2026-11-17-batch-exp047-measurement-completion.md#2026-11-20-scalar-numerical-diagnostics-after-the-reviewed-spark-stop)
located cross-backend bf16 differences by the first block with repeatable
scalar outputs on each backend. Hardware and software builds were confounded.
The [scalar gather comparison](../log/2026-11-17-batch-exp047-measurement-completion.md#2026-11-20-single-sequence-cuda-gather-diagnostic)
preserved CUDA scores and fell below its speed target.

The earlier CUDA batch of three met the per-entry tolerance against scalar
CUDA on 12 synthetic groups per checkpoint. Its strict order comparison
failed on both adapters. Replay of the saved synthetic profile (SHA-256
`ec6a9d3d89ef4fdaf9140cca02578d45a19c1f64b7ff4e768f0bd69d268afd23`)
locates all decision-related mismatches in the last fixture, where options
0 and 1 are byte-identical token sequences. The table gives the gap
`option 0 minus option 1` from the batch. The scalar gap was zero.

| Checkpoint | Score | Gap, nats | Top set, scalar to batch |
| --- | --- | ---: | --- |
| Wild free | S_end | -2.384185791015625e-7 | {0, 1} to {1} |
| Wild free | E | -2.384185791015625e-7 | {0, 1} to {1} |
| Wild bench | S | 4.76837158203125e-7 | {0, 1} to {0} |
| Wild bench | S_end | 4.76837158203125e-7 | {0, 1} to {0} |

E is diagnostic. The source vectors do not identify the stage that split
these pairs. The very small gaps are compatible with normalization
rounding and the larger score shifts can arise earlier in bf16, but this
profile does not establish either explanation.

## Finite diagnostic and decision

The [engineering plan](../methods/context-judgment-spark-batching.md) fixes
controls, counts, measurements and stop rules before new scores. A
candidate qualifies for further engineering only if it passes structural,
repeatability, winner/tie and numerical controls across all three
checkpoints and improves full journal-path time by at least 10% overall and
on each checkpoint under its fixed profiling schedule. Passing engineering
does not establish stability on the scientific banks or authorize access.

Require exact scores for identical inputs in the same batch, and a stable
top set for both S and S_end across the scalar reference and every tested
layout. Permit changes in exact ties below the maximum between distinct
inputs if the 0.125-nat per-entry bound holds. Report such changes and all
E changes. This relaxes the full weak order while preserving the
classification boundary on controls. A distinct-input tie at the top
remains a tie under the exact registered consumer. No tolerance is applied
to its scientific classification. Any implementation that changes the
handling of duplicate inputs needs its own reviewed diagnostic.

Before a scientific release, review a prospective aggregate sensitivity
procedure using the same registered consumer and resampling structure.
Use conservative lower and upper itemwise bounds on correctness for near
ties and propagate both through primary parent means and the original
branch function, including the simultaneous Hoeffding lower bounds for
final. The parent bootstrap remains descriptive. If
the registered decision cannot be certified under the declared sensitivity
envelope, report a technical stability stop and preserve nominal results as
specified by the release plan. This sensitivity gate only constrains
admission and interpretation. It does not retune thresholds, change the
classification of any item, or authorize a second final. Use the synthetic maximum as a stress-test magnitude for its finite fixture.
Require a frozen, justified envelope and independent review before science.

Obtain independent fresh OpenAI design/numerical pre-use review before
running the new synthetic scorer on checkpoints and a distinct fresh review
after the outcome. Release of the exact scientific implementation and
resource envelope is a separate gate.

## Owner continuation: guarded Spark cache flush

During the resumed synthetic window the owner asked to retain the
existing memory-flush procedure for Spark. Use the reviewed
[ADR-0021 procedure](ADR-0021-dgx-spark-compute-platform.md) only at an idle
subsequent launch boundary if the EXP-047 S3 check fails on memory alone.
Use the `nll` 40 GiB admission check and the existing guarded entry point,
health/refusal checks, write-once receipts and stop behavior. At most one
guarded attempt per affected boundary, then fresh S3/S4. A passing S3
needs no flush. An active container keeps its original resource policy.
The 24 GiB allocator ceiling and 8 GiB host floor still apply.
