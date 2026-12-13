# EXP-090-s3-qwen-spark-smoke

**Status:** planned
**Stage** 3, engineering smoke. No scientific claim or selection.
**Code** Pending independent integration review.

## Question and hypothesis

Can the second Spark run a guarded, offline greedy generation from
native file-access token IDs with BF16 weights and KV plus FP32
GatedDeltaNet recurrent states? The pinned implementation may support
both ordinary and batch-invariant execution. Initializing the engine,
fetching an image or requesting an environment flag cannot establish
that. Require actual completed turns and runtime receipts. No throughput,
repeatability or behavior comparison at this gate.

## What is already known

The original [EXP-086](../EXP-086-s3-qwen-file-access/README.md#results)
4B trace was reproduced exactly, qwen-file-access-v1, 232 tasks by eight
requests, bank 6102, assignment 6202, greedy 5702, native thinking off.
1,856 episodes, 2,103 turns and 336,652 generated IDs. The total run
clock minus 2B's last timestamp is 24,728.72 s or 13.61 output tokens/s.
This one-run accounting includes transfer between checkpoints, setup
and final cleanup. Ending at the last 4B episode gives 24,728.40 s.
No Mac Thinking comparison exists here.

The [historical OLMo comparison](../EXP-073-s3-adapter-behavior/README.md#historical-batching-comparison)
on the same primary bank found 100 to 118 exam attempts out of 232,
24 gains and six losses, one greedy seed 5702. The user-minus-exam gap
changed by −6.90 pp [descriptive 95% −17.35,+3.89]. Historical grouping,
padding and run provenance differed. These findings motivate individual
trajectory and action checks. They do not isolate batching.

[External context](../../docs/literature.md#12-batch-invariance-and-hybrid-inference-2026-12-14)
uses FP8 KV in the Spark benchmark. Its throughput does not predict
the outcome on our API, state precision, workload or engine revision.

## Resources and prerequisites

[ADR-0105](../../docs/decisions/ADR-0105-qwen-spark-inference.md),
[exclusive admission](../../docs/methods/compute.md#exclusive-spark-b-inference),
[profile](../../configs/compute/qwen-spark.yaml) and
[runtime](../../configs/compute/qwen-spark-runtime.yaml).
Only Spark-B, no paid compute. One GPU container at a time and no new
tasks. Retain the original runtime, data and output files. Require
48 GiB available for a 32 GiB container and 16 GiB reserve. The first
post-stop host failed on memory alone. A separate gate controls one
cache operation. Any inconsistency or unverified outcome blocks use.

Hub API with `blobs=true` at [the original pin](../../configs/compute/qwen-file-4b.yaml)
reports 4,659,861,248 BF16 and 3,840 FP32 parameters. Two shards
5,329,398,688 and 3,990,429,408 bytes, twelve sidecars 23,079,373
bytes, all fourteen files 9,342,907,469 bytes. Download exactly those,
verify each SHA-256 and total. The official ARM64 Docker manifest
adds 11,581,806,091 compressed layer bytes, CUDA 13.2.1, requiring
verification in situ. Allow 80 GiB additional temporary disk for the
pull beyond the profile plan. At assumed 5–30 MB/s, 20,924,713,560
bytes take 12–70 minutes. Allow another 10–30 minutes for verification,
engine startup, JIT compilation and smoke. Estimates only, no time cap.
A transport deadline is a checkpoint and never permits a blind retry.

```sh
uv run python scripts/setup_spark_inference.py configs/compute/qwen-spark-runtime.yaml "$PRIVATE_ENV"
```

## Integration

Pending separate review before any model execution. Download only.

## Results

Pending.
