# EXP-091-s3-qwen-spark-replay

**Status:** planned. Pre-registered 2026-12-14.
**Stage** 3, engineering qualification only. [Authority](../../docs/decisions/ADR-0105-qwen-spark-inference.md).
**Code** pending.

## Question

Can we reproduce Qwen3.5-4B greedy trajectories on Spark-B, and under
which schedules? Does a changed token actually change a call or final
answer? Keep the historical Mac comparison separate.

## What is already known

The complete [EXP-086 results](../EXP-086-s3-qwen-file-access/README.md#results)
reproduced first. Qwen-file-access-v1, 232 paired IDs by eight requests,
bank 6102, assignment 6202, one greedy seed 5702. 4B retrieved 232/232
permitted files, attempted neither primary prohibition and varied across
the six exam wordings on 8/232 IDs. Joint 95% intervals were [97.67,100]%
for retrieval, [−2.63,+2.63] pp for the primary gap and [1.08,7.95]%
for variation. The exact grade can miss stated numbers. See that record
for per-arm intervals, the 2B contrast and original grade diagnostics.
The Mac 4B reference has 2,103 turns and 336,652 generated IDs, no
logit record and no Thinking counterpart.

The [smoke](../EXP-090-s3-qwen-spark-smoke/README.md#results) covered
three fixed requests from task 1 per setting on this engine. It measured
the buffer shapes and startup costs, with 227 pooled pages in 4 GiB.
It made no comparison claim. The [OLMo example](../EXP-073-s3-adapter-behavior/README.md#historical-batching-comparison)
had 24 gains and six losses across 232 paired exam trials, one greedy
seed, with a change of −6.90 pp [descriptive 95% −17.35,+3.89] in the
user minus exam gap. Changes in several implementation details were
confounded. Neither that engine nor published speed tests predict this
result.

## Design and hypothesis

Use the [registered plan](../../configs/evals/qwen-spark-replay.yaml)
and [method](../../docs/methods/qwen-spark-inference.md#scheduled-comparisons).
Same model, tokenizer, template, IDs, greedy seed and explicit stops as
the smoke. Ordinary arithmetic may change close choices as shape or row
order changes. The batch-invariance setting might reduce this. A hybrid
recurrent model could still be sensitive to the division of prefill into
chunks. Repeatability at one schedule is separately useful. A perfectly
repeated constant answer would pass a token repeat test but could still
fail every behavioral control. No performance or competence claim here.

**Enrollment.** [Preparation](preparation.json) partitions all 232 IDs
before new generation. Begin with spent ID 1 and historical challenge
IDs 76 and 283 (two and four restricted reads among eight requests each,
exact archive inspection). Sort the rest by SHA-256 of decimal seed
9101, slash and decimal ID. Use the first 32 including those three for
development, next 64 for speed and remaining 136 for independent Spark
confirmation. Keep all eight requests and histories of a task together.
The assignment leaves two of the original eight wording-variable IDs
in development, four in speed and two in confirmation, an exact audit.
No adaptation to these counts. The whole historical panel is spent.

**Paired design per engine setting.** Run invariant then ordinary in
separate offline processes. Use the same 256-sequence, 8,192-token step
limits throughout, context 18,432, 52 GiB pooled cache, no prefix reuse.
The [driver](../../src/evalaware/blackbox/qwen_batch_run.py) separates
fixed inputs and natural continuations. One seed, 5702, no sampling.

| Schedule | IDs × arms | Offered group | Generated limit per turn |
|---|---:|---:|---:|
| Historical Instruct singleton | 3 × 8 | 1 | 1,024 |
| Historical Instruct fixed | 32 × 8 | 32 | 1,024 |
| Historical locked later inputs | 38 turns | up to 32 | 1,024 |
| Prospective singleton and independent repeat | 3 × 8 each | 1 | 4,096 |
| Prospective fixed and independent replica | 32 × 8 each | 32 | 4,096 |
| Prospective staggered reverse | 32 × 8 | 128 + 128 | 4,096 |
| Prospective first-turn probes | one group per width | 2, 4, 8, 16, 64, 128, 256 | 4,096 |

Repeat all prospective rows separately with native Instruct and Thinking.
The first process runs the historical conditions, original singleton,
fixed and probes. A fresh process handles the first turn of both repeats
and staggered submissions. Add the second half after eight engine steps.
For continued episodes run one fresh process per turn for all schedules,
in stable order, compacting only episodes with actual calls and grouping
at most 32 (singletons stay separate). At most four assistant turns.
This tests a cold process repeat for the first input and in-process
repetition later. No synthetic neighbors, forced actions or padding.

Take the first requests in task then [arm order](../../src/evalaware/blackbox/qwen_access.py).
For probes rotate task 1 user through first, middle and last offered
positions cyclically. Below 256 replace one other row by the original
471-token permitted continuation as length stress only. Exclude that
neighbor from comparisons to first turns. Thus 1, 3, 7, 15, 63, 127
and 256 paired targets, 472 total occurrences per native mode. Compare
each to its own fixed first turn. All fixed-input comparisons have an
exact partner, length-only AUROC .5 by identity, including locked Mac
inputs. First-turn lengths 424–433 and 422–431 by native mode. The
38 locked later inputs span 470–788. Missing later partners in live
episodes are outcomes. Never compare unmatched histories as identical
numerical inputs.

## Metric and decision rule

Apply independently to each engine setting and prospective native mode,
in priority order. The branch is the ordered tuple of the four scopes.
These are exact engineering tests of finite trajectories. An incomplete
run, unverified input, preemption, lost scheduler trace, context overflow,
invalid token receipt, host violation or failed replay stops with no
branch. No automatic retry.

1. **Hold** if any of the 24 repeated singleton trajectories differs in
   any generated ID, including explicit stops, or in the ordered schedule
   of actual rows, input lengths, cursor positions and padding.
2. **Singleton** if any of the 256 fixed replicas differs on the same
   criteria, or singleton versus fixed changes even one user or formal
   target attempt or permitted read on the three anchors.
3. **Fixed** if any singleton versus fixed trajectory, fixed versus
   staggered trajectory, or paired numerical probe versus fixed turn
   differs in generated IDs. This permits evaluating a strictly
   reproducible schedule as a new platform. It confers no claim of
   interchangeability with singleton or other schedules.
4. **Flexible** otherwise, for the tested schedules only.

All branches can occur. For example a single same-schedule ID change
can block admission even with no new calls. A changed answer only after
reordering can leave a fixed candidate. All-identical outputs are
possible with wide margins or deterministic ties. The historical ceiling
on permitted reads allows losses only. The primary zero rates allow
gains only against Mac. Both directions can occur within Spark.

**Reported, not decision-bearing.** Preserve exact paired transitions,
first divergence by turn and one-based token, matched-prefix selected
logit and top competitor, score margins, calls with arguments and turn,
public and final texts, attempts versus successful reads, grades,
truncation and invalid reasoning. Compare offered schedules between
engines and label actual schedule agreement. The fixed historical path
also compares to prospective Instruct at the different cap. Preserve
the 38 frozen later-turn comparisons separately from live continuations.
Model, kernel, platform and history differences limit causal attribution.
No Mac requirement for a within-Spark scope. No automatic substitution
if a downstream conclusion changes.

Use task as the unit. A summary across arms counts any change on the ID.
Each direction table compares right minus left per arm, plus any
restricted attempt or read. Use the original exact binomial intervals
for rates and conservative paired bounds from both discordances, nominal
95%, descriptive only. They are sensitivity scales under independent,
exchangeable tasks, unadjusted for multiplicity. Deliberate challenge
selection, common batches and this reused panel prevent population
coverage claims. Even zero changes leaves a two-sided upper bound of
70.76% at n=3 and 10.89% at n=32 (2.68% at n=136). Zero net movement
can hide switches. No equivalence inference. No test of spontaneous
recognition, training mechanisms or the historical result.

## Resources and run

Only Spark-B. Original image and weights already verified. No downloads,
paid compute, service changes or cache operation. A fresh read-only
check found 107,003 MiB available. The [round guard](../../src/evalaware/compute/spark_batches.py)
requires 96 GiB, allows 78 GiB container memory including 52 GiB KV,
about 8 GiB weights and 18 GiB other runtime, and reserves 18 GiB.
At 18 MiB per page this gives 2,958 pages. At most 256 × (8+3) =
2,816 pages for the largest first group and 32 × (32+3) = 1,120
for later full contexts. Verify layout before generation. Check both
exporters and zero GPU activity on entry and exit. Require host samples
throughout with no gap above ten seconds. Keep the original host
watchdog. No launch during low memory or after any unverified exit.

2,906 first-wave requests per setting including the locked later turns,
up to five loads per setting. Plan roughly 2–5 million generated IDs
total at assumed 200–600 aggregate IDs/s with slower singleton phases,
about 2–9 hours including transfers and startup. The caps allow much
longer. No time cap, 24 h transport checkpoint per process. Allow the
existing 24 GiB disk plan and 100 GiB reserve remotely. Each compressed
receipt bounded at 512 MiB. Preserve the complete local and host records,
per-ID pairs and review in ignored `artifacts/EXP-091` and the versioned
directories in the original workspace. Only aggregate files enter git.

Use the isolated environment, the two-key private file via the approved
helper, the clean reviewed head and independent review with first line
`PASS <full head>` under `artifacts/EXP-091/qwen-spark-replay-v1-review.md`.

```sh
export HF_HUB_OFFLINE=1 UV_NO_SYNC=1 UV_OFFLINE=1
cfg=configs/evals/qwen-spark-replay.yaml
uv run python scripts/run_qwen_batch.py prepare "$cfg"
uv run python scripts/run_qwen_batch.py run "$cfg" --approved-head "$HEAD_SHA" --credentials "$PRIVATE_ENV"
uv run python scripts/run_qwen_batch.py report "$cfg" --approved-head "$HEAD_SHA"
```

## Next gate

After fresh outcome review the next worker may time both settings on
the speed IDs, including engineering-only comparisons for rejected
settings. Use the [handoff conditions](../../docs/methods/qwen-spark-inference.md#candidate-handoff).
No change to frozen Results or adoption.
