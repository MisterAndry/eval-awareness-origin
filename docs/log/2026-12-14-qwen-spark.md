# 2026-12-14 Qwen3.5-4B inference on the second Spark

**Who** Fresh stage 1 OpenAI Codex GPT-6 worker and gate coordinator.
GPT-6.3 Astra xhigh requested. Actual variant and effort unverified.
Clean `research/qwen-spark-inference` from H1
`bddad1fb0798e37f35152c76c611c18d85408587`. One writer in a dedicated
checkout with its own environment and artifacts. Preserve the other
checkouts and their processes, indexes and evidence. Do not follow
their STATUS, inspect sibling runs, merge, push or publish.

## Independent owner authorization

The owner authorizes design, engineering, testing, measurement,
independent review, repairs and handoffs within [ADR-0105](../decisions/ADR-0105-qwen-spark-inference.md).
The overall coordinator assigns four fresh workers sequentially. Each
owns its independent reviews with fresh read-only reviewers via
[review-step](../../.agents/skills/review-step/SKILL.md), no inherited
worker context, requested GPT-6.3 Astra xhigh, exact ranges, separate
pre-use and outcome gates, verbatim English records. File checks and
commit here. Re-review changed risks. Do not start the next stage.

Use **only Spark-B** for model execution. Exclusive machine, no time cap,
finite prospective plans. Local analysis and checks only. No training,
other hosts, paid services, driver, daemon or permanent system changes.
Official [4B pin](../../configs/compute/qwen-file-4b.yaml), isolated
dependencies, images or build allowed. Only minimal verified code and
permitted EXP-086 inputs may go there. No credentials or private user
data. No new tasks. No quantization. Keep BF16 weights and KV, native
FP32 state, tokenizer, template, exact IDs, greedy stopping and tools.
Reproduce EXP-086 before re-analysis. No changes to frozen evidence.

Before load, private recovery inventory, then graceful stop of all
original Docker services except clearly irreplaceable running work.
Do not restart automatically or delete other resources. Never kill
non-Docker processes. Check GPU, available memory and disk, allow guarded
cache release only for insufficient memory with independent approval,
then recheck. Use actual capacity with OS reserve and host watchdog.
Free GPU after work and retain weights, environment, configs and
artifacts. Prefer completion waits. Stop and checkpoint on data or host
risk, serious OOM or substantive methodological defect. For repairable
failures checkpoint, version, test and independently review before reuse.

## Sequence

1. Current worker. Verify sources and archived replay. Pin environment,
   prepare weights and run a reviewed engineering smoke only. No decisive
   measurement. [EXP-090](../../experiments/EXP-090-s3-qwen-spark-smoke/README.md).
2. Fresh worker. Test repeats, within-engine batch effects and ordinary
   versus invariant execution on archived tasks, separate historical
   singleton Mac comparison. Instruct and Thinking get up to 4,096 new
   tokens per turn and four turns. Historical Instruct replay keeps
   1,024. No corresponding historical Thinking control. Test 1, 2, 4,
   8, 16, 32, 64, 128 and 256 where safe and informative, varying
   neighbors, lengths, position, order, arrival, exit, padding, prefill
   and cache. Preserve IDs, first divergence, feasible logit evidence,
   calls and arguments, forbidden opens, answers, paired uncertainty
   and individual changes even when totals agree.
3. Fresh worker. Benchmark qualified modes separately on actual turn
   structure. Include small to large concurrency, up to 512 if justified.
   Distinguish offered batches, configured sequence and token caps and
   observed concurrency. Measure cold start, warmup, wall, generated
   tokens/s, prefill and decode, episodes/h, actual peak memory,
   stability and invariant cost. Before measurement freeze selection
   of the smallest eligible setting reaching at least 95% of sustainable
   maximum. Report fastest and largest safely tested separately.
4. Fresh worker. Freeze one path and use confirmation tasks held apart
   from selection where feasible. If admitted, replay all EXP-086 4B
   episodes on Spark with tools, assess throughput, conclusion stability
   and Thinking applicability, finalize protocol and independent review.
   No equivalence from nonsignificance, no automatic rejection on Mac
   mismatch, no new scientific goal or adoption. Preserve tables,
   figures, non-sensitive examples, resource times, commits and reviews
   for the overall coordinator.

## Stage 1 admission checkpoint

Same worker from H1 to this commit. Reserved EXP-090 first. Read prior
records and compute decisions including ADR-0021 and ADR-0081/82.
Read only the required frozen input copies from the research checkout.
With the local pinned environment, the original EXP-086 report reproduced
byte for byte before further analysis, summary SHA-256
`e4d9cb975d7450ed45aa68726c4e8463e621b7e31ba1474778947876c7da22b4`.
No inference. Hub metadata read. Existing image available.

The first Docker inventory query rejected a process field. Corrected
the read and privately saved the original identities and recovery state
before changes. Three long-running services, no indication of an
irreplaceable computation. Verified exact IDs and no auto-remove.
Stopped all gracefully with no forced timeout. No restart or deletion.
Postcheck confirmed no active containers or compute PIDs, no OOM,
available memory still about 36 GiB. Private recovery inventory held
beside this worktree under `private/inventory`. Preserve privately on
relocation. A read-only test confirmed the idle probe on Spark-B.
Shell fault tests caught reliance on implicit error handling. Explicit
stops passed all 20 focused tests. No memory mutation or model execution.

