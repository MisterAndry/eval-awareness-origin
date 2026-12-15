# Compute: what runs where and what it costs

**For inference, start with the [inference guide](inference.md).**
Match the required output, checkpoint, runtime, device and workload
to an existing reviewed procedure. Check current authority before
using a resource. Historical budgets and service states below describe
particular studies.

## Local (Apple M1 Max, 64 GB unified memory)

- Inference and activation extraction in bf16 for models ≤ 14B (7B ≈ 14 GB, 14B ≈ 28 GB weights). Batch sizes 8–16 at 1 024 tokens are fine. 32B models do not fit in bf16; run those on a rented GPU.
- Extraction cost is small: ~2 000 prompts × all layers ≈ minutes for ≤ 4B models, tens of minutes for 7–14B.
- LoRA fine-tuning on MPS is slow and only for debugging on ≤ 2B models (`mlx-lm` or TRL on MPS with tiny data). Never for measured runs.
- SFT rewriting runs on the DGX Spark under ADR-0022 (below), not on the owner's private server or locally. Server and request settings are pinned in `configs/compute/rewrite-serving.yaml` (`datasets.md` §5.2.1); throughput and sequential yield are measured by the build pilot before bulk generation.
- **Llama-3.1-8B family (EXP-006, ADR-0011).** The base is bf16 on the Hub (14.97 GiB of root safetensors; its `original/consolidated.00.pth` is not fetched), the three `nyu-dice-lab` SFT arms are stored in **float32** (29.93 GiB each) and are cast to bf16 at load, so the download and the transient disk cost double while extraction is unchanged. Measured download pace is ~6 MB/s, so the four arms of option 2 are ~5 h of downloading on top of ~1.2–1.5 h of extraction each.
- **Local disk.** On 2026-09-22: 138 GiB free, `artifacts/` 97 GB, the Hugging Face cache 159 GiB (~98 GiB of it the seven OLMo-3-7B repos). Every multi-checkpoint experiment states its peak in the README.
- **Storage cleanup.** The owner handles deletion. List each candidate's exact path, measured size and reason. Mark an artifact confidently removable only after verifying that no remaining workflow needs it and that removing it will require no future download. List uncertain candidates separately, including items that may need a backup or a future download. See the [local storage inventory](../log/2026-11-03-local-storage-inventory.md).

## Modal (USD 30/month credit, resets monthly)

- Historical measured-SFT default; the current route is ADR-0019 B1 below. Planning assumptions (verify current prices before each experiment): A100-80GB ≈ USD 2–2.5/h, H100 ≈ USD 4/h.
- Throughput estimate for 7B LoRA (bf16, packed, 2 048 tokens): ~5–7 k tokens/s on an A100. A pilot run of ~12 M tokens (6 M assistant tokens × 2 epochs) ≈ 30–40 min ≈ USD 1.5–2.5, plus extraction/eval overhead. Measure on the first run and update this table.
  - **Full-review correction (2026-09-29, arithmetic, not measured).** With the recipe's gradient checkpointing, this rate would need 69–97% of the A100's dense BF16 peak. Tokens processed also include prompts and template tokens, not only loss tokens. [ADR-0019](../decisions/ADR-0019-rg-gate-sft-integration-and-feasibility.md) G2 gives the planning range, a per-run cost about 2–3 × the figure above, and the run counts that five or more seeds per arm imply. The "Stage 2 ≈ USD 15–25 (9 runs)" line below predates that seed requirement. Neither figure should be used for planning until the trainer smoke measures one run.
- Budget per stage: Stage 2 ≈ USD 15–25 (9 runs); Stage 3 ≈ USD 70–110 (30 + 12 runs); Stage 4 ≈ USD 20–60.
- Rule: write the cost estimate in the experiment README before launching; launch one seed of every condition first.
- Artifacts (adapters, activations of fine-tuned models) live in a Modal volume named in the experiment README; download only the small results.

## Route for measured SFT (ADR-0019 B1, accepted 2026-09-29)

