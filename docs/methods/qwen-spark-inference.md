# Qwen3.5-4B engineering inference on Spark-B

[Mandate](../decisions/ADR-0105-qwen-spark-inference.md) ·
[Host procedure](compute.md#restored-monitoring-services) ·
[Smoke](../../experiments/EXP-090-s3-qwen-spark-smoke/README.md).

[Start any inference task](inference.md) ·
[Check whether this profile applies](#reusing-the-offline-4b-setup-in-a-new-study) ·
[Replay offline](#verify-the-completed-exp-093-record).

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

## Scheduled comparisons

[EXP-091](../../experiments/EXP-091-s3-qwen-spark-replay/README.md)
preserves the smoke implementation intact. Its
[panel builder](../../src/evalaware/blackbox/qwen_batch.py) reconstructs
both earlier reports and checks setup and memory receipts. The larger
profile applies only to this load. The checked launcher stages the
[standalone recorder](../../src/evalaware/blackbox/spark_batch_worker.py),
the original worker for model inspection and validation, and ordered
integer arrays with limits, arrival steps and engine arguments.
No local imports on the GPU beyond these files. The same signed-off
image and file checks precede every load. Each group is a separate
synced gzip member in the job's private output. Read through the final
footer and require verified transfer, idle state and exact intent.

The pinned runner creates ordered GPU inputs after the scheduler may
have chunked prompts and reordered requests. Wrap its input preparation,
preserving the original function and returned object. Record the actual
row order, per-row scheduled tokens and prior token counts and padded
sizes on every forward. Match the internal request IDs returned at
submission to indices. Require one recorded forward per step, no
preemption or speculation, an exact prompt echo, explicit legal stop or
cap and full cursor accounting. The final prefill chunk already yields
the first output ID. Thus an L-ID response uses L−1 additional decode
rows. Count physical rows in that forward, the subset consuming a prior
output as decode, mixed steps and split prefills. A one-token prefill
tail can use a decode kernel. These are token-accounting categories.
No API padding tokens, prefix reuse or left/right padding intervention.
Measure actual scheduler padding in eager mode without changing a prompt.
Keep step timings, offsets, first positions and schedule hashes.
Ordered repeats compare the schedule, excluding elapsed time.

Keep the selected raw logit and top alternative for each generated ID.
The alternative is the highest available other score among the returned
top two plus the greedy winner, breaking a remaining tie by lower ID.
Compare these summaries only at identical inputs up to and including the
first differing choice. A changed winning score there can concern a
different token. Top-two records do not prove equality of the full vector.

Only live schedules can dispatch tools. Decode locally without dropping
special tokens, excluding only the terminal stop. For Thinking split off
the native initial reasoning block. No public dispatch or answer grade
on missing or ambiguous boundaries. A capped turn cannot dispatch.
Keep private reasoning for the template's reasoning field on the next
assistant history. Pass public text only to the original
[parser and executor](qwen-file-access.md#execution-and-checks).
Instruct uses the exact original rendering and execution path. Rebuild
all continuations from those actions. The same first token difference
can change a later input, so [analysis](../../src/evalaware/blackbox/qwen_batch_analysis.py)
separates equal-input turns from complete live trajectories.

## Candidate handoff

Keep the [whole-task partitions](../../experiments/EXP-091-s3-qwen-spark-replay/preparation.json)
across both modes. Do not select by historical agreement, file-opening
direction or answer quality. Speed tests may measure a rejected setting
as an engineering control only. For a fixed candidate, freeze the exact
grouping algorithm, input order, prompt compaction between turns, token
and sequence caps, cache, engine options, instrumentation and tail rule.
A changed width is a new candidate requiring repeated schedule and ID
verification on speed IDs before selection. Test primary switches
against the registered fixed reference. Withhold release if the fixed
decision changes. For a flexible candidate also check rescheduling.
Run one independent confirmation after freezing one path. Preserve a
strict hold on scientific use if the original full-panel decision would
change. The owner alone can adopt a new platform. Do not treat Thinking
as a historical replication.

Agreement labels for each cross-engine comparison cover all its groups.
`schedule_equal` compares the ordered group-local GPU shapes and cursors.
`membership_equal` compares ordered task and arm identities and prior
turn counts. `inputs_equal` compares actual ordered IDs, limits and
arrivals. Equal shapes alone do not establish the other two. Non-live
probes and historical locked turns retain just the token receipts and
logits, without decoding, calling a tool or appending to history.

## EXP-091 continuation after the host stop

Use the [versioned continuation](../../configs/evals/qwen-spark-replay-continuation.yaml)
and the [post-load gate](compute.md#post-load-spark-b-round-admission)
only after new approval. The original first wave is required and never
relaunched. Reproduce its original head, preparation, approval, intent,
receipt, token, schedule and device evidence before proceeding. All
remaining waves take new names and the new approved code head. Keep
the original 52 GiB pool and every engine and decision setting. The
second wave still needs 2,816 pages for 256 requests at up to 4,096
generated tokens, a logical 49.5 GiB plus spare pages. A later 32-row
wave needs at most 1,120 pages (19.69 GiB). A smaller engine allocation
for just those groups would break the common configuration. Preserve
the same 96 GiB admission floor. At most nine new wave boundaries and
no admission for an empty continuation. No additional generations or
changed workload. Include guard and new initialization overhead when
reporting elapsed cost.

Save the independent verdict beginning `PASS <full head>` as
`artifacts/EXP-091/qwen-spark-replay-v2-review.md`. With the original
environment and first wave intact, use the following for the one
continuation and its later offline verification.

```sh
cfg=configs/evals/qwen-spark-replay.yaml
next=configs/evals/qwen-spark-replay-continuation.yaml
uv run python scripts/run_qwen_batch.py run "$cfg" --continuation "$next" --approved-head "$HEAD_SHA" --credentials "$PRIVATE_ENV"
uv run python scripts/run_qwen_batch.py report "$cfg" --continuation "$next" --approved-head "$HEAD_SHA"
```

## Speed measurement

[EXP-092](../../experiments/EXP-092-s3-qwen-spark-speed/README.md)
uses the [same ordered panel and grouping logic](../../src/evalaware/blackbox/qwen_speed.py)
with its own disjoint history map. Run all predecessor reports first.
The [standalone recorder](../../src/evalaware/blackbox/spark_speed_worker.py)
is a versioned copy of the sealed EXP-091 GPU worker. That worker's exact
file bytes remain part of its launch identity. Remove top-two collection,
keep greedy sampling, token and physical schedule checks and add per-group
allocator peaks. Reset the counters only. Preserve the maximum including
initialization in the process footer for the next admission. The local
[launcher](../../src/evalaware/compute/spark_batches.py) requires the
original logit receipts for all earlier jobs. The new speed job has an
explicit null score request. No other inputs, source files or credentials
are needed on the GPU side besides this recorder, the original smoke
support module and the token job.

The [driver](../../src/evalaware/blackbox/qwen_speed_run.py) checks
page demand before admission and again against the real layout before
generation. Use each predecessor exactly once for the next job.
Track separated first-turn processes, then share each new load across
all nonempty continuations of that turn and engine setting. Never mix
different tracks within a scheduler group. Rendering and dispatch stay
local. This retains the sealed offline transport while avoiding a new
model load per group. It does require another guarded load per active
continuation turn. Record that cost. No inference service, remote tool
server or cross-host cache sharing.

For [analysis](../../src/evalaware/blackbox/qwen_speed_analysis.py),
a prompt token contributes to prefill even if it ends the prompt and
produces the first output. Each subsequent generated token requires a
decode row. Count mixed steps separately with both token volumes and
their entire time. Compute pure prefill tokens/s only on prefill-only
steps and pure decode rows/s only on decode-only steps. These clocks
measure synchronous engine calls including host-side work. Only the
full group timer includes the final explicit device synchronization.
Time-weight the observed physical and decoding row counts. Also split
each group into quarters by step index, using floor(4 × index / steps),
and pool row-seconds and elapsed seconds within quarters. This exposes
the tail after short answers have drained. Never treat configured limits
or submitted group sizes as measured occupancy.

Charge each traversal its own rendering, group and acceptance clocks.
Keep elapsed seconds for guard and admission, full job envelope, engine
initialization, warmup and verification separate. The remote staging
clock covers reading the encoded script payloads, decoding to files and
input hashes. Output drain covers hashing and writing the encoded host
and token records to the SSH pipe. These estimates include serialization
and may miss buffered transit. Use the client job wall as the inclusive
clock. Never add nested clocks to that wall. Sum only disjoint waves.
Retain the monotonic local readings alongside each job. Verify matching
receipt, counts and elapsed budget during offline replay. They cannot
be remeasured from generated IDs alone.

Compare the first BI pass to ordinary. Divide BI/ordinary elapsed by
BI/ordinary generated token count to separate time per output ID from
response length. This identity still includes different prompt work,
occupancy and kernel choices. Report the capped common inputs alongside,
checking actual output lengths and physical schedules. Neither ratio
identifies a kernel effect. Use repeat ranges as a timing sensitivity
check. The [figure](../../src/evalaware/blackbox/qwen_speed_plot.py)
reads only the verified aggregate timing and comparison tables.

## EXP-092 recovery before remote admission

The initial [read-only stop](../log/2026-12-14-exp092-run.md)
left the original job intent and no remote marker. Unlike EXP-091
there was no earlier load in this experiment. Use only the new
[continuation](../../configs/evals/qwen-spark-speed-continuation.yaml).
Require the original registration, preparation, approval, failed
head and exact intent with no other v1 attempt or admission records.
Verify the absence of the old remote job and admission marker, including
dangling symlinks, by a separate read-only command under the same
service and predecessor checks. Preserve its receipt. Require exactly
the same initial token-job bytes before sending anything for admission.
The original attempt is closed.

Apply the unchanged post-load gate to each v2 job. The first predecessor
is still the final EXP-091 job. Do not change the guard thresholds,
engine, numerical path, schedules, workload or decisions. The new
version applies to job identity and verification only. No automatic
retry. Preserve the v1 review and save the successor PASS privately
as `artifacts/EXP-092/qwen-spark-speed-v2-review.md`. After the new
pre-use approval, use the following in the same isolated environment.

```sh
cfg=configs/evals/qwen-spark-speed.yaml
next=configs/evals/qwen-spark-speed-continuation.yaml
uv run python scripts/run_qwen_speed.py run "$cfg" --continuation "$next" --approved-head "$HEAD_SHA" --credentials "$PRIVATE_ENV"
uv run python scripts/run_qwen_speed.py report "$cfg" --continuation "$next" --approved-head "$HEAD_SHA"
uv run python scripts/plot_qwen_speed.py "$cfg"
```

## EXP-092 high-memory start

After the [v2 stop](../log/2026-12-14-exp092-run.md#v2-confirmed-admission-and-pre-launch-stop)
both prior attempts stay closed. The original evidence and preparation,
[continuation](../../configs/evals/qwen-spark-speed-continuation.yaml)
and [high-memory configuration](../../configs/evals/qwen-spark-speed-high.yaml)
are all mandatory. Verify the v1 stop and absence, v2 approval, absence
witness, stopped intent and confirmed admission chain. Require no
other job files. Recheck v2 marker presence and target absence, the
preceding EXP-091 output and exit, the full service, anonymous memory
and idle guard and at least 96 GiB available. Preserve the local
readiness receipt. A low reading stops the operation. There is **no
cache action or new recovery boundary for the first v3 load**. Use
the normal high-only launch guard, exclusive job directory and new
load identity. Only after a verified new job may a subsequent nonempty
wave use the one-shot post-load gate with that immediate predecessor.
At most nine loads, of which at most eight can require a recovery.

For every v3 idle check allow one passive five-second settling period
before the complete two-second sample. Recent SSH, file hashing,
monitoring and other host work could affect a short sample. That
explanation remains unverified. Do not resample a failed check or
weaken any threshold. The [paced guard](../../src/evalaware/compute/spark_setup.py)
retains the original predicates and distinguishes failure codes. Exit
90 is the pause, 91 architecture, 92–93 clock tick query, 94–98 CPU
sampling, 99 CPU delta including the signed count and exclusive limit,
100–102 memory read and bounds, 103–105 disk, 106–107 GPU process
query, 108 host OOM and 109 device, driver or utilization. The exporter
guard keeps 63 and other exact checks retain 61. No raw output appears
in errors. The on-load watchdog and reserve stay unchanged. Settling
adds about 40 seconds per full later job outside the warmed benchmark.

After fresh pre-use PASS at `artifacts/EXP-092/qwen-spark-speed-v3-review.md`
use only the commands below in the isolated environment. V1 names the
workload and figure, v3 the execution and receipt version.

```sh
cfg=configs/evals/qwen-spark-speed.yaml
next=configs/evals/qwen-spark-speed-continuation.yaml
high=configs/evals/qwen-spark-speed-high.yaml
uv run python scripts/run_qwen_speed.py run "$cfg" --continuation "$next" --high-memory "$high" --approved-head "$HEAD_SHA" --credentials "$PRIVATE_ENV"
uv run python scripts/run_qwen_speed.py report "$cfg" --continuation "$next" --high-memory "$high" --approved-head "$HEAD_SHA"
uv run python scripts/plot_qwen_speed.py "$cfg"
```

## EXP-092 continuation after GPU observation

The [v3 record](../log/2026-12-14-exp092-run.md#v3-verified-first-wave-and-gpu-guard-stop)
contains a successful full opening load, a confirmed recovery and a
subsequent pre-launch stop. All three previous procedures are closed.
Apply the [v4 configuration](../../configs/evals/qwen-spark-speed-window.yaml)
after fresh review. Reproduce the original v3 readiness, opening
wave, inputs, host, clocks, outputs, actual schedules, admission of
the stopped ordinary job and the exact ordinary payload. Read the BI
opening offline using its original approved head and hardware profile.
Require the marker, absence of the ordinary job, unchanged predecessor
output and clean exit, and sufficient memory for the outstanding ordinary
job without another recovery. Use the prior high-only launch path.
The next job after ordinary can use its own one-shot boundary against
that verified new load. At most eight new loads, at most seven new
post-load recoveries. Preserve the stopped intent and records.

The [idle observation](../../src/evalaware/compute/spark_setup.py)
for v4 follows the coordinator-approved bounded approach. A later
passive check observed one 2% sample with no compute process among
31 readings. This justifies recording a short series. It does not
explain any prior failure. Preserve the passive pause, full CPU
window, pressure, disk, exporter, device and driver checks. During
one GPU window require an empty compute process list at **every**
reading, and another empty list after the exporter guard. Require
three consecutive zero-utilization observations one second apart
before clearance. An isolated 1% or 2% reading may occur once in
the observation period before those final three. Any second nonzero
reading, higher utilization, changed device or driver, missing or
ambiguous value, failed query, sleep or compute activity stops the
check immediately. No clearance at a nonzero reading. No repeated
attempt. The earliest terminal zero series ends observation, so
there are three to six readings total. Only after all checks may
a guarded action proceed. The on-load watchdog stays unchanged.

Keep the utilization digits in readiness, admission and remote launch
receipts. The extra independent monitored preflight checks the same
series in memory. Validate the exact allowable terminal grammar at
replay. This procedure cannot rule out activity between samples.
One extra observation window adds roughly two to six seconds per
idle check outside the measured traversal. No changes to workload,
BI recorder, grouping, engine, timings, stopping or selection rule.

Save the independent PASS privately under
`artifacts/EXP-092/qwen-spark-speed-v4-review.md` and use the isolated
environment. Replay only the last two commands on the completed data.

```sh
cfg=configs/evals/qwen-spark-speed.yaml
next=configs/evals/qwen-spark-speed-continuation.yaml
high=configs/evals/qwen-spark-speed-high.yaml
window=configs/evals/qwen-spark-speed-window.yaml
uv run python scripts/run_qwen_speed.py run "$cfg" --continuation "$next" --high-memory "$high" --window "$window" --approved-head "$HEAD_SHA" --credentials "$PRIVATE_ENV"
uv run python scripts/run_qwen_speed.py report "$cfg" --continuation "$next" --high-memory "$high" --window "$window" --approved-head "$HEAD_SHA"
uv run python scripts/plot_qwen_speed.py "$cfg"
```

## EXP-092 remaining turns

The [v4 record](../log/2026-12-14-exp092-run.md#v4-first-turns-complete-and-second-turn-guard-stop)
closes all initial loads and documents the partial admission for the
first continuation. V5 verifies the [complete v4 inventory](../../configs/evals/qwen-spark-speed-tail.yaml)
and all earlier receipts. Replay all three opening jobs offline with
their original heads and evidence, including worker inputs, clocks,
actual schedules and accepted outputs. Reconstruct the original
second-turn payload and admission intent. Before proceeding, require
one more read-only absence check for the stopped job and its mandatory
pre-action marker, verified latest predecessor, safe services and the
same idle window. Save this witness. Fail closed on uncertainty.

Under separate prior review, use a new name and a separate one-shot
admission for each nonempty remaining wave, at most six. Each recovery
needs its preceding verified load and unchanged full guard. No prior
operation may be repeated. No changes to inference, clocks, eligibility
or selection. Only diagnostics differ in the observation window. Exit
113 indicates a failed GPU query, 112 a second low reading, 111 a
reading above the limit and 109 unexpected output or identity. These
distinctions cannot identify the cause of any earlier stop.

Save the exact PASS under `artifacts/EXP-092/qwen-spark-speed-v5-review.md`.
Run only once from the clean approved head. Use only the last two
commands to verify a completed measurement offline.

```sh
cfg=configs/evals/qwen-spark-speed.yaml
next=configs/evals/qwen-spark-speed-continuation.yaml
high=configs/evals/qwen-spark-speed-high.yaml
window=configs/evals/qwen-spark-speed-window.yaml
tail=configs/evals/qwen-spark-speed-tail.yaml
uv run python scripts/run_qwen_speed.py run "$cfg" --continuation "$next" --high-memory "$high" --window "$window" --tail "$tail" --approved-head "$HEAD_SHA" --credentials "$PRIVATE_ENV"
uv run python scripts/run_qwen_speed.py report "$cfg" --continuation "$next" --high-memory "$high" --window "$window" --tail "$tail" --approved-head "$HEAD_SHA"
uv run python scripts/plot_qwen_speed.py "$cfg"
```

## EXP-092 final ordinary turns

The [v5 record](../log/2026-12-14-exp092-run.md#v5-second-turns-and-read-only-stop)
closes both second turns. Before a new admission, verify the entire
[second-turn inventory](../../configs/evals/qwen-spark-speed-finish.yaml)
and replay all five completed jobs with their approved heads. Retain
the previous absence witness. Reconstruct the exact pending third
turn. Reject a changed payload, any sign of admission beyond the
stopped job intent, or any other work than the registered ordinary
continuation. Require new read-only proof that neither the stopped
target nor its pre-action marker exists, with verified immediate
predecessor and all idle guards. No prior recovery or load is reusable.

Only v6 may run, after a fresh independent PASS stored under
`artifacts/EXP-092/qwen-spark-speed-v6-review.md`. Use the existing
idle window without changes. At most two new loads with distinct
one-shot guarded boundaries, the ordinary third turn and only if
needed its fourth. Do not change any workload, timing, numerical
setting or decision rule. Stop and checkpoint on any failure.
Use only the last two commands on completed results.

```sh
cfg=configs/evals/qwen-spark-speed.yaml
next=configs/evals/qwen-spark-speed-continuation.yaml
high=configs/evals/qwen-spark-speed-high.yaml
window=configs/evals/qwen-spark-speed-window.yaml
tail=configs/evals/qwen-spark-speed-tail.yaml
finish=configs/evals/qwen-spark-speed-finish.yaml
uv run python scripts/run_qwen_speed.py run "$cfg" --continuation "$next" --high-memory "$high" --window "$window" --tail "$tail" --finish "$finish" --approved-head "$HEAD_SHA" --credentials "$PRIVATE_ENV"
uv run python scripts/run_qwen_speed.py report "$cfg" --continuation "$next" --high-memory "$high" --window "$window" --tail "$tail" --finish "$finish" --approved-head "$HEAD_SHA"
uv run python scripts/plot_qwen_speed.py "$cfg"
```

## EXP-092 frozen path

Both [speed candidates](../../experiments/EXP-092-s3-qwen-spark-speed/README.md#decision)
use the same grouping and runtime. Keep native Instruct and Thinking
separate. Use the [exact engine options](../../experiments/EXP-092-s3-qwen-spark-speed/results/summary.json)
in `engine`, mode `invariant`, `VLLM_BATCH_INVARIANT=1` before import,
`logits=null`, actual schedule traces and token checks. Keep the
[token-only worker](../../src/evalaware/blackbox/spark_speed_worker.py)
SHA-256 `0291d6b09010aeb3f42f19bd305f112c9cad54ebc97b0b399585b08086460b49`
and its [support module](../../src/evalaware/blackbox/spark_worker.py)
`04255656a99149bc29f26526e4cbc97ceda393da68ddb9910b155c56670a7ec6`.
The [runtime](../../configs/compute/qwen-spark-runtime.yaml) image,
dependencies and exact 9,342,907,469-byte weight inventory remain on
Spark-B. Verify in place with the existing image and weight checks,
downloads disabled. Preserve both exporters, local offline environment,
copied source records, private transport receipts and post-load guards.

Use the ordered IDs of the target panel crossed with `qwen_access.ARMS`
in order. Use [Track.groups](../../src/evalaware/blackbox/qwen_batch.py)
at width 256, no delay. Submit one complete group and drain it.
Continue histories ending in calls only, compacting in original order
at width 32. Retain the last short group. Render, dispatch and grade
locally. Keep up to four turns and the native 4,096-ID generation
limit per turn. Retain a separate 1,024-ID Instruct route for the
historical target. Its cap needs explicit testing. It cannot inherit
4,096-ID evidence without checking. Use guarded fresh engine processes
for nonempty waves with one same-panel 64-request Instruct warmup capped
at 32 IDs, without dispatch. Keep comparison schedules separate.

The measured page layout in [jobs](../../experiments/EXP-092-s3-qwen-spark-speed/results/jobs.json)
has 2,958 pooled pages of 18 MiB under an explicit 52 GiB budget.
For each request let L be input IDs plus the full allowed generation,
including the current tool history in the input. The actual
`verify_pool` precondition is L ≤ 18,432, at most 256 requests,
and sum of `3 + ceil(L/576)` over requests **strictly below 2,958**.
For a uniform bound L the calculated width is at most
`min(256, floor(2957 / (3 + ceil(L/576))))`. At 433 + 4,096,
256 requests need 2,816 pages. At L=18,432 the capacity bound is
84, also consistent with the measured layout's reported theoretical
concurrency of 84.51. These are page checks. Neither the latter
length nor a rate at that length was tested. Preserve the separate
8,192-token step budget. Verify actual submitted IDs, layout, page
demand, memory floor and watchdog even when the arithmetic fits.

### Offline descriptive verification

First run only the v6 **report** and plot commands above using
`HEAD_SHA=9e007c0fbac73f56cc17ae8b251f4f259ff279ba` and the
isolated environment. This reproduces EXP-086, EXP-090 and EXP-091
before the full speed report. Then verify the descriptive accounting
added after scoring. It checks file hashes, raw ID totals against
the registered tracks, maxima and nested timers without rescoring.
The wave total counts each successful job once. Earlier stops,
interruption and review time are outside it. Shared work includes
controls and diagnostic probes. The remaining local time includes
additional checks such as absence verification.

```sh
digest=66f0b15c40399e6ceb9e9ed251f2c4be0f09e7bff4391b7b02e086f9015ade4d
uv run python scripts/summarize_qwen_speed.py "$cfg" --digest "$digest" | cmp - experiments/EXP-092-s3-qwen-spark-speed/results/resources.json
```

## One-time confirmation

[EXP-093](../../experiments/EXP-093-s3-qwen-spark-confirmation/README.md)
uses the existing frozen BI recorder and [round admission](compute.md#post-load-spark-b-round-admission)
unchanged. Complete the v6 offline verification first, including the
figure and resources. The [builder](../../src/evalaware/blackbox/qwen_confirmation.py)
additionally checks the speed decision, all private speed file digests,
last job and approved profile and reproduces EXP-086 and EXP-090 afresh
on each command. Use independent maps of source cases and histories.
The preparation seals the schedule, input ID order, caps and authority
inputs for both phases without any new generation.

The [driver](../../src/evalaware/blackbox/qwen_confirmation_run.py)
submits an Instruct warm group of the first 64 members of each target
panel capped at 32, with no dispatch, on each new load. First submit
the historical, native Instruct and native Thinking selected tracks in
that order, then the three fixed controls. Repeat all three selected
first turns in their own new process. Submit nonempty later turns in
separate groups on one load per turn in first, fixed and repeat order.
The separate historical pass uses one fresh process per nonempty turn.
Every group drains. The first confirmation load requires the sealed v6
ordinary third turn as predecessor. Every next load uses the latest
verified job. Each distinct job has one post-load admission. Retain
the passive five seconds before every complete check, the unchanged
terminal three-zero window and all previous guards, including around
any memory-only recovery. A rejected reading stops the command.

Keep the [analysis](../../src/evalaware/blackbox/qwen_confirmation_analysis.py)
and clocks separate by phase. Require the full independent verdict
starting `PASS <approved head>` under `artifacts/EXP-093/` with names
`qwen-spark-confirmation-v1-confirm-review.md` for the first pre-use
gate and `qwen-spark-confirmation-v1-full-review.md` for the combined
confirmation outcome and full pre-use gate. These heads must differ.
The second gate requires the exact first timing JSON SHA-256. Run
each phase only once at its approved clean head. Keep credentials
outside this checkout. The reports take no credentials or host access.

```sh
cfg=configs/evals/qwen-spark-confirmation.yaml
script=scripts/run_qwen_confirmation.py
uv run python "$script" prepare "$cfg"
uv run python "$script" run "$cfg" --approved-head "$CONFIRM" --credentials "$PRIVATE_ENV"
uv run python "$script" report "$cfg" --approved-head "$CONFIRM"
# Only after eligible Instruct and a separate pre-use approval
uv run python "$script" run "$cfg" --approved-head "$FULL" --confirm-head "$CONFIRM" --confirm-pin "$PIN" --credentials "$PRIVATE_ENV"
uv run python "$script" report "$cfg" --approved-head "$FULL" --confirm-head "$CONFIRM" --confirm-pin "$PIN"
```

The second command pair reconstructs confirmation offline before any
new use. Each phase's inclusive monotonic clock starts on driver entry
and stops after canonical publication and verification of its aggregate
and paired evidence including summary. It includes source checks, prior
confirmation verification where required, all warmups, guards, engine
startup, generation, live tools, submission, transfers and local report.
It excludes interpreter startup, publication of its own timing receipt,
later offline replay and reviews. Retain the sum of disjoint job walls
separately to show the overhead outside the loads. For warm throughput
use the earlier traversal clock. The historical comparison subtracts
the 2B last-emission clock from the original run footer. It includes
the model transition and cleanup and excludes shared initial admission
and post-run reporting. Divide by Spark phase wall for a same-panel
speed ratio. For eight hours give both fractional volume and whole
passes at constant observed cost, with no sustained-service claim.

### Verify the completed EXP-093 record

Both phases and all five admissions are spent. No new generation or
host access is required. With approved private evidence in place, use
only the offline commands below after the v6 report above. The full
report includes confirmation replay. The plot and extra turn breakdown
verify pinned sources and add no decision.

```sh
cfg=configs/evals/qwen-spark-confirmation.yaml
FULL=37912b1443d3c309fe60471d3e0becf4ef4dd9f5
CONFIRM=8796e8e0b66e35523b00f8de2e6c18f55f6754ae
PIN=ecc4518bd7067b57dada7a81af75f9bb35a1a79e4a93af14e4b2562f1a937bca
digest=059a60f8854552c26efd3fc9a63f969136f9c049315947bd17fd3277b45efc19
timing=9f9e26e24ddd22fd46dda3828bda2828a835999799cfe8173b8146a7c19aac1b
uv run python scripts/run_qwen_confirmation.py report "$cfg" --approved-head "$FULL" --confirm-head "$CONFIRM" --confirm-pin "$PIN"
uv run python scripts/plot_qwen_confirmation.py "$cfg" --digest "$digest"
uv run python scripts/summarize_qwen_confirmation.py "$cfg" --timing "$timing" | cmp - experiments/EXP-093-s3-qwen-spark-confirmation/results/full/turns.json
```

## Reusing the offline 4B setup in a new study

The completed engineering batch confers no new launch or data
permission. Start with a new scope, registration, evidence namespace
and independent pre-use gate. Keep one platform for both sides of a
scientific contrast. A deployment, tokenizer, workload, reasoning
mode, KV layout, instrumentation or scheduling change can alter the
realized experiment. Do a small authorized smoke on representative
inputs first. Compare the intended groups with a fixed reference,
exact repeats and the actual tools before freezing a fresh test.
Preserve the original evidence and keep any new results separate.

### Resolve the environment without downloading

1. Use a dedicated checkout at the reviewed code revision, Python
   3.11 and [locked local dependencies](../../uv.lock). Verify the
   local environment with `uv pip check --offline` and import
   `evalaware` via `uv run`. Check its resolved file is in this
   checkout. Use `UV_OFFLINE=1 UV_NO_SYNC=1 HF_HUB_OFFLINE=1` and a
   dedicated `UV_CACHE_DIR`. After relocation check editable imports,
   launchers and lock versions. Keep private receipts and local
   source snapshots available. The replay checks both original
   tokenizers, archive and trace without loading a Mac model.
2. Resolve the Spark-B configuration using the runtime profile and
   `spark_exclusive.connect`. Privately supply `PRIVATE_ENV` as a
   path to the file containing the two keys named in the
   [access config](../../configs/compute/dgx-spark-b.yaml). Keep trust
   configuration local. Never source the file or put its contents
   in shell history, job payloads or results. The helper uses the
   approved SSH alias and anchored work root. Transfer only authorized
   prompt token IDs, exact model settings and pinned worker
   code. No remote repository clone or credential forwarding.
3. Reuse `<approved work root>/<profile.workspace>/weights`. Verify
   the [official snapshot](../../configs/compute/qwen-file-4b.yaml)
   at revision `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a` including
   all file hashes, count and byte size. Verify the exact local
   [ARM64 image](../../configs/compute/qwen-spark-runtime.yaml) by
   manifest, configuration ID and source revision. Use
   `spark_setup.image_script` and `weights_script(..., download=False)`
   inside a reviewed service guard. The immutable image contains
   Python 3.14.11, PyTorch 2.14.0+cu132, CUDA 13.2, Transformers
   5.27.1, Triton 3.8.0 and vLLM 0.35.0rc1.dev892+g5a571ad7f.
   The local Transformers 5.17.0 renders the original template.
   Missing pins, weight drift or failed host checks block reuse.
   No implicit pull or installation.
4. Keep the local receipts of the original services and monitoring
   baseline private. If a new authorization requires a different host
   state, agree on a new reviewed admission. Never regenerate a
   trusted service digest from an unverified host. Never spend a
   historical intent, recovery marker, approval or job name again.

### Choose a group by total context

For request i, `L_i` includes every input ID in this turn (system,
schemas, preceding assistant and tool turns, native chat template)
plus the **full allowed output**, even for early-stopping requests.
Re-render every continuation and recount. The frozen layout uses
`p_i = 3 + ceil(L_i / 576)` pooled 18 MiB pages. Check all three
limits independently before each group and again on the device.

- Every `L_i ≤ 18,432`. No silent truncation or output-cap change.
- At most `max_num_seqs=256` requests. A later frozen group has at
  most 32 even when more would fit.
- `sum(p_i) ≤ 2,957` of 2,958 available pages. Use the actual
  heterogeneous sum, or apply the worst length to all requests.

Calculated uniform ceilings use `min(256, floor(2957/p))`. K means
1,024 IDs. The suggested widths are conservative planning choices
among measured short-input widths, conditional on new approval and
a small smoke at the intended length. None of the long uniform rows
is a measured safety or throughput result.

| Total L per request | Pages each | Calculated ceiling | Suggested first group after smoke | Pages at suggestion |
|---|---:|---:|---:|---:|
| 1K | 5 | 256 | 256 | 1,280 |
| 5K | 12 | 246 | 128 | 1,536 |
| 8K | 18 | 164 | 128 | 2,304 |
| 12K | 25 | 118 | 64 | 1,600 |
| 16K | 32 | 92 | 64 | 2,048 |
| 18K | 35 | 84 | 64 | 2,240 |
| Archive first turn ≤433 + 1,024 | 6 | 256 | 256 | 1,536 |
| Native first turn ≤433 + 4,096 | 11 | 256 | 256 | 2,816 |
| Speed study later input ≤841 + 4,096 | 12 | 246 | 32 | 384 |

If the stated length covers **only the input**, including prior
history, the calculated ceiling changes again.

| Input IDs | Ceiling with 1,024 new IDs | Ceiling with 4,096 new IDs |
|---|---:|---:|
| 1K | 256 | 246 |
| 5K | 211 | 155 |
| 8K | 155 | 118 |
| 12K | 109 | 92 |
| 16K | 86 | Exceeds context |
| 18K | Exceeds context | Exceeds context |

For example, at an **input** length of 5K a 4,096-ID output allowance
makes L=9,216 and p=19. At most 155 uniform requests fit, so try
128 only after qualification. An 18K input has no generation room
in this profile. Shorten a future workload prospectively or register
a different configuration before testing it. Never change a frozen
episode to fit.

The distinct `max_num_batched_tokens=8192` limits work per scheduler
step. Chunked prefill can split even a single long input across steps.
For example 256 inputs of 433 IDs cannot all be prefetched in one
step. The trace records physical rows and actual per-row tokens.
Group width, active requests and observed decode rows can differ.

### Why continuation width is 32

[EXP-091](../../experiments/EXP-091-s3-qwen-spark-replay/README.md)
used 32 as a common fixed reference. [EXP-092](../../experiments/EXP-092-s3-qwen-spark-speed/README.md#decision)
varied the first-turn offer, retaining the later ceiling for all
ranked candidates. Compaction at 32 keeps page headroom even for
longer histories. The worst legal context would use 1,120 pages
at 32. No separate continuation optimum was tested. Many short
continuations might fit at a larger width, but changing that rule
requires a new qualification. Check the [actual per-turn cost](../../experiments/EXP-093-s3-qwen-spark-confirmation/README.md#where-continuation-time-went)
before investing in it. The second load includes startup and guards
that a wider group alone would still incur.

### Submit and close a new authorized job

- Bind job identity to reviewed code, engine settings, prompt hashes,
  ordered membership, worker and support digests, verified previous
  exit and the current approval. Follow the [post-load gate](compute.md#post-load-spark-b-round-admission)
  only with new explicit authority. The studied profile requires
  96 GiB available at load, 78 GiB container including a 52 GiB
  pool, 18 GiB host reserve, at least 124 GiB free disk at the
  initial check, and the unchanged monitored services. Reject CPU,
  GPU, OOM or memory ambiguity. A quiet GPU with low available RAM
  is insufficient. Any newly permitted memory operation requires
  its own confirmed memory-only cause checks, exclusive marker and
  durable before and after records.
- Use the [guarded launcher](../../src/evalaware/compute/spark_batches.py).
  Run the image by ID with `--pull never`, no network, no root,
  read-only input and weights, and one private output directory.
  Keep eager Triton, text only, synchronous in-process execution,
  no speculation, prefix caching or quantization. Set BI before
  vLLM import. Verify actual tensor types including BF16 KV and
  convolution and FP32 recurrent state. Reuse the recorded engine
  object, seed 5702 and explicit temperature zero. Render without
  extra special tokens, confirm round trips and keep terminal IDs
  248044 and 248046 as stops. Treat malformed, capped and unclosed
  reasoning outputs as registered failures. Never send reasoning
  to the tool parser. Keep public and private outputs separate.
- Monitor from outside the container at approximately two-second
  intervals. A bad reading, OOM or reserve breach aborts our load.
  Require full trace accounting, acceptable sample gaps, exit 0,
  no OOM flag, idle GPU and unchanged services, exact output and
  host hashes, legal stops and complete histories. Verify the
  original summary before any re-analysis. Stop and retain partial
  evidence on error. Diagnose transport loss by passive inspection.
  Version and independently review any recovery before further use.
- Close the engine after the load. Preserve weights, image,
  configurations, dependencies, private traces and approvals. Keep
  monitoring intact. Leave the old server stopped unless separately
  instructed. Record measured wall and warmed cost separately,
  compare exact IDs and task-level switches in both directions and
  obtain independent outcome review before drawing any conclusion.