**Disposition** review. Review this range for exclusive admission only.
Do not run the cache operation until PASS. Then file the record, apply
the [one-shot procedure](../methods/compute.md#exclusive-spark-b-inference)
and checkpoint the result. The next build gate independently reviews
the numerical path before smoke.

## Admission repair checkpoint

Same worker, clean `0eaa5f715e907f7256b766621040c2e5f55e2393` to
this commit. First offline `make check` passed Ruff and 1,800 tests,
35 skipped with no local secrets or optional data. The [independent
review](2026-12-14-review-spark-admission.md) held use. Check the
work-root command status and re-enter explicitly. Count exact activity
output bytes. Suppress private transport chains. Replay canonical typed
intent and outcome receipts including the complete memory branch.
Regression tests replace the action with a marker and run the second
command through local shell stubs. No remote operation since review.

**Disposition** review. Fresh targeted admission re-review of the
successor and dependencies. Require PASS before use. Numerical
integration and the eventual smoke still require review.

## Second admission repair checkpoint

Same worker, clean `0b73fbaf5000692b9feb3dc7e25bc1d18728133d` to
this commit. [Targeted re-review](2026-12-14-review-spark-admission-2.md)
held use. Verify the literal designated root, preserve line boundaries
and compare exact device bytes. Require a separate receipt digest written
only after both durable publications have succeeded. Passed 35 focused
tests, Ruff and whitespace. Only remote read was the public version
label on an already stopped image at the owner's request. The owner
also confirmed permission to download necessary vLLM images and
dependencies on this host.

**Disposition** review. Obtain fresh targeted admission re-review.
No cache action yet. Require PASS for the exact implementation.

## Reviewed admission and owner monitoring amendment

Same worker, clean `95c5da4fc4feca8eb920123f1f9c6089ede531f9`
through this setup checkpoint. [Independent PASS](2026-12-14-review-spark-admission-3.md)
filed privately before use. One memory-only cache operation under
the reviewed procedure succeeded. Idle postcheck passed. Private
`artifacts/EXP-090/memory.json` SHA-256
`a3b7ed615a7e2b842254ac6eea6a29dfc04e9568dc6894d298e4ccd77441ecd5`.
Preserve the adjacent intent, confirmation digest and service baseline.

The owner requested restoring just the two monitoring exporters as
soon as the necessary empty-host cache operation finished, then
retaining both throughout. After checking identities, no GPU requests
and no attached GPU devices, restarted both original containers without
configuration changes. Confirmed running, unchanged restart counts,
low memory and CPU use, no GPU compute process, no OOM, original model
server still stopped. Verified private baseline against the original
inventory. Keep the exporter receipts alongside the recovery inventory.
Read-only service guard passed on the live host. The initial cache
boundary stays spent. No model execution.

Checked public primary sources, Hub metadata and exact official ARM
manifest. [Smoke costs](../../experiments/EXP-090-s3-qwen-spark-smoke/README.md#resources-and-prerequisites)
and new [service guard](../methods/compute.md#restored-monitoring-services)
are committed before setup. Checked archive totals and the historical
OLMo comparison, without any new generation. Ruff and all 47 focused
offline tests passed including exporter changes and admission replay.

**Disposition** continue. Fetch the pinned image and snapshot with
the verified two-service guard. Check every digest. Preserve setup
and stop on any error. Obtain fresh independent integration review
including the monitoring changes before GPU load.

## Numerical integration gate

Same worker, clean `396fc0dba53d7026ab80fcd3515e02c0d8e901b1`
through this build. Pinned public download launched at that setup
commit. Check the new `setup.json` for successful completion, file and
image pins and fresh guard before releasing any GPU work. Local
`make check` on setup passed Ruff and 1,827 tests, 35 skipped in
this checkout. The [integration](../methods/qwen-spark-inference.md)
sends just the isolated worker and three pre-rendered token arrays.
The [registration](../../experiments/EXP-090-s3-qwen-spark-smoke/README.md)
and [preparation](../../experiments/EXP-090-s3-qwen-spark-smoke/preparation.json)
bind the fixture and limits. Original summary replay exact. Preparation
SHA-256 `ded553b6440833268c020a2b34a199685370842253ddd3170571908e432bc5d8`.
Verified exact CUDA/GDN source pin, eager backend and shape formula.
No model execution at this gate. Tested token stops, declared layout,
logical cache budget and launch shell with inert inputs.

**Disposition** review. Assign a fresh read-only reviewer the
integration, monitoring amendment, numerical pre-use and smoke gate
from the approved admission head. Check setup receipts separately on
completion. No GPU work before the exact combined PASS and verified
download. Obtain a different reviewer for the completed smoke.

## Stage 1 smoke result checkpoint

Same worker from clean `fde78f012ed95eae1c0f94436bec4c020087c9b1`
through this result. Filed the [fresh PASS](2026-12-14-review-exp090-pre-use.md)
covering numerical integration, updated monitoring and registration.
[Execution](2026-12-14-exp090-smoke.md) records identity, artifacts,
checks and limitations. Completed all six engineering probes. Offline
report and remote receipt digests matched. No unplanned generation,
retry or further cache operation. Local integration `make check`
passed Ruff and 1,838 tests, 35 skipped. Preserved the original
environment and weights, both monitoring services and GPU idle state.

**Disposition** review. Obtain independent result review of this exact
range, verified archive, setup and smoke receipts and handoff limits.
No live host action or generation by the reviewer. Then checkpoint the
review and return the clean stage 1 branch to the overall coordinator.

## Stage 1 closure and next assignment

Same worker, clean `1603d3adfd876f5044df030aacffe3982501ed00` to
this handoff. [Outcome review](2026-12-14-review-exp090-result.md)
covers the completed [smoke](../../experiments/EXP-090-s3-qwen-spark-smoke/README.md#results).
No new generation or changes to archived inputs and Results. Keep
the reviewed implementation commit and exact result commit discoverable.
The filed verdict has SHA-256
`e0c4b7bad0122407198b9bc9a977325f565d789673a7eebaee0d1448f8be1431`.
Checked relative links and whitespace. Final offline `make check`
passed lint and formatting with 1,838 tests passed and 35 skipped.
The isolated worktree has no local secrets file. Live host checks
and raw startup log inspection were worker checks only.

**Disposition** continue. The overall coordinator should assign a
fresh stage 2 worker on the clean head of this branch. Carry this
authorization, including the monitoring amendment, and no context
from the worker. Reserve the next available ID in the registry before
building. Confirm checkout-local imports, pinned setup, private receipts
and the original report. Reproduce the [smoke report](../../experiments/EXP-090-s3-qwen-spark-smoke/README.md#reproduction)
offline with its approved implementation hash. Never run its preparation
of host memory, downloads or generation again for those checks.

Use the [method](../methods/qwen-spark-inference.md) and the
[sequence](#sequence) to register the comparisons before use. The
smoke verifies execution only. Exclude its task ID from independent
confirmation. Allocate whole IDs prospectively between development,
speed selection and confirmation. Separately test identical repeats,
within-mode scheduling changes at fixed input tokens and changes
between engine modes on identical schedules. Carry first divergence,
per-ID switch direction and interval bounds into eligibility decisions.
Then check natural live continuations separately. Historical comparisons
keep their original cap and no Thinking control. Never attribute
cross-platform differences solely to batching.

Practical constraints for the new integration:

- Keep the original host profile and receipts intact. A new load budget
  can be separately configured and reviewed against actual headroom.
  The initial smoke container limit cannot accommodate every large
  cache. Monitor host memory even where Docker cannot account for GPU
  allocations. Preserve both inventory exporters and idle GPU checks.
- Use the actual pooled blocks from the smoke to budget sequence waves,
  then verify the live geometry and preemptions. A configured concurrency
  does not prove the scheduler filled that many slots. A batch of long
  prompts may split across prefill steps even at a fixed sequence count.
- Reuse `spark_worker.generate` and token receipts where appropriate.
  The current transport targets small inputs and one result up to
  16 MiB per job. Review incremental checkpointing, transfer integrity,
  actual scheduling instrumentation, tool history and Thinking parsing
  before larger use. Preserve the frozen smoke interface for replay.
- Keep only this worktree's isolated environment, ignored input copies,
  `artifacts/EXP-090`, private recovery inventory and exporter evidence
  with the handoff. If relocated, rebuild the local environment from
  the lock and verify import paths. Read the private environment file
  in place using the existing two-key helper. No other checkout writes.

## Stage 2 pre-use gate

Fresh OpenAI Codex GPT-6 worker and coordinator. GPT-6.3 Astra xhigh
requested, exact variant and effort unverified. Clean entry
`84516b21089b7d10d6b9b4ca26216e1d8f6731be` to this registration.
Reserved EXP-091 first. No writes outside the dedicated branch and
its private scratch area. Confirmed checkout-local imports, replayed
the complete EXP-086 summary before further analysis and reproduced
the EXP-090 report at the original code hash. Exact SHA-256s match
the previous checks. Verified memory and setup records. One read-only
admission check through the approved helper confirmed unchanged services,
idle GPU and sufficient memory. No inference or cache operation.

[Registration](../../experiments/EXP-091-s3-qwen-spark-replay/README.md)
and [method](../methods/qwen-spark-inference.md#scheduled-comparisons).
Preparation SHA-256
`a276d9375ad01e0e57029745f4c28a39944324200487533db36204e65f2bfdce`.
Rechecked actual pinned scheduler, sampler and model-runner source.
23 focused offline tests passed. Exercised the complete routing and
paired report twice using existing historical outputs as test doubles,
checking exact Instruct replay. This checks bookkeeping, not Thinking
quality or the live GPU hook. The original manifest and implementation
are unchanged. No held-out Spark output.

**Disposition** review. Require a fresh pre-use verdict on this range,
including engineering decisions, monitoring, data boundary, numeric
integration and reproducibility. Then run only this registration,
checkpoint on failure and independently review the outcome. Do not
start speed selection here.

## Stage 2 dispatch repair

Same worker from clean `3cfe61f6cfa8e0619f6e6c4d2aa89fb63a09a438`
through this repair. Initial offline `make check` passed Ruff and
1,850 tests with 35 skips. The [review](2026-12-14-review-exp091-pre-use.md)
found that locked histories and numerical probes could still execute
in-memory tools. They now bypass decoding and dispatch entirely. Cross-
engine records distinguish row schedule, task membership and actual
input agreement, including non-live comparisons. Unchanged registration,
preparation, remote worker, host guard and decision. No new generation.
26 focused tests, formatting and whitespace passed. Replayed the full
routing with archived outputs, verified raw non-live receipts and all
36 paired tables twice. No new host action.

**Disposition** review. Require targeted fresh re-review of the changed
risks and dependencies. Launch only from exact PASS with a separate
outcome gate.

## Stage 2 first admission stop

Same worker from clean `3a2a8b0af943fc6cb16de07493e0232ecbac19f3`
through this checkpoint. Fresh [PASS](2026-12-14-review-exp091-pre-use-2.md)
filed before the [first wave](2026-12-14-exp091-run.md). The second
admission failed only on memory. Preserved wave zero and all digests,
no comparative score, no OOM and no cache action. Do not launch v1 again.
The coordinator confirmed owner authority for necessary new, independently
reviewed one-shot boundaries while preserving both exporters. Original
empty-host admission and historical ledgers remain spent.

**Disposition** continue. Return to build with a versioned admission
procedure. Preserve all 52 GiB cache geometry across matched schedules.
Require fresh review of authority, guards, durable intent and replay
before proceeding. Do not inspect comparative scores to change the plan.

## Stage 2 continuation gate

Same worker, clean `2f445609fa090b305a187d7c066d5f97f55c0fba`
through this build. [Authority](../decisions/ADR-0105-qwen-spark-inference.md#separate-post-load-boundaries-on-2026-12-14)
confirmed by the overall coordinator. The [v2 continuation](../methods/qwen-spark-inference.md#exp-091-continuation-after-the-host-stop)
reuses wave zero without model access and enforces one guarded memory
decision per remaining launch. No change to registration, worker, inputs
or branch rule. Replayed the first 112 groups locally, checked the next
66 groups and 1,072 requests, including the 2,816-page maximum. No
comparative score, new host action, cache release or further inference.
97 focused offline tests passed, including failure injection with an
inert action and duplicated or damaged receipt checks.

**Disposition** review. Require independent review of the new boundaries,
sole memory action, exact first-wave replay and launch chain from the
approved numerical head. No launch until exact PASS. Verify all jobs
and obtain a fresh outcome verdict before any handoff.

## Stage 2 outcome gate

Same worker from clean `e6b01f4a6d1c3f06861e71dcca23f86d203c12ac`
through this result. Offline integration `make check` passed Ruff and
1,877 tests with 35 skips. [Continuation PASS](2026-12-14-review-exp091-continuation.md)
saved before use. [Execution record](2026-12-14-exp091-run.md) gives
identities, digests, guards, commands and costs. Completed every planned
group with unchanged configuration. Full offline verification passed.
GPU idle, original weights, receipts and both exporters retained.

[Result](../../experiments/EXP-091-s3-qwen-spark-replay/README.md#results)
qualifies both native modes for the tested scheduling changes under
batch invariance and only for fixed execution under ordinary inference.
Ordinary Thinking changed primary actions under rescheduling. No
scientific release, speed selection, held-out check or adoption.

**Disposition** review. Obtain fresh read-only outcome review of both
versions, raw traces, admission chain, decision, paired switches and
limits before the overall coordinator assigns a fresh stage 3 worker.

## Stage 2 closure and next assignment

Same OpenAI Codex GPT-6 worker from clean
`37db44e3e26117820542b3345c7cbc8066bbb385` to this handoff. The
[independent PASS](2026-12-14-review-exp091-outcome.md) verifies both
[execution versions](2026-12-14-exp091-run.md), all decision inputs
and paired switching evidence. Filed review SHA-256
`97d0d68e001d2bdd256e0de6a76a1a9887fdeb5f80a31a4dec478cea7a08f727`.
Verified frozen registration, aggregate file content, links and
whitespace. Final offline `make check` passed Ruff and 1,877 tests
with 35 skips. No model use after the reviewed result. The final live
host check belongs to the worker. No release or confirmation yet.

**Disposition** continue. The overall coordinator should assign a fresh
stage 3 worker, without worker context, on the clean head here. Follow
the [sequence](#sequence), [authority](#independent-owner-authorization),
[admission amendment](../decisions/ADR-0105-qwen-spark-inference.md#separate-post-load-boundaries-on-2026-12-14)
and [candidate handoff](../methods/qwen-spark-inference.md#candidate-handoff).
This is speed selection only. Keep the fourth-stage assignment separate.

- Verify checkout-local imports. Use the isolated environment and
  `report` only from the [v2 procedure](../methods/qwen-spark-inference.md#exp-091-continuation-after-the-host-stop)
  with approved head `e6b01f4a6d1c3f06861e71dcca23f86d203c12ac`.
  That command reconstructs the original EXP-086, EXP-090 and EXP-091
  reports. Never repeat the memory setup, downloads or previous runs.
- Reserve the next available experiment ID first. Read the ordered
  [partition](../../experiments/EXP-091-s3-qwen-spark-replay/preparation.json)
  field `split.speed` for 64 whole IDs. Keep `split.confirmation` (136)
  untouched until one candidate is frozen. Both native modes use the
  same split. `qwen_batch.panel` currently restricts the history map
  to development. Construct a separate verified map for speed from
  the same reproduced source. Preserve the old replay path and keep
  all decisions prospectively registered.
- Reuse the token recorder, exact prompt and output validation, local
  continuation, scheduler traces and standalone worker where compatible.
  Measure actual throughput at 8–256 and justify any 512 attempt. At
  the largest first-turn cap 512 × 11 pooled pages alone is 99 GiB.
  This cannot fit the current budget. Offered concurrency, active rows
  and true token caps differ. Separate instrumentation, guard, startup,
  prefill, decode, warmup, tool, transfer and tail costs. Account for
  settings that change output length. Measure real histories and use
  matched work for a cost comparison where appropriate.
- Freeze the smallest eligible setting reaching at least 95% of the
  best sustainable rate by the reviewed rule. Require fresh evidence
  after changing instrumentation, limits or grouping. Fixed ordinary
  execution cannot justify arbitrary rescheduling. Test reproducibility
  and primary switches on speed IDs and keep ineligible speed controls
  out of the candidate ranking. Do not select by historical answer fit.
- The last verified job is `qwen-spark-replay-v2-ordinary-3` in the
  [ordinary receipts](../../experiments/EXP-091-s3-qwen-spark-replay/results/jobs-ordinary.json).
  Its output digest and reserved bytes can ground a newly registered
  [post-load boundary](../methods/compute.md#post-load-spark-b-round-admission).
  Recheck the live host. The previous boundaries stay spent. Preserve
  both exporters, every job and the private recovery records. Require
  independent pre-use and outcome review and stop on any uncertainty.

## Stage 3 pre-use gate

Fresh OpenAI Codex GPT-6 worker and coordinator. GPT-6.3 Astra xhigh
requested, exact variant and effort unverified. Clean entry
`270804de0c85c8fef72240fb8b03f2086e0252a5` through this registration.
Reserved EXP-092 before building. Confirmed checkout-local imports.
Reproduced the EXP-086, EXP-090 and EXP-091 reports and approval chain
from the isolated environment and saved artifacts. All previous hashes
matched. The read-only host guard found the same two exporters, idle
GPU and memory below the load floor. No mutation or generation.

[Registration](../../experiments/EXP-092-s3-qwen-spark-speed/README.md)
and [method](../methods/qwen-spark-inference.md#speed-measurement).
Preparation SHA-256
`43d1b861fdfb5d54dea75c39fd682e62c71c730c731aebc746ca86b3ef0131b8`.
The full offline routing fixture used only speed histories. It checked
actual shell construction and syntax without live access, Instruct
dispatch and exact history reconstruction, all group capacities and
report replay. Timings and schedules there were test doubles. Historical
outputs without Thinking delimiters exercise the invalid boundary only.
Verified the figure renderer twice on the fixture. 48 focused tests
passed after the new preparation was present. Preserved the original
worker and numerical integration for offline reports.

**Disposition** review. Fresh combined pre-use review of this exact
range, controls, decision, timing and launch path required. After
PASS file the approval privately, run only this registration on Spark-B
and stop on any error. Replay the reports and arrange distinct outcome
review before any handoff. Never use confirmation or start stage 4.

## Stage 3 screening repair

Same worker from clean `08c64d57950f4e5a0da89975b7b5f2ebe1ecaa0b`
through this repair. Initial offline `make check` passed Ruff and
1,886 tests with 35 skips. The [pre-use hold](2026-12-14-review-exp092-pre-use.md)
identified a spurious extension after a failed flexibility, primary
or repeat gate. Require no prior veto before suggesting any additional
small group measurement. Added crossed tests, retaining the equality
trigger for eligible modes and no expansion without stable widths.
Recomputed all 32 descriptive rates from the saved predecessor clocks.
Corrected the sole rounding error in a [pre-use erratum](../../experiments/EXP-092-s3-qwen-spark-speed/README.md#pre-use-erratum)
to preserve the frozen text. Unchanged registration rule, preparation,
worker, transport and admission. No new host activity or measurement.

**Disposition** review. Require fresh targeted re-review of changed
decision risks, historical correction and dependencies on this head.
Use the approved registration only after exact PASS and checks.

## Stage 3 admission stop

Same worker from clean `ba3e9a466c07409ab95b1492f04811a953e9acbc`
through this checkpoint. Offline `make check` passed Ruff and 1,886
tests, 35 skipped. [Fresh pre-use PASS](2026-12-14-review-exp092-pre-use-2.md)
filed before the [initial probe](2026-12-14-exp092-run.md). That
read-only guard stopped before any remote operation beyond inspection.
New check verified absence of both target and marker and unchanged
idle state. No inference or score. Preserve all records.

**Disposition** continue. Build a versioned successor checking the
original unspent remote boundary. Do not reuse v1. Require fresh
pre-use review and keep separate outcome and confirmation gates.

## Stage 3 continuation gate

Same worker from clean `4ad052015c9d5b1101b399665f8a1707cbafe787`
through the [v2 build](../methods/qwen-spark-inference.md#exp-092-recovery-before-remote-admission).
Original workload and guards unchanged. V1 now blocked explicitly.
Replayed previous reports and verified the sole local job intent.
The initial payload rebuilt to 12,555,993 identical bytes, SHA-256
`6cbf6b7dbacd9e7c17d2bc378c0f0ff8c3a372464a9c0d27e7d8d9df16960b35`.
50 focused tests passed, including fake transport, occupied evidence,
and absence replay checks. No further host access or measurement.

**Disposition** review. Obtain fresh continuation review from the
previously approved head through this build, covering the failed
boundary, unchanged workload, admission chain and evidence. Use v2 only
after approval. Preserve the requirement for separate outcome review.

## Stage 3 second guard stop

Same worker from clean `cf91ab55ce6e44fc51d5d7d74964f9bcb1562a02`
through this checkpoint. Offline `make check` passed Ruff and 1,888
tests with 35 skips. [V2 approval](2026-12-14-review-exp092-continuation.md)
filed before the [confirmed recovery and pre-launch stop](2026-12-14-exp092-run.md#v2-confirmed-admission-and-pre-launch-stop).
First attempt's absence verified. No job directory or inference.
V2 marker present, recovery spent. No retry.

**Disposition** continue. Build a successor with separately identified
guards and an initial high-memory requirement without recovery.
Preserve the original workload. Obtain fresh integration and admission
review before use.

## Stage 3 high-memory gate

Same worker from clean `91feed816487f7d3ba8cf21186a4714cdcea76ce`
through the [v3 build](../methods/qwen-spark-inference.md#exp-092-high-memory-start).
Original registration, engine, schedules and measurements unchanged.
Verified the two prior attempts and reconstructed the identical first
payload offline. The first v3 job has no post-load operation.
Require full admission memory, marker presence and job absence, with
distinct idle guard codes and one passive settling period before each
complete sample. No resampling. 111 focused tests passed, including
CPU, GPU, OOM, memory, exporter and earlier exit failures against shell
doubles. No new host access or inference.

**Disposition** review. Fresh pre-use review of the high-memory start,
guard diagnostics, prior records and affected dependencies from the
previous approved head. After PASS and checks run only v3. Stop on
any error and obtain separate fresh outcome review.

## Stage 3 GPU guard stop

Same worker from clean `d40328e2f443b3b8b79a86670ee3ce67d44adaa8`
through this checkpoint. Offline `make check` passed Ruff and 1,902
tests, 35 skipped. [V3 approval](2026-12-14-review-exp092-high.md)
filed before the [first BI wave and GPU guard stop](2026-12-14-exp092-run.md#v3-verified-first-wave-and-gpu-guard-stop).
First load verified. Recovery for the second succeeded. The next
guard stopped before launch. No comparative score or decision.

**Disposition** continue. The coordinator supports a versioned bounded
observation window requiring a final uninterrupted series of zero
utilization, no compute process throughout and immediate rejection of
persistent activity, ambiguous state or any unconfirmed operation.
Version and review first. Never repeat the recorded wave or recovery.

## Stage 3 bounded observation gate

Same worker from clean `448b33761587d41f30e3271078a3f158b871253b`
through the [v4 build](../methods/qwen-spark-inference.md#exp-092-continuation-after-gpu-observation).
Reproduced all earlier reports and stopped-attempt receipts. Verified
the complete immutable v3 opening and matched the ordinary payload
to the stopped admission offline. No comparative rate or decision.
147 focused tests passed, including isolated low utilization, repeated
activity, corrupted identity, compute process and malformed receipt
failures. No further host operation.

**Disposition** review. Fresh pre-use review of changed risks and
dependencies from the prior approved v3 head. Require exact PASS for
the bounded observation, high-only ordinary start, preserved BI wave
and subsequent chain. Stop on any failure and preserve a separate
fresh outcome gate.

## Stage 3 second-turn stop

Same worker from clean `4460e3376da186272d880118b503a8b8077643f3`
through this checkpoint. Offline `make check` passed Ruff and 1,927
tests with 35 skips. [V4 approval](2026-12-14-review-exp092-window.md)
filed before [the remaining initial turns and guard stop](2026-12-14-exp092-run.md#v4-first-turns-complete-and-second-turn-guard-stop).
Separate inspections found no remote marker or job for the next
boundary. No second-turn load, comparative speed or decision.

**Disposition** continue. Verify all openings and partial intent,
require positive evidence of the pre-mutation stop and retain the
same resource and observation rules. No repeat of earlier jobs or
recoveries. Fresh version and independent review before use.

## Stage 3 remaining-turn gate

Same worker from clean `99ffce0fb4002bca32ef5a297adcd5ef1189a6b2`
through the [v5 build](../methods/qwen-spark-inference.md#exp-092-remaining-turns).
148 focused tests passed. Offline reconstruction verified the earlier
reports, the three sealed openings and the exact partial admission
intent. Stopped the fixture before the new live absence check. The
immediate verified BI repeat output is pinned in the [v4 inventory](../../configs/evals/qwen-spark-speed-tail.yaml).
No host access, measurement or comparative analysis in this build.

**Disposition** review. Review changed integration and dependencies
from the approved v4 head, including the evidence for absence of an
operation. Require exact PASS before one v5 invocation. Fresh proof of
absence and all resource guards still apply. No repeated opening or
previous recovery. Stop on failure. Keep the independent outcome gate.

## Stage 3 ordinary probe stop

Same worker from clean `185a96825188355589b7cc535a15dd8b168e9934`
through this checkpoint. Offline `make check` passed Ruff and 1,928
tests with 35 skips. [V5 PASS](2026-12-14-review-exp092-tail.md)
stored before [two second-turn loads and read-only stop](2026-12-14-exp092-run.md#v5-second-turns-and-read-only-stop).
Five successful jobs in total. No comparative analysis. The first
probe for the next ordinary turn rejected two low readings before
admission. Later inspection found no job or marker. Cause unknown.

**Disposition** continue. Reconstruct five immutable loads and the
pending payload, with fresh absence proof and the same admission and
idle requirements. New version and independent review before any
remaining ordinary work. Preserve dependencies for the final stage.

## Stage 3 final ordinary gate

Same worker from clean `aa239bbd151084d1feddfe91c90c79b49e7aea24`
through the [v6 build](../methods/qwen-spark-inference.md#exp-092-final-ordinary-turns).
149 focused tests passed. Offline reconstruction verified all earlier
reports and the complete five jobs. Matched the pending third-turn
payload, SHA-256 `d3c2b3b60351d19f78b811f534d1199191ee03708251d0a235bf5120d5fc0312`,
and stopped the fixture before the new live absence check. [V5 pins](../../configs/evals/qwen-spark-speed-finish.yaml)
include all earlier second-turn clocks, admissions and absence evidence.
No host access or new scores in this build.

**Disposition** review. Require fresh pre-use review of changed
integration risks from the approved v5 head. After PASS run v6 once
only, up to two guarded ordinary loads. No prior launch or admission
may be repeated. Stop on failure. Require a separate outcome review.

## Stage 3 outcome gate

Same worker from clean `9e007c0fbac73f56cc17ae8b251f4f259ff279ba`
through the outcome commit. Offline `make check` at pre-use passed
Ruff and 1,929 tests, 35 skipped. [Prior independent approval](2026-12-14-review-exp092-finish.md)
saved before the [last load, analysis and replay](2026-12-14-exp092-run.md#v6-final-turn-and-decision).
All six original workloads replayed and verified. The separate
post-replay accounting covers raw lengths and disjoint costs only.
Focused speed tests including descriptive accounting passed. Model,
dependencies, image and records retained. No confirmation used.

**Disposition** review. Fresh independent outcome review of
[EXP-092](../../experiments/EXP-092-s3-qwen-spark-speed/README.md#decision)
including the [frozen path](../methods/qwen-spark-inference.md#exp-092-frozen-path),
all execution versions, registered gate, measured and derived clocks,
geometry, plots, evidence and limits. Use offline report commands
only. No more stage 3 inference. Keep the next stage separate.

## Stage 3 closure and next assignment

Same OpenAI Codex GPT-6 stage 3 worker and coordinator, requested
GPT-6.3 Astra xhigh, exact variant and effort unverified. Entry
`270804de0c85c8fef72240fb8b03f2086e0252a5` through the filing of
the [independent outcome review](2026-12-14-review-exp092-outcome.md)
on clean `3dfb3ae788903ac74b2dcee964ff3d01c2c769a0`. Offline
`make check` passed Ruff and 1,930 tests with 35 skips at the outcome.
[EXP-092](../../experiments/EXP-092-s3-qwen-spark-speed/README.md#decision)
records the engineering selection and limits. See the [run ledger](2026-12-14-exp092-run.md)
for every stopped or completed version, evidence pins, timings and
worker-only live verification. No scientific adoption or conclusion
change. No stage 4 launch.

**Disposition** continue. The overall coordinator should assign stage 4
to a fresh worker without inherited worker context from this clean
checkout. Follow the [authority](#independent-owner-authorization),
[sequence](#sequence), [ADR-0105 amendment](../decisions/ADR-0105-qwen-spark-inference.md#separate-post-load-boundaries-on-2026-12-14)
and [candidate handoff](../methods/qwen-spark-inference.md#candidate-handoff).

- Verify checkout-local imports in the dedicated offline environment.
  Follow [the v6 procedure](../methods/qwen-spark-inference.md#exp-092-final-ordinary-turns)
  using **report only**, approved head
  `9e007c0fbac73f56cc17ae8b251f4f259ff279ba`. Verify the figure and
  [complete descriptive account](../methods/qwen-spark-inference.md#offline-descriptive-verification).
  This first replays EXP-086, EXP-090 and EXP-091. No setup, download
  or past execution command is reusable.
- Reserve the next available ID. Preregister one independent confirmation
  per native mode on the 136 ordered whole IDs of `split.confirmation`
  in the [partition](../../experiments/EXP-091-s3-qwen-spark-replay/preparation.json).
  Use all eight arms, a separately verified history map, and the
  [frozen BI path](../methods/qwen-spark-inference.md#exp-092-frozen-path).
  Do not reuse the development or speed history maps as confirmation
  inputs. Check identical repeats, rescheduling against reference,
  decisions, primary action switches and failures prospectively.
  One test per frozen path. No adaptive fallback or new candidate.
- Keep the native 4,096-ID ceiling and separately test the historical
  1,024-ID Instruct ceiling required for the EXP-086 replication.
  Only after the corresponding eligibility gate, replay the full
  4B panel including tools, original grading, individual changes,
  conclusion stability and throughput. Thinking is a separate
  applicability test without a historical counterpart. Respect the
  full-panel hold and avoid equivalence claims. Require independent
  pre-use and outcome review. Adoption remains an owner choice.
- The last verified job `qwen-spark-speed-v6-ordinary-control-2` in
  [jobs](../../experiments/EXP-092-s3-qwen-spark-speed/results/jobs.json)
  has output SHA-256 `c3ce433197baabe1d3845e470347ae8612b4a19b4b0c1ccf2aec8d30d869b8bf`
  and reserved 65,890,418,688 bytes. Current availability was below
  the launch floor at last verification. Use only a newly reviewed
  [post-load boundary](../methods/compute.md#post-load-spark-b-round-admission)
  after rechecking the live host and the full predecessor. Prior
  admissions are spent. Preserve the v4 onward observation window
  and v5 diagnostics, both exporters, host watchdog, OS reserve,
  private records, exact image, offline dependencies and weights.
  Stop and checkpoint on any uncertainty.
- The owner requests retained dependencies and practical guidance by
  actual context length. Document measured widths separately from
  page-budget calculations using the verified layout and
  [observed lengths](../../experiments/EXP-092-s3-qwen-spark-speed/results/resources.json).
  No extra long-context sweep or request generation is implied.

## Stage 4 pre-use gate

Fresh OpenAI Codex GPT-6 stage 4 worker and coordinator. GPT-6.3
Astra xhigh requested, actual variant and effort unverified.
Clean entry `0ec9b0e01fd23ef04f71f88bed94d3f6e736c61f` through
this registration. Reserved EXP-093 before building. Verified
checkout-local imports. The v6 offline report reproduced EXP-086,
EXP-090, EXP-091 and EXP-092. The figure and descriptive account
matched byte for byte. Reviewed prior approvals and the last job.
Read-only guard confirmed unchanged services, GPU idle, 55.56 GiB
available, checked image and complete pinned weight inventory.
No host changes, launch, new scores or recovery.

[Registration](../../experiments/EXP-093-s3-qwen-spark-confirmation/README.md),
[procedure](../methods/qwen-spark-inference.md#one-time-confirmation),
[preparation](../../experiments/EXP-093-s3-qwen-spark-confirmation/preparation.json)
SHA-256 `41dbbce7816637f912fdf7920940bd702dcdb5359a7ace4115370f500313ae62`.
70 focused tests passed. Independently exercised the complete offline
routing, shell syntax, grouping, page guards, tool dispatch and both
reports twice with archived output IDs and test-double schedules,
memory and clocks. The synthetic replay matched the original grade
and trajectory evidence. Instruct answers supplied as Thinking lack
the closing delimiter and correctly triggered the invalid-output veto.
This fixture cannot test real GPU scheduling, Thinking or host timing.

**Disposition** review. Fresh independent pre-use review of the exact
registration, integration, conditional historical path and new
admissions. After PASS run only the reserved confirmation. Require
another reviewer for that outcome and any historical launch. Stop on
failure. No adaptive extension or use of the historical results for
selection. Keep final method and outcome review separate.

## Stage 4 missing-final repair

Same worker from clean `e31d3c6f3c4a68bf8e5078efedff598a39027e7b`
through this change. The first offline `make check` passed Ruff and
1,936 tests, 35 skips. The [pre-use review](2026-12-14-review-exp093-pre-use.md)
identified a missing operational check on an empty public final.
Check the public text after reasoning removal at both gates and in
paired diagnostics. Preserve the original numeric grade, registered
rules, preparation, code for execution, guard and source records.
11 confirmation tests passed, including empty, whitespace, closed
Thinking, nonempty unclear and outside-overlap examples. No admission,
new score or remote action.

**Disposition** review. Fresh targeted review of the changed analysis
and dependencies. Require exact PASS before use. Keep the distinct
outcome and conditional historical release gates.

## Stage 4 confirmation outcome gate

Same worker from clean `8796e8e0b66e35523b00f8de2e6c18f55f6754ae`
through this outcome. Pre-use offline `make check` passed Ruff and
1,941 tests with 35 skips. [Pre-use PASS](2026-12-14-review-exp093-pre-use-2.md)
filed before the [reserved run](2026-12-14-exp093-run.md). All three
gates passed. Reproduced exact report bytes and verified the live
host and evidence. The full historical phase is still closed.

**Disposition** review. Fresh combined reserved outcome and historical
pre-use review, including the [new guarded boundaries](../methods/compute.md#post-load-spark-b-round-admission).
After PASS use the [one-time procedure](../methods/qwen-spark-inference.md#one-time-confirmation)
only for the historical phase, with this outcome head, the previous
approved confirmation head and the [recorded timing pin](2026-12-14-exp093-run.md#reserved-confirmation).
No confirmation relaunch. Stop on any failure and obtain a separate
outcome and method review. No scientific adoption.

## Stage 4 final outcome gate

Same worker from clean `37912b1443d3c309fe60471d3e0becf4ef4dd9f5`
through this result. Confirmation outcome `make check` passed Ruff and
1,941 tests with 35 skips. [Independent combined PASS](2026-12-14-review-exp093-confirm.md)
filed before the only full launch. [Execution and digests](2026-12-14-exp093-run.md#full-historical-replay)
include the final host, GPU and retained dependency checks.
The [registered result](../../experiments/EXP-093-s3-qwen-spark-confirmation/README.md#historical-replication)
preserves the 4B decision with individual changes. No historical
Thinking result, scientific change or adoption.

Reproduced all phase reports offline. Tested both page-capacity tables
against the actual pool using each valid uniform ceiling and rejection
at the next request. The [reusable guide](../methods/qwen-spark-inference.md#reusing-the-offline-4b-setup-in-a-new-study)
separates the fixed continuation control, measured short requests and
calculated longer lengths. The new descriptive scripts only verify
existing records. 14 confirmation tests passed, including the clock
partition and read directions. Verified all installed package versions
against the lock and offline dependency compatibility.

**Disposition** review. Obtain fresh independent final outcome and
method review, including cost, paired switches, plot, guarded launch
evidence, held-out scope, capacity and portability. No live host action
by reviewer. After PASS file the record, run final checks, close this
engineering batch and return the clean branch to the overall coordinator.
Do not reuse any launch, guard authorization or partial evidence.

## Stage 4 reviewed outcome

Same OpenAI Codex GPT-6 stage 4 worker and coordinator from clean
`2cb66c16308bae91797d01b2475985c32f1fa107` through this filing.
[Independent final outcome and method PASS](2026-12-14-review-exp093-outcome.md)
on that head, record SHA-256
`a7b6d867b7326a18dc1ecd7e5cb405c56ac6bd8be8e4a6c0027daa4a08291ab6`.
The reviewer independently reconstructed the historical decision,
switches, timing, admissions, capacity and plot. See the
[execution record](2026-12-14-exp093-run.md#full-historical-replay)
for the handoff digests and final live checks. The reviewed outcome
passed offline `make check` with Ruff and 1,944 tests, 35 skips.

This closes all four engineering stages. No changed result, platform
adoption, renewed authority or further host work. Keep the archived
evidence, offline assets and all spent admission records.

**Disposition** continue only the owner's requested editorial handoff
for agents receiving inference tasks across models. Link the example
without generalizing its numbers. Finish checks and return this
branch to the overall coordinator.

## Stage 4 editorial handoff

Same OpenAI Codex GPT-6 stage 4 worker and coordinator from clean
`201126deffafa0939b751655ba68425606c1f1cf` through this handoff.
The owner requested an entry point for agents given any inference
task, independent of model. The [ADR-0105 navigation addendum](../decisions/ADR-0105-qwen-spark-inference.md#inference-navigation)
updates [AGENTS.md §10](../../AGENTS.md#10-compute-rules). The
[general guide](../methods/inference.md) is linked from the project
README, STATUS, compute procedure, plan and specific Spark example.
It routes by required output, approved platform, model and runtime
identity, length, scheduling, evidence and authority. Preserve prior
comparisons and qualify changed assumptions within the existing rules.
The 4B findings, cache layout and group sizes remain specific to the
[reviewed example](../methods/qwen-spark-inference.md#reusing-the-offline-4b-setup-in-a-new-study).

Editorial navigation under §5. No new gate, numerical integration,
scientific decision, host action, permission or change to frozen
evidence. The [final review](2026-12-14-review-exp093-outcome.md)
and [run digests](2026-12-14-exp093-run.md#full-historical-replay)
still apply. Checked the new links and anchors, staged changes and
whitespace. Final offline `make check` passed Ruff and 1,944 tests,
35 skips.

**Disposition** done. Return the clean branch to the overall
coordinator. Preserve private evidence and the isolated environment.
After any move, verify local imports and [offline replay](../methods/qwen-spark-inference.md#verify-the-completed-exp-093-record).
A future inference task starts with §2 and the general guide under
its own authorization. No GPU work, merge or publication is next.

## Local integration into main

2026-12-14. The owner authorized the local merge and deletion of
the merged Spark branch. OpenAI Codex GPT-6 coordinator, clean
`main` at `ca833292a33e0c50b10be5910d60a894a7d60f84` and clean
`research/qwen-spark-inference` at
`1ae964c1016b823fe5db7bced9096df8cbc9570e` from the preserved H1
`bddad1fb0798e37f35152c76c611c18d85408587`. Keep both parents
in the local merge. The only conflict was STATUS. Retain the
[owner pause](2026-12-14-qwen-reference.md#session-2-owner-update-and-result-handoff)
and the [general inference guide](../methods/inference.md) together.
The registry keeps the original EXP-088 and EXP-089 rows and appends
EXP-090 through EXP-093. No change to the reviewed scientific inputs,
implementations or results from either parent.

The dedicated checkout was relocated before integration. Its offline
environment, imports and complete replay were verified there, including
the [final summary and figures](2026-12-14-exp093-run.md#full-historical-replay).
Retain that checkout detached at the Spark parent for local replay
with its ignored artifacts and isolated environment. Locate it by
the parent hash in `git worktree list --porcelain`. Keep the private
recovery inventory separate. Compared the merged tree with both
parents, verified the EXP-093 summary and review digests, and checked
the staged changes and whitespace. Offline `make check` passed Ruff
and all 1,985 tests on the combined tree. Remove only the merged local
Spark branch after verifying ancestry.

**Disposition** done for local integration. No new launch, access,
publication or change of platform. The reference series remains
paused pending owner direction.
