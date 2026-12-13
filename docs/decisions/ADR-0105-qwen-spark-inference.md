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