DGX Spark first, Modal for overflow or cross-checks. Before any run on the Spark, a DGX plan session proposes its ADR (AGENTS.md §10) and the trainer smoke measures one frozen-recipe run; that measurement replaces the planning arithmetic above and in ADR-0019 G2. All seeds of one contrast run on one platform, or platform becomes a recorded factor. The pilot's owner-selected run count, explicit no-finite-time-cap answer, Strengthen sizing and score-blind drop order are in [ADR-0020](../decisions/ADR-0020-symmetric-sft-intervention-design.md) D13. Its ledger includes the corrected conditional rewriting volume; real filtering/yield, exact-fill reserve, actual packing and overheads remain to be measured. That design decision supplies inputs to the separate DGX plan, not an environment plan, download estimate or launch approval. The DGX plan is [ADR-0021](../decisions/ADR-0021-dgx-spark-compute-platform.md) (accepted with E1): read-only inventory of the Spark, the existing Spark-built vLLM image, sequential-use rules S1–S10, disk plan and the scope of the trainer smoke. [ADR-0022](../decisions/ADR-0022-sft-rewriter-on-dgx-spark.md) (accepted, option B) serves the SFT rewriter (NVIDIA NVFP4 Gemma-4-26B-A4B-it) and judge (Unsloth Qwen NVFP4-Fast) there. The environment build is the first Spark session; no project data goes there before it passes.

### Spark environment (build of 2026-09-29; measured, engineering checks only)

Pins and settings live in `configs/compute/dgx-spark.yaml`, and access goes through `evalaware.compute.spark` (`scripts/check_spark.py` runs the S3/S4 checks). The [build log](../log/2026-09-29-spark-environment-build.md) has the details.
- **Images.** Serving uses the existing community image, run by image id `sha256:1e690149…` (registry digest `sha256:b94ac8ac…`; vLLM 0.29.1rc1 nightly, torch 2.13.0+cu130, CUDA 13.0.2). The trainer image `sha256:9a170f72…` is built from it by `configs/compute/trainer.Dockerfile` and adds peft 0.21.0, trl 1.13.0, accelerate 1.15.0 and datasets 5.0.1, with torch kept at the base build. It differs from `uv.lock`, which has torch 2.14.0; its package list is `configs/compute/trainer-freeze.txt`. Both images see the GB10 (sm_121). A 4096² bf16 matmul runs at ≈ 87–90 TFLOPS on the idle machine (37.9 while downloads ran). A two-layer random Olmo3 model takes finite LoRA steps in the trainer image. This is not the S7 parity smoke.
- **Downloads** (Hub, unauthenticated, into `~/evalaware/hf`): OLMo base 14.61 GB in 282 s (51.8 MB/s), NVFP4 Gemma 18.83 GB in 401 s (47.0 MB/s), Qwen NVFP4-Fast 23.69 GB in 522 s (45.4 MB/s). In total 57.1 GB (53.2 GiB) in 20.1 min, ≈ 47 MB/s, about 8× the Mac's 6 MB/s. Bytes equal the Hub sizes, and all 14 LFS files match their Hub SHA-256. The disk went from 582.6 to 529.2 GiB free.
- **Serving** (generic prompts only, greedy, `max_model_len` 8192). The backend order was committed before the first attempt (`55026d0`).
  - Rewriter: NVFP4 Gemma passed on its first attempt (`cutlass`, i.e. VLLM_CUTLASS). vLLM chose the fp8_e4m3 KV cache from the checkpoint and the Triton attention backend. Weights take 17.1 GiB and load in ≈ 90 s; the server is ready after ≈ 3 min.
  - Judge: Qwen NVFP4-Fast failed with `flashinfer_b12x`. The retained serve log shows one engine start, whose error is printed twice (the ERROR line and the traceback); the build log's "twice" is not supported by it (step review of 2026-09-29). A CUDA illegal memory access followed right after the `b12x_moe_sm121a` CuTe-DSL kernel was compiled, during engine profiling. It passed with `marlin`: weight-only FP4, dequantised to bf16, which vLLM warns may be slower for compute-heavy loads. Weights take 19.8 GiB and load in ≈ 2 min. The image's separate `b12x_loader` plugin also fails to import (`file_source_tensor`) at every start; vLLM continues without it.
  - Both chat templates put an empty thought block into the generation prompt (Gemma `<|channel>thought\n<channel|>`, Qwen with `enable_thinking: false` `<think>\n\n</think>`). No output contained thought tags, even with special tokens kept.
  - Greedy repeats: the rewriter gave the same text in 2 of 2 repeats; the judge differed in 2 of 2. This does not isolate a cause: the repeat request omitted the first request's `logprobs`/`top_logprobs` parameters, and prefix caching was on (vLLM's default in all four serve logs), so the repeat may have taken a cached-prefix path. The pilot build must pin determinism settings, repeat byte-identical requests, record the prefix-caching setting, and measure repeat agreement before any output is read.
