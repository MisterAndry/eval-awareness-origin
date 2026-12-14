# EXP-092-s3-qwen-spark-speed

**Status:** planned. Pre-registered 2026-12-14.
**Stage** 3, engineering speed selection only under [ADR-0105](../../docs/decisions/ADR-0105-qwen-spark-inference.md).
**Code** pending reviewed head.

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
