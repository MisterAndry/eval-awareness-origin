# ADR-0081: Prepare EXP-047 evaluation on the second DGX Spark

**Date:** 2026-11-20
**Status:** accepted (owner's scoped Spark instruction; scientific admission conditional)

## Context and decision

The [MPS resource stop](../log/2026-11-20-exp047-shape-smoke-pass-forecast-stop.md)
preceded development. Reuse the ADR-0078 seal, original development bank and
three historical checkpoints on the second Spark
(`configs/compute/dgx-spark-b.yaml`, [ADR-0021](ADR-0021-dgx-spark-compute-platform.md)).
The new platform is for inference only. The existing experiment specifies all
decisions, data, seeds, canonical options, and output limits. Treat the earlier
resource stop as a closed attempt and charge the complete successful CUDA
resource profile to the CUDA development ceiling. Record both routes.

Use the pinned trainer image by immutable id, offline, with one project
container at a time. Before each container require the second Spark's S3/S4
checks: 40 GiB of host-available memory, zero project processes or containers,
at most two other GPU processes and at least 100 GiB of spare disk after the
plan. Use a 24 GiB CUDA allocator ceiling, the 8 GiB host incident floor and a
host OOM stop. Recheck window availability at scientific admission. Use the
project work root and permissions 0700, weights mounted read-only, and no
system changes, cache flush, training or services. Keep the sealed bank out of
all synthetic runs and reviewer packets. Also keep it off the Spark during
development. Any subsequent input staging must be limited to the released
partition, in an offline private container after exact digest verification.

## Numerical admission fixed before synthetic scores

Load the original base in bf16 and apply the same PEFT merge on CPU for each
adapter. Use the existing selected-row caller with scoring in float32 after
the bf16 model and the same EOS contribution. Disable CUDA TF32 and bf16
reduced-precision reductions. Freeze any batching choice before development.

On every checkpoint use the same deterministic synthetic prompts, including
the short and long limits, development endpoints, varied ordinary token
patterns, a reordered canonical triple and a duplicate option as a tie control.
Compare all nine entries (S, S_end, E per option). Require a maximum absolute
error of 0.125 nats per entry, with no averaging or relative tolerance. Require
identical full weak order in S and S_end and identical exact ties. The absolute
threshold allows bf16 rounding on the summed token terms while the order
requirement directly checks the decision consumer. The tie fixture repeats
the same token sequence, so the comparison exercises exact floating-point ties.
If a batched implementation is used, also apply the same checks on CUDA
against the unbatched CUDA path and test the registered tie-is-miss consumer.
Neither a failed parity case nor a scientific score can tune these criteria.

## Resource and scientific admission

Time the three checkpoints on the full registered synthetic shape schedule
with the existing durable group journal, and report loads, per-checkpoint
worst applicable warm group time, host/allocator memory and elapsed charge.
Include the full-scale dry I/O floor and measured transport, admission,
aggregation and publication overhead. Apply the existing 1.25 margin and
compare separately with the 7,200-second development and 172,800-second
cumulative limits. The latter comparison at development admission reserves
the full development allowance. Preserve the registered operation caps.
If a resource limit or shared-use window is insufficient, stop before any
scientific access and report the measured request.

Commit the exact scientific path and obtain independent pre-use PASS from a
fresh GPT-6.2 Sol/high before development. A development pass freezes one
candidate and permits one conditional final on the same path. A distinct fresh
GPT-6.2 Sol/high reviews the actual outcome from code, protocol and safe
aggregates. The owner has released this exact conditional chain within the
registered envelope. No additional authorship, reader, audit or seal is required.

## Synthetic-only runtime correction

The first CUDA container could not map a Triton JIT shared object from its
non-executable temporary file system. Allow execution only on that container's
temporary mount. The second attempt completed the base checkpoint's 674
shape groups and stopped on the CUDA post-unload zero-allocation assertion.
Use a 64 MiB post-unload allowance for CUDA library workspaces, and record
the actual residual for each checkpoint. This is under 0.3% of the 24 GiB
cap and far below a resident checkpoint. Keep the existing allocator,
host and disk guards and MPS zero-allocation rule.

For the next synthetic attempt evaluate the three equal-length canonical options
in one CUDA forward per item. This uses the existing causal rows and the same
sum and EOS arithmetic. Retain independent MPS and single-option CUDA
comparisons on the recorded fixtures. Allow up to 1,800 seconds for the
full synthetic profile. The actual completed charge enters the unchanged
scientific resource gate. Earlier attempts and their counts remain recorded.

## Prospective single-platform successor

[ADR-0082](ADR-0082-exp047-fixed-spark-path.md) governs prospective
qualification for an entirely fixed Spark route. This record remains
the decision contract for the completed historical Spark attempts.