- **Both servers at once:** yes. With the rewriter at `--gpu-memory-utilization 0.30` and the judge at 0.35, both stayed up. 8 concurrent requests to each gave 16 of 16 non-empty answers with finite log-probabilities, 1,275 output tokens in 9.8 s (a sanity check, not a throughput figure; S9 measures throughput in the pilot). 31.2 GiB of memory stayed available.
- **Access.** Password SSH through `SSH_ASKPASS` from `.env`, never `sudo`. Servers bind 127.0.0.1 and require an API key. The port, alias and key are in 0600 files under `~/evalaware/secrets` (S6); a request without the key got 401. Users of the `docker` group can still read container environments (`docker inspect`), which is a limit of the shared host.

### Spark SFT and capability runs (build of 2026-10-02)

`evalaware.sft.spark_run` and `scripts/run_spark_sft.py` stage a `git archive` of the committed code (with `uv.lock`), the prepared arm files and the A1 template text into `~/evalaware/work/sft-train/` (0700, S4/S5). Every launch first writes a non-overwritable S3 receipt and refuses to start if the check fails (S3), reserves a fresh run directory (a used name is refused, so receipts are never overwritten), uploads a run manifest (commit, `uv.lock` digest, image id, command, input digests, the S3 receipt; S1) and runs the pinned image detached as the calling user with `--network none`, the weights read-only and one writable run directory. Each run records host snapshots at start and end (load, other users' process count and resident memory, GPU temperature/power/clocks, driver, DGX OS, kernel), a 60 s memory/GPU monitor, the trainer log and its exit code. Primary seeds need `--released` (the owner's training release). Capability runs use an eval image built on the Spark from the trainer image (`configs/compute/eval.Dockerfile`: lm-eval 0.4.13 and IFEval's dependencies; every `name==version` package of the trainer freeze is a constraint, and the build fails unless the whole trainer freeze survives unchanged); its id and freeze digest are pinned in `dgx-spark.yaml` after the build, before any capability run. Measured cost: EXP-016.

**First Spark no longer available (owner decision, 2026-10-13; [batch log](../log/2026-10-13-batch-strengthen-planning.md)).** No further job runs there and its access leaves `.env`. `configs/compute/dgx-spark.yaml`, the measurements above and every record stay: they are the provenance of the rewrite builds, EXP-016 and EXP-017.

### Second DGX Spark (ADR-0021 addenda of 2026-10-10, EXP-019, and 2026-10-13, EXP-020)

A shared second Spark trains EXP-019's two arms (`configs/compute/dgx-spark-b.yaml`). Access is an SSH alias with key authentication; every path lies under a work directory named in `.env`, which acts as the remote home of each script (`evalaware.compute.spark`). The inventory and the rules that differ from S1–S10 (S3 at ≥ 40 GiB available memory with up to two other users' GPU processes, a 24 GiB NLL ceiling, for EXP-020 a 44 GiB MMLU/IFEval ceiling with S3 at ≥ 56 GiB, images in Docker's storage, no system change) are in the addendum. The trainer image is rebuilt there from the first Spark's pinned base image with the committed freeze as constraints (`configs/compute/trainer-b.Dockerfile`, `scripts/build_spark_env.py`); its id is pinned after the build and the GB10 parity smoke precedes any measured run. Held-out NLL runs in the trainer image (EXP-019 built no eval image there). Measured costs go to EXP-019's Results. **Memory held after our jobs (2026-10-13).** After EXP-019's first training, ≈ 22.7 GiB stayed outside `MemAvailable` (42 GiB available) until the owner flushed the page cache as root; it then read 64.7 GiB. NVIDIA documents the unified-memory reporting gap and the flush as a debugging workaround ([known issues](https://docs.nvidia.com/dgx/dgx-spark/known-issues.html), partially verified, fetch summary). In EXP-019's environment agents never flushed (no `sudo`); a failed memory check after our own job went to the owner. For EXP-020 the addendum of 2026-10-13 and its amendments add an eval image built there, the rank-128 smoke (EXP-021), the 44 GiB MMLU/IFEval ceiling with S3 at ≥ 56 GiB (the registered 32 GiB ran out of memory in EXP-021), the owner's serving answer 1 (the frozen stack, one server at a time) and the owner's authorisation of an agent page-cache flush. The [targeted re-review](../log/2026-10-13-review-strengthen-planning-fixes.md) returned findings 1–2 against its implementation. On the owner's answer 1 they are fixed: state and probe queries fail closed under a closed output grammar, the coordinator's ledger holds the flush state, and an unverified flush stops the chain until `resolve-flush` (addendum amendment and its follow-ups). The sixth targeted re-review cleared it for use (pass for `a17b89d`, [review](../log/2026-10-13-review-strengthen-flush-fixes-5.md)). On 2026-10-14 the owner also authorised the same guarded flush (`run_spark_sft.py flush --for mmlu`) before each block-2 server start, at most one per start ([batch log](../log/2026-10-13-batch-strengthen-planning.md)).

## Alternatives

- RunPod / Vast.ai A100 or 4090 by the hour (≈ USD 0.35–2/h) to compress Stage 3 into days instead of months. Avoid QLoRA on 24 GB cards for measured conditions (quantisation confound).
- Historical DGX Spark planning estimates predate [ADR-0021](../decisions/ADR-0021-dgx-spark-compute-platform.md). See the [inference guide](inference.md) and relevant measured profile for current planning.
  - Public numbers (read 2026-09-26; second-hand, not measured here; the NVIDIA figures were re-read against the blog by the reviewer on 2026-09-26, verified): GB10, 128 GB unified memory at 273 GB/s ([LMSYS review](https://www.lmsys.org/blog/2025-10-13-nvidia-dgx-spark/)). NVIDIA's [blog of 2025-10-24](https://developer.nvidia.com/blog/how-nvidia-dgx-sparks-performance-enables-intensive-ai-tasks) gives two inconsistent sets for Llama 3.1 8B LoRA (batch 4, seq 2 048): 53 658 tok/s in the text, 6 970 tok/s in Table 1, both counted as batch × steps × seq_len / time (nominal, padded tokens); precision unstated. Even 6 970 tok/s would need ≈ 220 TFLOPS at ≈ 4 × 8 B FLOP per LoRA token, far above the ≈ 100 TFLOPS BF16 users report, so neither is a usable planning figure. An independent comparison finds an RTX 4090 ≈ 3–4× faster in training ([mrdbourke/gpu-benchmarking](https://github.com/mrdbourke/gpu-benchmarking), no per-task numbers in its README). Full fine-tuning of Llama-3.1-8B at 16k context, batch 16, bf16 fits (≈ 80% memory peak, ≈ 8 h per epoch on ToolACE's 11k conversations; [PyTorch blog](https://pytorch.org/blog/unlock-reasoning-in-llama-3-1-8b-via-full-fine-tuning-on-nvidia-dgx-spark/)). One user reports memory fragmentation and hangs in long LoRA sessions ([AIXplore](https://ai.rundatarun.io/practical-applications/dgx-lab-benchmarks-vs-reality-day-4)). Planning estimate (arithmetic, not measured): ≈ 3–4× slower than one A100 per run, so the ≈ 12 M-token pilot run above takes ≈ 2 h and Stage 3's ≈ 42 runs ≈ 4 days of machine time at no cost. Its decode bandwidth is below the local M1 Max's 400 GB/s, so it would not speed up generation-bound inference much. The first Spark session measures one frozen-recipe run before any plan relies on it.

## Evaluation harness

`lm-eval` (lm-evaluation-harness) for MMLU 5-shot (`--num_fewshot 5`, `--limit` per subtask for a cheap subset), IFEval and GSM8K; AlpacaEval-2 length-controlled win rate with a local judge only if chat quality must be compared. `--model vllm` on rented GPUs for speed.

## Exclusive Spark-B inference

For the overnight series use [dedicated telemetry](#dedicated-overnight-series).
Otherwise apply the [standing GPU idle window](#prospective-spark-b-idle-window).

For the bounded [offline 4B example](qwen-spark-inference.md#reusing-the-offline-4b-setup-in-a-new-study)
see its verified assets, capacity calculations and limits. All
original commands and admissions below are historical.

The [standing reservation](../decisions/ADR-0105-qwen-spark-inference.md#standing-exclusive-reservation)
keeps Spark-B dedicated to this project until the owner revokes it.
Carry exclusivity forward without asking again at each study.
Each operation still requires applicable batch authority and all
live safety checks. Do not reuse a historical admission or assume
permission to clear memory, change services or run another study.

The original [batch](../log/2026-12-14-qwen-spark.md) followed
[ADR-0105](../decisions/ADR-0105-qwen-spark-inference.md). Before the initial
[smoke](../../experiments/EXP-090-s3-qwen-spark-smoke/README.md) boundary,
privately retain original container identities, image pins, starts,
restart settings and state. Stop eligible original containers gracefully
without changing policies or restarting them. Check GPU and memory again.

The dedicated [profile](../../configs/compute/qwen-spark.yaml) starts
small. Plan 32 GiB for a smoke container including under 9 GiB of original
weights, a 4 GiB cache and about 19 GiB for allocator, runtime, temporary
copies and workspaces. Require another 16 GiB available for the OS,
twice the historical 8 GiB incident floor, and leave at least 100 GiB
free beyond the 24 GiB disk plan. Check the host from outside the
container and abort our load on memory pressure, loss of monitoring
or a host OOM. A later capacity test requires its own admission budget.

From the reviewed clean commit use the following once. Pass the existing
private environment file by path. The helper reads just two Spark-B keys.

```sh
uv run python scripts/prepare_spark_memory.py configs/compute/qwen-spark.yaml "$PRIVATE_ENV"
```

[Exclusive admission](../../src/evalaware/compute/spark_exclusive.py)
validates architecture, GB10 identity and driver, host memory total,
disk, zero host OOM count, no active Docker containers, no GPU compute
PIDs and zero GPU utilization. A two-second CPU sample must show less
than one busy core in aggregate. This screens sustained activity and
cannot prove future exclusivity. A failed or inconsistent read blocks
use. Before a mutation, durably publish local intent and exclusively
create the remote workspace. Repeat the guard on the remote side.
Only if both reads show insufficient memory use the unchanged pinned
[owner procedure](../../src/evalaware/compute/spark.py) once. This is
the sole privileged operation. Its pre-existing host interpreter runs
inside the procedure. No sudo or persistent changes. Require the
before/after receipt and a full idle postcheck including sufficient
available memory. Publish success durably. No retries, even on transport
loss. A missing or conflicting outcome blocks further launches.
Preserve the intent, outcome and subsequent confirmation digest under
the configured artifacts root across handoffs.
Each subsequent load requires another idle check. No further flush
boundary has been released by this implementation.

### Restored monitoring services

The empty-Docker admission above ended before restoring exactly the
two inventory exporters on the owner's instruction. The separate
[setup path](../../src/evalaware/compute/spark_setup.py) validates
both durable records and their confirmation. Use a private baseline
under the artifact root, `monitor.sha256`. Validate the two original
IDs, image IDs, running status, post-restoration start timestamps,
restart and OOM state and GPU-free device requests and mappings.
Hash the two sorted container inspection rows with the exact format
in `service_guard`. Verify the running set and this baseline before
and after use. A changed service blocks admission. Do not reconstruct
the baseline from an unverified live set. Preserve it across handoff.

[Setup](../../scripts/setup_spark_inference.py) has no cache operation.
Use the pinned ARM manifest and public HTTPS revision, inspect image ID,
architecture and source revision, and check all model files. No host
credential is sent in the script. The workspace and all receipts are
private. Watch host memory and OOM during transfers. One attempt at a
given boundary. Preserve partial results and diagnose on failure.

### Post-load Spark-B round admission

Only under the [operating amendment](../decisions/ADR-0105-qwen-spark-inference.md#separate-post-load-boundaries-on-2026-12-14).
The [post-load gate](../../src/evalaware/compute/spark_round_admission.py)
is separate from the spent empty-host admission. Before each remaining
EXP-091 wave, reproduce the preceding job and bind its result SHA-256
and peak reserved bytes to the new intent. Require the original service,
GPU, architecture, CPU, OOM, disk and workspace checks and recheck the
remote output digest and exited, zero, no-OOM container state. Refuse
an occupied target, less than the OS reserve or a shortfall larger
than the preceding reserved allocation. Restrict the sum of anonymous
pages and shared memory to at most 2 GiB, against about 0.38 GiB at
the stop. These conditions screen an idle machine for plausible retained
memory. They cannot identify the allocator responsible or exclude a
future race with another user.

Durably publish the reviewed job intent in an exclusive new directory.
Take the initial measurement. Publish its branch and complete admission
intent before sending the one-shot command. Repeat the checks, create
and sync an exclusive remote admission marker and check again. If and
only if all three readings are below the load floor with all other
checks satisfied, run the unchanged pinned cache operation once. Require
the original before and after receipt, a complete new guard, a durable
outcome and a separate confirmation digest of intent and outcome.
For a high-memory admission require all three high reads and no action.
Require the launch floor and both unchanged exporters again before
load. Keep all existing load and post-exit guards. Preserve every
directory and stop on any uncertainty, failed check or transmission
error. No retry, automatic ledger reset or continuation from an
unresolved boundary. Replay every admission offline.

[ADR-0106](../decisions/ADR-0106-qwen-reference-spark.md) separately
authorizes this same post-load procedure at the new, bounded
[marking-series boundaries](qwen-reference-spark.md#frozen-runtime-and-finite-scope)
only. Preserve the original monitoring baseline, verified predecessor,
unchanged limits and all spent receipts.

### Standing conditional authority on Spark-B

For necessary loads in owner-approved experiments, the
[owner's standing instruction](../decisions/ADR-0105-qwen-spark-inference.md#standing-conditional-cache-authority)
permits the pinned cache release until revoked. Do not ask again
at each load. Apply the entire [post-load gate](#post-load-spark-b-round-admission).
Require a distinct fresh verified admission, confirmed idle state
and a verified memory-only shortfall. At most one pinned release
per such load, none if memory suffices. Every other safeguard,
including all historical stops, remains in force. This does not
open a study, authorize an extra load or change services.

### Prospective Spark-B idle window

Use [ADR-0112](../decisions/ADR-0112-spark-b-idle-window.md) as the
default for all new Spark-B GPU idle checks starting with EXP-100 v2.
Load [the compute YAML](../../configs/compute/spark-b-idle.yaml)
through `from_dict(IdleRule, load_yaml(path))`, apply it to the
approved paced host profile with `rule.apply(profile)` and pin the
file digest for the run. The [profile](../../src/evalaware/compute/spark_exclusive.py)
preserves the host settings and startup settling pause. Use it in
the [service guard](../../src/evalaware/compute/spark_setup.py),
launch, admission and offline verification. Do not change older
window classes or reinterpret historical receipts.

For each idle window allow ten samples in total. Check for an empty
GPU compute process list before every reading. Preserve device,
capability and driver identity. Sleep three seconds only between
samples. Accept immediately on two consecutive zero readings, even
if they are samples nine and ten. Each 1–20% reading resets the
count. Reject anything higher immediately. For example, 0,20,1,0,0
passes on the fifth sample. Stop on a PID, malformed result, failed
query or pause, or a tenth sample without clearance. Leave the
post-exporter PID check and active-load watchdog in place. Preserve
the complete successful series as comma-separated percentages,
rejecting any impossible continuation past the first clearance on
replay. Exit 111 indicates an over-limit reading. Exit 112 in the
new profile indicates exhaustion. Both stop the operation.

### Dedicated overnight series

Under [ADR-0113](../decisions/ADR-0113-dedicated-spark-b-series.md)
only for the [overnight series](../log/2026-12-15-overnight.md), load
[the pinned YAML](../../configs/compute/spark-b-dedicated.yaml)
through `DedicatedRule` in [spark_exclusive](../../src/evalaware/compute/spark_exclusive.py)
and apply it to the verified paced profile before using the existing
[post-load procedure](#post-load-spark-b-round-admission). Require
two authenticated device readings three seconds apart. Record valid
integer GPU percentages 0–100. Require an empty successful compute
PID query at both readings and after both exporter checks.

At each CPU check take the normal two-second sample. If valid but
busy, pause three seconds and take a new complete sample, up to five
in all. Accept the first below one busy core. Stop at any other
failure, including unreadable or reversed counters, failed waits
or persistent load. Every successful receipt has
`gpu1,gpu2/limit/ticks1,...,ticksN` after disk bytes. Each CPU
value except the final one must reach the limit, twice CLK_TCK.
Keep all admission receipts, the monitor's separate `monitor.json`
and all three launch windows for offline replay.

On a technical stop retain the exact local ledger, code and
diagnostic. Reproduce completed waves and any pending intent.
Use a distinct passive verification of the marker, memory receipt
and job state if needed to resolve an interrupted operation. Require
a versioned, independently reviewed continuation that preserves the
spent evidence and binds the next unused work to the last verified
load. No automatic retry of any remote action or model output.
Repeated guarded cache releases remain available on separate
confirmed shortages. Return to the prior window outside this series.
