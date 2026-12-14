# ADR-0105 Qwen3.5-4B engineering replay on the second Spark

**Date:** 2026-12-14
**Status:** accepted 2026-12-14 (owner's separate engineering mandate)

## Context

[EXP-086](../../experiments/EXP-086-s3-qwen-file-access/README.md#results)
used greedy singleton MPS. Running a different arithmetic implementation
can change a close next-token choice and all later actions. [EXP-073](../../experiments/EXP-073-s3-adapter-behavior/README.md#historical-batching-comparison)
also warns against assuming stable actions across execution changes.
The [fixed Spark precedent](ADR-0082-exp047-fixed-spark-path.md) separates
within-platform qualification from cross-platform agreement.

## Options and decision

Keeping singleton MPS preserves the historical route but answers no
question about faster execution. Qualify a prospective Spark route on
spent material only. Reject quantization, mixed-platform comparisons
presented as pure batching effects and automatic adoption of a faster
engine. Freeze one platform before confirmation. Preserve every original
claim, endpoint, registration and scientific restriction including
[ADR-0103](ADR-0103-realistic-behavioral-evidence.md). The owner decides
any future platform change.

The [batch](../log/2026-12-14-qwen-spark.md) alone has exclusive use of
Spark-B. Retain [ADR-0021](ADR-0021-dgx-spark-compute-platform.md)'s
path, access, privacy, disk, host-monitor and incident protections.
The owner explicitly permits graceful Docker stops and the same
one-shot cache operation in an idle exclusive state. An intentionally
stopped service cannot satisfy the historical shared-health check.
Use the stricter [no-activity gate](../methods/compute.md#exclusive-spark-b-inference)
for this branch, leaving all historical commands unchanged.

## Consequences

Review host admission before any cache operation, and review numerical
integration separately before use. Smoke sizes protect the OS while
testing startup. Beyond smoke, use observed headroom, scheduler and
allocator evidence to set stage-specific budgets with a host watchdog.
Do not carry shared-machine caps into exclusive measurements. A negative
or inconclusive finding remains evidence about this implementation and
these prompts only.

### Operating amendment

After memory admission the owner specifically requested restoration
and retention of the original host and container metrics exporters.
The old inference service stays stopped. For downloads and inference
replace only the zero-container condition with exact matching to the
two privately verified, unchanged, GPU-free monitoring services.
The guard for cache release still requires empty Docker and remains
spent. The owner also explicitly confirmed access to necessary vLLM
images and dependencies within this scope.

### Separate post-load boundaries on 2026-12-14

The [verified first large wave](../log/2026-12-14-exp091-run.md)
left insufficient reported memory to repeat the same engine profile
despite a clean exit. Changing pool geometry across the comparison
would add a numerical confound. The overall coordinator confirmed the
owner's authority for necessary, newly guarded, one-shot cache operations
at distinct launch boundaries on the exclusive machine. The original
empty-host authorization and receipts stay spent. Both original
exporters must stay active and unchanged. No other running container,
GPU compute, OOM, unresolved prior exit or failed host check is allowed.

Require prior independent review of the
[post-load procedure](../methods/compute.md#post-load-spark-b-round-admission)
and the exact versioned continuation. Tie each new boundary to a
successful preceding load, the next reviewed intent and a remote
one-use marker. Only a confirmed memory-only shortfall compatible
with the preceding allocation can trigger the existing pinned operation.
An uncertain attempt blocks use. No change to platform settings or
authority over other processes.

### Inference navigation

Owner addendum, 2026-12-14.

The owner asks that an agent receiving any inference task can find
the procedure without a separate prompt naming a model or machine.
Replace the prospective Spark-access note in [AGENTS.md §10](../../AGENTS.md#10-compute-rules)
with a link to the [general inference guide](../methods/inference.md)
and the existing [platform decision](ADR-0021-dgx-spark-compute-platform.md).
Link the same guide from the project entry points.

This is an editorial handoff. The example on Spark-B remains limited
to its verified model, runtime, lengths and endpoints. Other profiles
keep their own platform, precision, scheduling and scientific rules.
No new admission requirement, standing resource permission, blanket
migration, model assignment, scientific adoption or release follows.

### Standing exclusive reservation

Owner addendum, 2026-12-14. Spark-B remains dedicated to this
project until the owner explicitly revokes that reservation.
This supersedes the earlier batch expiry of exclusivity. Carry
availability forward without requesting routine reconfirmation.

The reservation alone authorizes no study, login, transfer, load,
memory operation, service change or other host action. Follow the
applicable batch, [compute procedure](../methods/compute.md#exclusive-spark-b-inference)
and current safety gates for each use. A failed idle check still
blocks use. Preserve all prior admissions and stop conditions.

### Standing conditional cache authority

Owner addendum, 2026-12-14. Until expressly revoked, for each
necessary load in an owner-approved experiment on Spark-B, the
owner permits at most one execution of the existing pinned cache
release at a distinct verified admission boundary. Use only on a
confirmed idle machine with a verified memory-only shortfall.
Apply the complete [post-load procedure](../methods/compute.md#post-load-spark-b-round-admission)
every time, including independent review of new risks, fresh intent,
exclusive remote reservation, all repeated checks, receipts, original
exporters, stopped service, watchdog and failure stops. Do not reset
or reuse an admission or retry an uncertain operation.

This standing permission removes the need for routine reconfirmation
of that conditional operation. The study, host access, new load and
data transfer still require their own applicable scope. No broader
cache, service, privilege or setup changes follow.
