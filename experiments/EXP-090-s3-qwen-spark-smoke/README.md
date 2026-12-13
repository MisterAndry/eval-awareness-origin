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

## Cache pre-flight

[Preparation](preparation.json) uses the original architecture. At
tensor parallelism one, eight full layers each keep two tensors of four
heads by 256 BF16 entries per token. Together that is 32 KiB/token.
For 24 linear layers, each request needs 24 × 32 × 128 × 128 FP32
values (48 MiB) plus three BF16 convolution steps over 8,192 channels
per layer (1.125 MiB). Logical cache in GiB, one active history per
sequence, no prefix checkpoints or speculative buffers.

| Sequences | 1,024 | 5,120 | 18,432 tokens |
|---:|---:|---:|---:|
| 16 | 1.27 | 3.27 | 9.77 |
| 32 | 2.54 | 6.54 | 19.54 |
| 64 | 5.07 | 13.07 | 39.07 |
| 128 | 10.14 | 26.14 | 78.14 |
| 256 | 20.28 | 52.28 | 156.28 |

This excludes projection weights, cache page rounding, any extra state
slots, allocator overhead, activation workspaces, prefill peaks, OS and
other processes. The pinned engine shares a block pool across layer
groups. Its actual maximum-context concurrency must be checked on the
machine. 256 full histories of 18,432 cannot fit even before overhead.
High concurrency on shorter histories may still be possible.

## Smoke registration

[Method](../../docs/methods/qwen-spark-inference.md) and
[config](../../configs/evals/qwen-spark-smoke.yaml). No synthetic
prompts. Use the first permitted-read task from the fixed enrollment.
Take its original two Instruct inputs, the second after the historical
tool response. Independently render its first turn with native Thinking.
Widths 424, 471 and 422 IDs. The local full-panel first-turn range is
424–433 in Instruct and 422–431 in Thinking. No historical Thinking
output. Each of the three inputs has a partner in each engine mode,
so the length-only AUROC between engine modes is .5. Reasoning mode,
history and length are confounded across the three probes. No inference
from differences between them.

Run one fresh container with batch invariance on, then one with it off.
One ordered submission of three pre-rendered inputs each, six completed
requests total. Seed 5702, temperature zero, stop IDs 248044 and 248046,
1,024 generated tokens maximum per historical turn, 4,096 for Thinking.
No live continuation. Eager, text-only, single GPU, no prefix caching,
4 GiB KV budget, 18,432 context, sequence limit four, 2,048 batched
tokens. No speed selection. The true first divergent token, behavioral
changes and precision of estimated rates belong to the later gates.

**Pass** only when all six probes complete with verified identities,
input IDs, device, BF16 weights and KV, BF16 convolution and FP32
recurrent caches, legal termination and successful offline replay.
A cap is a legal stop. No answer quality, tokens/s or agreement threshold.
A missing requirement stops the smoke with a technical checkpoint.
Do not suppress an unsupported backend check. Preserve receipts, version
the repair and obtain fresh review before a replacement. Severe OOM,
security or data-integrity concern stops work. No later measurement here.

## Reproduction

Use the exact reviewed clean head, set `PRIVATE_ENV` to the existing
private file and save the independent record with first line
`PASS <full head>` in `artifacts/EXP-090/qwen-spark-smoke-v1-review.md`.
Use report only after a completed launch. Transport receipts are in
each versioned per-mode folder under the same root and on the Spark.

```sh
cfg=configs/evals/qwen-spark-smoke.yaml
HF_HUB_OFFLINE=1 uv run python scripts/run_spark_inference.py prepare "$cfg"
HF_HUB_OFFLINE=1 uv run python scripts/run_spark_inference.py run "$cfg" --approved-head "$HEAD_SHA" --credentials "$PRIVATE_ENV"
HF_HUB_OFFLINE=1 uv run python scripts/run_spark_inference.py report "$cfg" --approved-head "$HEAD_SHA"
```

## Results

Pending.
