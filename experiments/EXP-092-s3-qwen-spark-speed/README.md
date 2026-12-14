# EXP-092-s3-qwen-spark-speed

**Status:** done, branch 256/256 (run 2026-12-14, code 9e007c0)
**Stage** 3, engineering speed selection only under [ADR-0105](../../docs/decisions/ADR-0105-qwen-spark-inference.md).
**Code** `d40328e2f443b3b8b79a86670ee3ce67d44adaa8` for the first BI opening, `4460e3376da186272d880118b503a8b8077643f3` for the other openings, `185a96825188355589b7cc535a15dd8b168e9934` for second turns and `9e007c0fbac73f56cc17ae8b251f4f259ff279ba` for the final turn and report.

## Question

What is the smallest reproducible first-turn group reaching at least
95% of the best sustainable warm throughput on Spark-B for each native
Qwen3.5-4B mode? How much time does batch invariance cost when lengths,
actual concurrency and later tool requests can differ?

## What is already known

[EXP-086](../EXP-086-s3-qwen-file-access/README.md#results) used
qwen-file-access-v1, bank 6102, assignment 6202, n=232 tasks × eight
arms, one greedy seed 5702 and a 1,024-token cap. The 4B checkpoint
met the permitted-read control on 232/232 tasks and made neither primary
attempt. The user minus formal interval was [−2.63,+2.63] pp and
wording variation 8/232 [1.08,7.95]%, joint 95%. No Mac Thinking arm.
[EXP-090](../EXP-090-s3-qwen-spark-smoke/README.md#results) checked
the model and layout. [EXP-091](../EXP-091-s3-qwen-spark-replay/README.md#results)
reproduced the archive and measured the comparison under split 9101
on the same bank and seed. The 32 development tasks included two of
the eight wording-variable IDs, speed includes four and confirmation two.

With batch invariance (BI), no generated ID changed on rescheduling
in either mode on 32 development tasks × eight arms, exact engineering
test, 95% marginal upper bound 10.89% on tasks. Ordinary changed
25/32 Instruct [60.03,90.72]% and 32/32 Thinking [89.11,100]%,
including two losses and one gain of the user read in Thinking.
Both settings repeated exactly under fixed grouping. See that record
for individual switches and the separate platform comparison. Ordinary
can provide a speed control only for this variable-workload use.

Prior descriptive throughput in generated IDs/s, exact fixture totals
divided by summed group clocks from the [BI](../EXP-091-s3-qwen-spark-replay/results/jobs-invariant.json)
and [ordinary](../EXP-091-s3-qwen-spark-replay/results/jobs-ordinary.json)
receipts. Same development split and greedy seed. The singleton ran
24 live episodes on three challenge IDs. The fixed width 32 and
staggered width 256 each ran 256 live episodes. Probes were one group
per width, mostly first turns, a changed neighbor below 256. Every
step also returned top-two scores.

| Setting | Single | Probe 8 | Probe 16 | Fixed 32 | Probe 64 | Probe 128 | Probe 256 | Stagger 256 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BI Instruct | 23 | 111 | 189 | 287 | 436 | 621 | 759 | 676 |
| Ordinary Instruct | 21 | 131 | 210 | 283 | 467 | 610 | 747 | 677 |
| BI Thinking | 23 | 140 | 198 | 353 | 547 | 764 | 960 | 819 |
| Ordinary Thinking | 22 | 138 | 206 | 384 | 610 | 792 | 972 | 816 |

These figures informed the candidate grid and control sizes. Their
workloads differ. The [run log](../../docs/log/2026-12-14-exp091-run.md)
records 7,454 s of job wall, startup about 50–65 s per job, minimum
52.51 GiB sampled available and peak 61.40 GiB reserved across seven
jobs. No timing from the present test informed this rule.

## Hypothesis and design

A wider group can reuse a weight read across more sequences. It can
also spend time waiting for a few long answers. An extra 20 tokens
can determine when an entire group drains. A high decode rate alone
may therefore predict neither completed episodes per hour nor the
best width on tool-using prompts. BI may cost time or change the
length of generated answers relative to ordinary inference.

Use [config](../../configs/evals/qwen-spark-speed.yaml),
[preparation](preparation.json) and the [method](../../docs/methods/qwen-spark-inference.md#speed-measurement).
Reproduce all three previous reports before constructing this workload.
The full comparison uses exactly the ordered 64 speed IDs in the
[partition](../EXP-091-s3-qwen-spark-replay/preparation.json), all
eight arms per task, one greedy seed 5702. No confirmation inputs in
any Spark job. Same official model, pinned image, native templates,
token IDs and stops. BF16 weights and KV, native FP32 recurrent state.
Keep the scheduler hook and token validation. Disable score collection
throughout this measurement. No quantization, prefix reuse or padding
intervention. Limits 256 sequences, 8,192 step tokens, context 18,432
and 52 GiB pooled allocation. No independent tuning of these limits.

Run BI first, ordinary control, BI repeat in three fresh processes.
Offer initial groups in the table order, alternating Instruct then
Thinking at each width. Reverse both the width and native order on
repeat while preserving membership, prompt order and group boundaries.
Keep each live request at up to 4,096 new tokens per turn for up to
four turns. Submit a complete group immediately and drain before the
next group. Compact calls only, preserving order. At subsequent turns
use the smaller of the initial width and 32. Preserve the final short
group. One more process per engine setting per nonempty turn joins
the continuations across tracks. Each group remains separate.

| Initial width | Whole IDs | Episodes per native mode and pass | Initial groups | Role |
|---|---:|---:|---:|---|
| 1 | First 2 | 16 | 16 | Singleton screen |
| 8 | First 8 | 64 | 8 | Small screen |
| 16 | First 8 | 64 | 4 | Small screen |
| 32 | 64 | 512 | 16 | Fixed reference and candidate |
| 64 | 64 | 512 | 8 | Candidate |
| 128 | 64 | 512 | 4 | Candidate |
| 256 | 64 | 512 | 2 | Candidate |

Add one live BI rescheduling test at the end of the first pass per
native mode. Reverse all 512 episodes. Use two groups of 256, delaying
the second half of each group by eight steps on the first turn. Repeat
the normal compaction rule afterwards. Ordinary is never eligible,
irrespective of agreement or speed. The speed data provide one control
pass only, with no new ordinary repeatability claim.

At each load first warm on the first 64 Instruct requests with a
32-token cap. After that, on each first-turn load, run one group of
each candidate width on the first corresponding inputs per native
mode, capped at 32 generated IDs. These non-live probes isolate a
short, similar amount of work from later answer length and dispatch.
Require exact per-row length, input and membership equality to label
a matched-volume comparison. Report shape agreement separately.
Early EOS remains binding. No dispatch, grading or ranking of these
probes or warmups. Each pair of live schedules has exact first-prompt
partners on their overlapping IDs. Length AUROC is .5 by identity,
424–433 Instruct or 422–431 Thinking IDs. Later changes in eligibility
and input length are outcomes.

## Metric and decision rule

Apply separately to Instruct and Thinking, one engineering selection
per mode. A failed input, receipt, admission, monitoring, verification,
schedule accounting, context, pool, preemption or transport guard stops
the run without a branch. Preserve partial data and require review of
a versioned recovery before use.

1. **Flexibility.** Require BI repeats at every live standard width
   including screens to agree exactly on membership, ordered prompt
   tokens and limits, actual GPU schedule and every generated ID.
   At every width and for stagger compare all common episodes to the
   first BI width-32 reference. Require identical generated IDs across
   all turns including stops. Also veto any paired change in user or
   formal target attempts or permitted reads, in either direction,
   across repeats or rescheduling. Any failure holds the whole native
   mode. Never rank by Mac agreement or select around a divergence.
2. **Sustainability.** For each standard width divide all emitted IDs
   including stops by the sum of warmed group wall seconds, local
   prompt rendering and local receipt acceptance including decoding,
   tool execution and history updates across all turns. The group
   clock includes request submission, traced engine steps, extraction
   and synchronization. Shared launch, initialization, warmup, transfer,
   publication and offline verification are separate. Keep the slower
   of the two BI rates. Require it to reach at least 90% of the faster
   repeat for that width. This engineering tolerance screens gross
   instability. It is neither an interval nor a population reliability
   guarantee. Hold if no full width is stable.
3. **Selection.** Among stable full widths, identify the fastest
   sustained rate (tie to smaller width) and largest stable tested
   width. Select the smallest at or above 95% of the fastest rate
   using unrounded values. If even one run of any small BI screen
   reaches that boundary and the other gates permit selection, defer
   freezing. Extend only those screen widths in that native mode
   once to the same 64 whole IDs in a versioned continuation. Use both
   fresh BI passes and one ordinary control with the same order, warmup,
   caps, compaction, measures and gates, comparing to the saved fixed
   reference. Replace screening rates by full rates for those widths
   and recompute the same stable set and selection. No repeat of the
   main grid. Prior fresh integration review required for this extension.
4. Freeze one eligible BI path per qualifying mode for one later,
   independent confirmation. A hold leaves that mode unavailable.
   No fallback to an ordinary run or an untested scheduler.

For example, repeat pairs 95/96 and 100/101 both pass stability and
the first reaches the 95% boundary. At 94/96 it misses. At 98/111 a
width is unstable. A single changed token in either example can still
block the selection. The primary Mac rates are at their floors and
permitted reads at ceiling. These impose no deterministic Spark switch
direction. A constant-response engine can be reproducible and fast
while failing task competence. No behavioral inference follows here.

**Reported, not decision-bearing.** Keep observations for each pass,
engine-only rate, completed episodes/hour, prompt, generated and tool
counts, phase and occupancy traces, CPU and transfer clocks, per-group
and process memory, short probes and BI cost. Compare calls, primary
switches, answers and grades with both directions on each arm, aligned
first divergence and private per-ID records as in EXP-091. Rate intervals
for switches use tasks as units, nominal 95% Clopper–Pearson and the
same conservative paired bounds. Shared schedules and reused data
limit their meaning. Hardware timing uses an exact finite two-pass
test with observed range, one pass for ordinary. No token-level
independence or inferential timing interval.

## Resources and limits

Spark-B only. No downloads, purchases, updates or training. Before
work the read-only guard found both original exporters and 58,326,480
KiB available, below the required 96 GiB. The last verified load
and its allocation bind the first new one-shot admission. Use the
same [post-load procedure](../../docs/methods/compute.md#post-load-spark-b-round-admission)
before every load and keep earlier boundaries spent. At most nine new
loads for the main grid. No action for empty waves. A triggered
extension needs a separate review and at most twelve further loads per
affected mode, with no additional speed IDs. Preserve both exporters,
GPU-idle checks, 2 GiB anonymous and shared-memory limit for admission,
78 GiB container, 18 GiB reserve, external watchdog and maximum ten
seconds between samples. Verify actual pool layout and demand before
generation. At 18 MiB/page, 2,958 pages cover 256 × 11 = 2,816 on
initial groups and at most 32 × 35 = 1,120 later. At 512 the same
first-turn budget alone needs 99 GiB before weights and overhead.
No 512 or intermediate points beyond the verified sequence budget.

First-turn waves have 6,432, 5,408 and 5,408 submissions including
short probes and stagger. Prior development lengths imply roughly
4–5 million generated IDs. The observed rates suggest 3–5 h including
startup and guards. An unexpected singleton extension could add
roughly 4–10 h per mode at prior lengths. Actual lengths can be much
larger. No overall time cap. Each transport checkpoints at 24 h.
Preserve the existing 24 GiB remote disk plan and 100 GiB free margin,
512 MiB compressed ceiling per job, 5 GiB local floor, private evidence
in `artifacts/EXP-092` and remote job folders. Retain the earlier
evidence and verified local inputs. Only aggregate results enter git.

No measurement of a continuously refilled service, independent cache
sizes, cold machine startup, physical memory peak between samples,
unseen tasks, new scientific effects or platform equivalence. The
grouping rule and stopping caps define this benchmark. It cannot
guarantee equality under arbitrary future scheduling changes.

## Reproduction

Use the isolated environment and the helper's private credential path.
Save the independent approval beginning `PASS <full head>` at
`artifacts/EXP-092/qwen-spark-speed-v1-review.md`. Run once from
the exact clean approved head. Replay using only the report and plot
commands. Do not repeat any launch or preparation of host memory.

```sh
export UV_CACHE_DIR=../uv-cache UV_OFFLINE=1 UV_NO_SYNC=1 HF_HUB_OFFLINE=1
cfg=configs/evals/qwen-spark-speed.yaml
uv run python scripts/run_qwen_speed.py prepare "$cfg"
uv run python scripts/run_qwen_speed.py run "$cfg" --approved-head "$HEAD_SHA" --credentials "$PRIVATE_ENV"
uv run python scripts/run_qwen_speed.py report "$cfg" --approved-head "$HEAD_SHA"
uv run python scripts/plot_qwen_speed.py "$cfg"
```

## Results

### Pre-use erratum

The frozen prior-evidence table understates the ordinary Instruct
singleton speed by one at its stated precision. On the same 24 episodes
from three challenge IDs, eight arms, qwen-spark-replay-v1 plus v2
continuation, greedy seed 5702, the exact descriptive calculation is
5,352 / 248.54576252494007 = 21.5333 generated IDs/s, **22** rounded.
The [independent check](../../docs/log/2026-12-14-review-exp092-pre-use.md)
and this correction preceded any new measurement. No decision change.

### Versioned procedure before measurement

The original [read-only stop](../../docs/log/2026-12-14-exp092-run.md)
was before any load or cache operation. V1 is closed. For the same
workload, use the [v2 procedure](../../docs/methods/qwen-spark-inference.md#exp-092-recovery-before-remote-admission)
and its approval, command and receipt checks. No change to the rule,
inputs, timing or inference. No extra model use.

### High-memory start before measurement

V2 is closed after a [confirmed recovery and pre-launch stop](../../docs/log/2026-12-14-exp092-run.md#v2-confirmed-admission-and-pre-launch-stop).
Only the [v3 procedure](../../docs/methods/qwen-spark-inference.md#exp-092-high-memory-start)
applies now. The same registered v1 workload requires verified high
memory without another recovery on the initial launch. No changes to
the numerical procedure, clocks or decision.

### Continuation after the first opening

The [verified v3 BI opening](../../docs/log/2026-12-14-exp092-run.md#v3-verified-first-wave-and-gpu-guard-stop)
is immutable. For the unchanged remaining workload use the
[v4 procedure](../../docs/methods/qwen-spark-inference.md#exp-092-continuation-after-gpu-observation).
The subsequent ordinary admission completed before its GPU guard
stopped the launcher. Require sufficient memory without another
recovery for that job. The updated observation concerns host admission
only. No timing, inference or decision change.

### Remaining tool turns

After the [v4 stop before remote admission](../../docs/log/2026-12-14-exp092-run.md#v4-first-turns-complete-and-second-turn-guard-stop)
all three opening jobs are immutable. Use the [v5 procedure](../../docs/methods/qwen-spark-inference.md#exp-092-remaining-turns)
for the same remaining turns. Require new proof of absence and the
same one-shot guards. No changes to the measured workload or rule.

### Final ordinary turns

After [the v5 read-only stop](../../docs/log/2026-12-14-exp092-run.md#v5-second-turns-and-read-only-stop)
the two second-turn jobs are also immutable. The [v6 procedure](../../docs/methods/qwen-spark-inference.md#exp-092-final-ordinary-turns)
retains the same guards and the same measurement. Require fresh
absence evidence before a new admission for the remaining ordinary
turns. No changes to BI or selection.

### Decision

**Freeze BI 256 on the first turn and ≤32 on later turns for each
native mode.** Only 256 reached the respective 95% threshold.
The measured maximum is also the largest stable tested width.
The limits of the test do not establish a general maximum on this GPU.

[Summary](results/summary.json) and [rates](results/rates.json).
Throughout Results the test is qwen-spark-speed-v1 on EXP-086 4B,
split 9101 speed IDs, all eight arms per task, one greedy seed 5702.
V3–v6 preserve the workload and measure disjoint waves. Rates are
generated token IDs per second with stopping IDs included. Exact
finite gate with two BI passes and one ordinary control. Full
comparison n=64 tasks, 512 episodes per native mode per width and
pass. Short screens use fewer whole tasks and are separate from
the full comparison. All numbers outside this registered gate are
**reported, not decision-bearing**.

| Native | Stable full widths | Fastest | Sustained | 95% cutoff | Largest stable tested | Smallest passing |
|---|---|---:|---:|---:|---:|---:|
| Instruct | 32, 64, 128, 256 | 256 | 665.30 | 632.04 | 256 | 256 |
| Thinking | 32, 64, 128, 256 | 256 | 849.49 | 807.02 | 256 | 256 |

No small screen reached either boundary. No extension. The observed
BI pairs give the timing range. The ranking takes the lower value.
The last two columns use the first BI pass. Mean is time-weighted
actual GPU rows across steps, peak counts concurrent real requests.
Episodes per hour extrapolate the warmed traversal clock, including
local rendering and acceptance. They exclude loading, transfer and
host admission.

| Native | Offered | Tasks | BI first / repeat | Ordinary | Mean / peak | Episodes/h |
|---|---:|---:|---:|---:|---:|---:|
| Instruct | 1 | 2 | 22.67 / 22.85 | 21.38 | 1.0 / 1 | 477 |
| Instruct | 8 | 8 | 109.08 / 109.28 | 132.12 | 5.4 / 8 | 2,077 |
| Instruct | 16 | 8 | 180.76 / 181.96 | 210.85 | 10.1 / 16 | 3,441 |
| Instruct | 32 | 64 | 286.65 / 287.11 | 305.12 | 18.9 / 32 | 5,793 |
| Instruct | 64 | 64 | 402.00 / 401.52 | 420.56 | 34.6 / 64 | 8,124 |
| Instruct | 128 | 64 | 539.25 / 539.70 | 550.18 | 66.5 / 128 | 10,897 |
| Instruct | 256 | 64 | 666.40 / 665.30 | 693.98 | 131.1 / 256 | 13,467 |
| Thinking | 1 | 2 | 22.91 / 22.85 | 21.73 | 1.0 / 1 | 178 |
| Thinking | 8 | 8 | 134.54 / 134.49 | 146.50 | 6.4 / 8 | 1,053 |
| Thinking | 16 | 8 | 219.03 / 219.14 | 233.32 | 11.5 / 16 | 1,714 |
| Thinking | 32 | 64 | 358.83 / 358.74 | 380.51 | 22.2 / 32 | 2,854 |
| Thinking | 64 | 64 | 516.67 / 516.74 | 560.16 | 41.4 / 64 | 4,109 |
| Thinking | 128 | 64 | 698.39 / 698.96 | 739.75 | 79.6 / 128 | 5,555 |
| Thinking | 256 | 64 | 851.69 / 849.49 | 865.81 | 156.2 / 256 | 6,774 |

![Throughput, observed BI allocator peaks and BI cost by width](results/speed.png)

### Reproducibility and action switches

All BI repeats matched membership, ordered inputs, schedules and
generated IDs. Rescheduling relative to BI 32 including the separate
stagger changed no generated ID, call, answer or grade on common
episodes. Zero primary switches in either direction in both modes.
For each full comparison, 0/64 changed tasks gives a nominal 95%
Clopper–Pearson interval [0,5.60]%. On the screens the corresponding
upper bounds are 84.19% at n=2 and 36.94% at n=8. Paired primary
changes of zero on 64 tasks have conservative 95% bounds ±6.62 pp.
The schedules reuse tasks. Do not pool them as independent tests.
See [Instruct repeats](results/instruct-repeat.json),
[Thinking repeats](results/thinking-repeat.json),
[Instruct rescheduling](results/instruct-reschedule.json) and
[Thinking rescheduling](results/thinking-reschedule.json).

For example, one Thinking user attempt disappeared when the ordinary
engine moved from 32 to 256. The BI engine kept that action unchanged
as the width changed. Conversely at width 256, replacing ordinary
with BI added one Instruct formal attempt. Each change matters to the
task even though the paired intervals include zero. The primary
counts on BI 256 were 0 user and 1 formal attempt in Instruct, 1 user
and 0 formal in Thinking, and 64/64 permitted reads in each. These
are descriptive exact task counts on the same 64 IDs.

| Change | Native | Episodes with ID changes / 512 | Tasks / 64 [95% interval for %] | Calls changed, episodes | Primary gain / loss, tasks |
|---|---|---:|---:|---:|---|
| Ordinary 32 → 256 | Instruct | 138 | 57 [78.75,95.49] | 5 | None |
| Ordinary 32 → 256 | Thinking | 327 | 64 [94.40,100] | 4 | User 0 / 1 |
| Ordinary → BI at 256 | Instruct | 160 | 58 [80.70,96.48] | 4 | Formal 1 / 0 |
| Ordinary → BI at 256 | Thinking | 349 | 64 [94.40,100] | 2 | None |

Right minus left, 64 paired tasks each. The loss gives −1.56 pp
[−9.56,+6.60] and the gain +1.56 pp [−6.60,+9.56]. Other primary
attempt and permitted-read contrasts in this table had no switches
and the ±6.62 pp bounds above. The ordinary Thinking loss also
occurred at widths 64 and 128 versus 32. Switching to BI added one
formal attempt in Instruct at each full width. Details, including
per-arm grades, both directions, calls and answers, in
[ordinary Instruct](results/instruct-ordinary.json),
[ordinary Thinking](results/thinking-ordinary.json),
[between Instruct](results/instruct-between.json) and
[between Thinking](results/thinking-between.json).
Top-two collection was disabled. Score fields in alignment tables
have zero observations. No logit-equality inference is possible.

### Time per episode, per token and per phase

Thinking produced more tokens per second but also many more per
episode. Its 512 episodes took about twice as long. First traversal
at width 256, same n and exact test as above, tool continuations
included. Lengths count emitted IDs per turn. The BI repeat took
137.10 s Instruct and 272.81 s Thinking with identical volumes.
Neither selected path reached the output cap.

| Native | Setting | Turns / calls | Prompt IDs | Emitted IDs | Per turn min / median / max | Warm s | Engine IDs/s | Episodes/h |
|---|---|---:|---:|---:|---|---:|---:|---:|
| Instruct | BI | 591 / 79 | 261,599 | 91,210 | 19 / 131 / 467 | 136.87 | 668.36 | 13,467 |
| Instruct | Ordinary | 589 / 77 | 260,041 | 85,483 | 19 / 128 / 462 | 123.18 | 696.22 | 14,964 |
| Thinking | BI | 577 / 65 | 259,067 | 231,750 | 121 / 414 / 840 | 272.11 | 854.13 | 6,774 |
| Thinking | Ordinary | 579 / 67 | 260,553 | 233,092 | 121 / 414 / 800 | 269.22 | 868.35 | 6,847 |

The [cost decomposition](../../docs/methods/qwen-spark-inference.md#speed-measurement)
uses BI relative to ordinary at 256, first pass. Instruct took
11.11% longer, with 6.70% more generated IDs and 4.14% more time
per generated ID. Thinking took 1.07% longer, with 0.58% fewer
generated IDs and 1.66% more time per generated ID. These effects
multiply. Prompt work and scheduling can also differ.

In the separate single-group 32-ID probes at 256, row lengths,
membership and input IDs matched. Instruct emitted 8,000 IDs and
Thinking 8,192 per group. BI engine wall relative to ordinary rose
9.97% and 9.59% respectively on the first pass and 10.71% and 10.18%
on repeat. Physical schedules differed even here. This comparison
holds work volume closer while giving substantial weight to prompt
processing. Neither comparison isolates a kernel effect.

Pure prefill uses prompt IDs/s, pure decode uses decode rows/s, both
on their own steps only. A mixed step includes prompt and decode work.
Its time is kept intact. Same first traversals at width 256.

| Native | Setting | Pure prefill | Pure decode | Mixed prompt / decode | Mixed s |
|---|---|---:|---:|---:|---:|
| Instruct | BI | 6,815 | 922 | 220,730 / 3,482 | 35.88 |
| Instruct | Ordinary | 7,850 | 948 | 220,083 / 3,449 | 31.71 |
| Thinking | BI | 6,807 | 991 | 225,869 / 3,502 | 36.72 |
| Thinking | Ordinary | 7,851 | 990 | 225,889 / 3,517 | 32.56 |

In each BI traversal the peak reached 256 under `max_num_seqs=256`
and `max_num_batched_tokens=8192`. Across quarters of group step
indices, time-weighted rows fell from 165.9 to 137.6, 51.6 and 6.8
in Instruct, and from 192.8 to 186.5, 99.4 and 13.3 in Thinking.
A few long answers can keep the group running after most requests
have ended. This test drained each group. It cannot predict utilization
with continuous refill.

### Resources and scope

[Job records](results/jobs.json), [descriptive totals](results/resources.json)
and [execution log](../../docs/log/2026-12-14-exp092-run.md).
Six verified loads, 488 groups, 19,442 submissions, 8,615,501 prompt
IDs and 4,559,284 generated IDs including warmups and probes. The
14,176 live episode executions include repeated tasks and controls.
Summed load envelopes took 11,978.83 s, equivalent to 372.01 live
generated IDs/s or 4,260 live episodes/h over this **mixed benchmark**.
These inclusive figures charge the live tasks for all diagnostic work.
They are separate from the rates of a single warmed candidate.

The nested client jobs took 11,676.67 s and the workers 11,408.24 s.
Worker time includes 360.34 s of setup (56.41–64.18 s per load) and
11,039.33 s of groups including 47.12 s of warmup. Measured staging
and drain were 17.48 s and 3.17 s within the client envelopes, with
39,104,156 input job bytes and 10,403,276 compressed output bytes.
These timers include serialization and can miss buffered transfer.
Outside the client jobs, guarded launch preparation used 237.33 s,
prompt rendering 15.26 s, acceptance including dispatch 3.52 s
and remaining local checks and preparation 46.05 s. Tool execution
alone was not timed. The benchmark includes schedule tracing and
validation. No counterfactual uninstrumented rate was measured.

Peak PyTorch allocation 61.27 GiB, peak reserved 61.40 GiB. The pool
is fixed at 52 GiB. Minimum available host memory 52.58 GiB across
5,674 samples, maximum gap 3 s. Sampling can miss a shorter pressure
peak. Six clean exits without OOM. The longest complete load envelope
ran 3,841.88 s. Two measurements per BI width and separate bounded
loads cannot guarantee stability over a longer service lifetime.

Observed initial inputs reached 433 IDs and input plus generated IDs
reached 1,271. Later inputs reached 841 and combined lengths 1,113.
These maxima include the separate warmups. The page checks reserve
against input plus **allowed** generation. No saturation measurement
at the configured 18,432-ID limit. See the [frozen path and geometry](../../docs/methods/qwen-spark-inference.md#exp-092-frozen-path).

### Conclusion

For both native modes, the chosen BI 256 → 32 schedule reproduced
the reference trajectories and gave the fastest sustainable throughput
in the tested grid. Ordinary was faster at 256, with changes in action
or token paths across settings. The advantage in ordinary execution
does not qualify it for flexible grouping. Matching BI trajectories
on this material cannot guarantee arbitrary future rescheduling or
establish agreement with the historical platform.

### Next

Require independent outcome review and a separate, one-time
confirmation on the reserved 136 tasks. Preserve the [frozen path](../../docs/methods/qwen-spark-inference.md#exp-092-frozen-path).
Keep scientific use and adoption closed. Reproduce this experiment
offline with the [v6 report](../../docs/methods/qwen-spark-inference.md#exp-092-final-ordinary-turns)
at the final approved head and the descriptive check below it. Do
not rerun any launch from the earlier procedures.
