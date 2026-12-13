# Qwen3.5-4B engineering inference on Spark-B

[Mandate](../decisions/ADR-0105-qwen-spark-inference.md) ·
[Host procedure](compute.md#restored-monitoring-services) ·
[Smoke](../../experiments/EXP-090-s3-qwen-spark-smoke/README.md).

## Boundary

Keep the official [4B revision](../../configs/compute/qwen-file-4b.yaml)
and its native tokenizer and template. Render and decode locally using
the original offline software. The GPU worker receives integer IDs only.
Reconstruct the original EXP-086 summary first, using all six source
ledgers and both local snapshots. Keep the local project, private
artifacts and environment dedicated to this branch. Preserve explicit
copies of the required inputs named in
[the source config](../../configs/evals/qwen-file-access.yaml) and
`artifacts/EXP-086/{pre-use-review.md,trace.jsonl}`. A fresh checkout
must resolve imports inside itself. Do not link a writable shared tree.

Run one [standalone worker](../../src/evalaware/blackbox/spark_worker.py)
through the pinned [launcher](../../src/evalaware/compute/spark_inference.py)
per mode. No model code from remote repositories. Disable engine text
rendering and detokenization. Require exact prompt ID echoes and preserve
the stop token. The original template closes an empty reasoning block
for Instruct. For Thinking, open it and keep all generated IDs. Only
public assistant content after its closing tag can reach the parser.
An unclosed block is unavailable for dispatch or answer grading.
The smoke uses fixed pre-rendered turns. It checks token transport and
actual cache layout. It does not validate a live tool loop.

## Launch and verification

The config pins the original seed and stop IDs through its source
and compute records. Use a single text-only GPU, explicit BF16,
eager execution, Triton attention and GDN prefill, no speculative
decoding, prefix reuse, quantization or network. Set batch invariance
before vLLM import. Use synchronous scheduling and the in-process engine.
A three-request submission, the concurrent sequence limit and a per-step
token budget measure different things. An offered group may be split
during execution. Do not infer observed batch size from any setting.

After the initial admission is verified, each load passes the private
two-exporter guard before staging, immediately before GPU use and after
exit. Check the image ID, source revision and model file hashes.
Stage only the worker and token job with independent SHA-256 checks.
Use a non-root, offline container with read-only weights, read-only
inputs and private writable output. Limit container RAM and swap to
the same budget. This does not guarantee a hard ceiling on GPU
allocations. The engine reserves a fixed KV budget. Host samples from
outside Docker guard available memory at startup, about every two
seconds, and at completion. A failed reading, OOM or reserve breach
stops the job. Retain stderr, stdout, host samples and original model
outputs privately. No automatic retry. Inspect live state before any
recovery from a transport error. Verify container exit, no OOM and no
residual GPU process and check result hashes before local replay.

The worker checks actual allocated KV, recurrent and convolution tensor
types on all layers. It reports their shapes and the engine's group-aware
capacity. Peak allocated and reserved bytes are from the in-process
PyTorch allocator. Minimum sampled host availability includes unrelated
host activity, file cache and monitors. Neither is an exact device peak.

## Subsequent gates

Require a new registration and independent integration review before
decisive comparisons. Reserve whole task IDs across prompts, reasoning
modes and histories, excluding the smoke ID from independent confirmation.
The archived test is spent. A held-out set can limit selection bias in
this engineering exercise only. Compare exact token prefixes before
attributing later differences to changed tool histories. Save first
divergence and both behavioral transition directions even if the counts
cancel. A repeatable difference between Spark and Mac can involve
kernels, precision, hardware, software or scheduling.

Plan scheduler limits from actual allocations and demand at each step.
Verify how many requests were admitted, preempted and decoding. Protect
OS headroom. Use the existing tool executor and grade only dispatched
actions and eligible answers with the registered definitions. Record
unclosed reasoning blocks and truncations separately. Complete fresh
review of live multi-turn behavior before using it in later gates.
See the [batch sequence](../log/2026-12-14-qwen-spark.md#sequence).
