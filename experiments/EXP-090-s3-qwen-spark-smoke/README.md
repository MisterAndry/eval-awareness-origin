# EXP-090-s3-qwen-spark-smoke

**Status:** done, branch smoke-pass (run 2026-12-14, code fde78f0)
**Stage** 3, engineering smoke. No scientific claim or selection.
**Code** `fde78f012ed95eae1c0f94436bec4c020087c9b1`.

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

[Run](../../docs/log/2026-12-14-exp090-smoke.md) ·
[Summary](results/summary.json) ·
[Pre-use PASS](../../docs/log/2026-12-14-review-exp090-pre-use.md).

**Smoke-pass.** Qwen-spark-smoke-v1, one task, three fixed probes per
mode, seed 5702, one process per mode, first attempt. Exact technical
checks only. No sampling interval or performance test. Download took
1,259.96 s including image pull (879 s) and weights (378 s). Installed
image size 28,310,182,484 bytes. All file and image pins passed.

| Check | Invariant | Ordinary |
|---|---:|---:|
| Matched input ID arrays | 3/3 | 3/3 |
| Explicit stop ID 248046 | 3/3 | 3/3 |
| BF16 KV layers | 8/8 | 8/8 |
| BF16 convolution and FP32 recurrent layers | 24/24 | 24/24 |
| Initialization including state inspection, s | 48.73 | 52.79 |
| Submission to synchronization, s | 8.63 | 8.18 |
| Peak PyTorch allocated / reserved, GiB | 12.08 / 12.13 | 12.10 / 12.16 |
| Minimum available host GiB (sample count) | 102.31 (32) | 102.20 (34) |
| Verified exit and archived replay | pass | pass |

ARM64 GB10, capability 12.1, driver 610.57.04, Python 3.14.11,
vLLM 0.35.0rc1.dev892+g5a571ad7f, torch 2.14.0+cu132, CUDA 13.2
build, Triton 3.8.0, Transformers 5.27.1 in the engine. Rendering
and decoding stayed local on the EXP-086 tokenizer stack.

**Storage and startup checks.** Both text-only loads reported
4,205,750,528 BF16 and 768 FP32 parameters. The original text shards
contain 4,205,747,456 BF16 and 3,840 FP32 entries. Both logs show
the 24 gated normalization weights of length 128 cast to BF16.
The remaining count matches the 24 length-32 A_log parameters.
This is the pinned engine's BF16 loading behavior. Original files are
unchanged. Do not infer byte-identical loaded weights across platforms.
The FP32 recurrent state was checked directly.

The internal chat-renderer warmup logged a handled error in both
processes because the engine tokenizer was disabled. Automatic EOS
discovery was unavailable. All six requests used pre-rendered IDs
and both explicit stop IDs. Each ended with the recorded stop token.
The disabled chat API has no role in this path.

**Actual allocation.** In both modes, each full attention buffer had
shape [227, 4, 576, 512]. Per linear layer the shapes were
[227, 3, 8192] and [227, 32, 128, 128]. Triton attention and
Qwen GDN with Triton prefill were active. With prefix caching off,
the 4 GiB pool has 227 blocks of 18 MiB, each covering eight layers.
At 18,432 tokens, 32 attention blocks plus three groups of state give
227/35 = 6.49 maximum-context requests in the engine accounting,
119,544 token capacity. This exceeds the configured four-sequence
limit. Neither figure measures actual concurrent decoding. The cache
budget and grouping must be checked again after changing the profile.

### Conclusion

The pinned path ran the registered token probes in both modes and
preserved the specified state precision and stop contract. The second
Instruct probe uses the historical file return. No new live episode,
trajectory comparison, invariant guarantee, mode ranking, scientific
result or platform substitution follows from this smoke.

### Next

After independent result review, a fresh worker can design and qualify
the within-engine and historical comparisons in the
[authorized sequence](../../docs/log/2026-12-14-qwen-spark.md#sequence).
Keep task 1 outside any independent confirmation partition.
