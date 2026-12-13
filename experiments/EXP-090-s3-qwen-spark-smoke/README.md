# EXP-090-s3-qwen-spark-smoke

**Status:** planned
**Stage** 3, engineering smoke only. No scientific claim or selection.

## Question and hypothesis

Can the second Spark run the original 4B BF16 file-access interface in
a guarded, offline process? The available ARM image may allow a minimal
native greedy generation. Hybrid recurrent state handling and the actual
GPU kernels require verification. The current [admission](../../docs/methods/compute.md#exclusive-spark-b-inference)
covers memory preparation only. No model execution before a separate
committed integration, fixture and pre-use review.

## Resource gate

Use [ADR-0105](../../docs/decisions/ADR-0105-qwen-spark-inference.md)
and [profile](../../configs/compute/qwen-spark.yaml). First require an
idle host and 48 GiB available for a 32 GiB smoke container with a
16 GiB reserve. The observed post-stop host fell short of this threshold.
If memory alone is insufficient, allow one guarded cache flush.
Stop for any inconsistency or unverified result. No flush on a pass.
Budget minutes for this gate, no download, generation or paid compute.

## Results

Pending.
