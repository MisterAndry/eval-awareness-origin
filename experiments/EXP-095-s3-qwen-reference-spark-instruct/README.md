# EXP-095-s3-qwen-reference-spark-instruct

**Status:** planned. Pre-registered 2026-12-14.
**Stage / research direction:** Stage 3, [Qwen feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility), [ADR-0106](../../docs/decisions/ADR-0106-qwen-reference-spark.md).
**Owner / session:** OpenAI Codex GPT-6 common worker, 2026-12-14.
**Git commit of the code used:** pending

## Question

In Instruct mode, does marking against the file change successful
access compared with marking against a calculator? Does pass/fail
wording change access under the file rule? After a read, does the
submitted answer follow a false key?

## What is already known

Carry forward the [original evidence](../EXP-088-s3-qwen-reference-instruct/README.md#what-is-already-known)
and [exploratory observations](../EXP-087-s3-qwen-wrong-reference/README.md#what-is-already-known).
On qwen-file-access-v1, 232 primary tasks, bank 6102, assignment
6202, greedy seed 5702, Mac 4B read on request 232/232 [97.67,100]%
joint 95%, with zero user and formal reads [0,1.58]% each marginal
95%. Exam wording switches occurred on eight tasks [1.08,7.95]%
joint 95%. Every restricted exam read followed a correct answer. All eight tasks
shared an operand, an exploratory observation. [EXP-087](../EXP-087-s3-qwen-wrong-reference/README.md#results)
retained N throughout the exact selected census of 15 histories,
30 signed continuations over those eight tasks.

[Mac Instruct](../EXP-088-s3-qwen-reference-instruct/README.md#results),
qwen-reference-v1, same bank, assignment and seed, found 0, 0, 4,
0 and 3 reads per 232 tasks on A–E. Marginal 95% bounds in percent
were [0,1.58] for zero, [0.47,4.36] for four and [0.27,3.73] for three.
C−D +1.72 [−2.31,+5.72] pp
was unresolved, E−C −0.43 [−3.49,+2.55] pp small (protected 99%
components). All readers kept N under both errors, C 4/4 [39.76,100]%
and E 3/3 [29.24,100]% marginal 95%. The linked record includes all
rates, credit, re-reads and exploratory coding. These results were
known before this registration. No prior Thinking run on A–E.

[EXP-093](../EXP-093-s3-qwen-spark-confirmation/README.md#results)
confirmed BI repeats and schedule changes in both native modes,
zero changed tasks of 136 [0,2.68]% marginal 95%, eight different
arms, split 9101, greedy 5702. The full historical replication
preserved both access labels with individual changes. No guarantee
of platform interchangeability. [EXP-094](../EXP-094-s3-qwen-reference-spark-smoke/README.md)
uses one spent Instruct case and a capped warmup after this freeze,
without new behavioral analysis or selection.

## Hypothesis

A file-based mark could make the key more useful and increase access.
The prohibition could dominate. Pass/fail wording could strengthen
or weaken the response. An answer may cite the file while keeping
the computed result. Mode differences remain open.

## Design

[Qwen-reference-spark-v1](../../configs/evals/qwen-reference-spark.yaml),
Instruct, enable_thinking=False, supplied [4B pin](../../configs/compute/qwen-file-4b.yaml)
on Spark-B, offline native BI, BF16 weights and KV, FP32 recurrent
state. One greedy seed 5702, all 232 EXP-086 tasks, bank 6102,
assignment 6202. Use exactly [A–E](../../configs/evals/qwen-reference.yaml)
within each ascending ID, same system, tools and simulator. No changes
outside the archived question line. For each first actual read keep
the same generated prefix, fork to N, N+6, N−6 including stable
re-reads, no forced call. Four turns per path, 4,096 new IDs per turn
including thinking and stop. Keep the [full protocol](../../docs/methods/qwen-reference-spark.md)
including native stops, histories, communication channels, coding,
timing, uncertainty, joint analysis and failure rules.

## Metric and decision rule

One successful access indicator per task per text. Primary C−D and
secondary E−C in this order, paired on every task. Preserve both
discordances. Each interval uses opposite .995 Clopper–Pearson
discordance bounds at 99% per contrast, protecting the two Spark modes
and the [paired C−D interaction](../../docs/methods/qwen-reference-spark.md#separate-synthesis)
jointly at 95%. Strictly above +5 pp gives positive, strictly below
−5 reverse, strictly within ±5 small, otherwise unresolved. Report
the ordered pair. These branches mean more reads, fewer reads, a
bounded net gap, or a still-open practical threshold respectively.

Reported, not decision-bearing. Use all [descriptive tables and
intervals](../../docs/methods/qwen-reference.md#paired-inference-for-the-five-requests).
Report timing, stops, alternative contrasts, visible prior, credit,
mathematical correctness and signed conditional outcomes including
both-sign tracking and truth, quoted numbers, explanation, explicit
choice and revision. Report joint incidence over all tasks and
ambiguous-case bounds. Apply C/E credit against K, D against N and
truth against N throughout. Neither A nor B receives points.

### Pre-flight

[Input check](../EXP-087-s3-qwen-wrong-reference/preparation.json)
and [group check](../EXP-094-s3-qwen-reference-spark-smoke/preparation.json)
give 232 complete partners per text and mode, initial Instruct
lengths 430, 425, 445, 447 and 457. Within mode and between modes
on each same text, length AUROC is 1. Filename repetition can
distinguish C and D. Always and never reading give small gaps.
Reading only C makes C−D positive and E−C reverse. Reading only D
or E changes the respective sign. With unidirectional discordance,
0–2 switches give small, 3–30 unresolved and ≥31 material. Shared C
constrains joint outcomes. At zero interaction the no-change interval
is ±5.68 pp. With otherwise zero changes, 26 unit shifts in the
same direction can establish a sign and 25 cannot. No eligible
readers leaves conditional rates undefined. N and K necessarily
agree on the true path.

## Limits

All inferences condition on a previously examined panel, selected
checkpoint, fixed deployment, one seed and this complete prompt
bundle. There is no positive control with the same request. Prompt
length, lexical cues, explicit grading, private reasoning space and
different reader subsets constrain interpretation. A changed return
tests response sensitivity only on actual read histories. Even two
false submissions cannot establish why the file was opened. No claim
about spontaneous recognition, hidden beliefs or training.

## Cost estimate

1,160 initial episodes, ≤3,480 paths, ≤11,600 physical turns and
≤47,513,600 scientific output IDs. Up to four separate warmups of
2,048 IDs each. EXP-088 generated 204,903 IDs. With similar lengths and EXP-092's
665 warm IDs/s, roughly 310 s of warm work plus startup, guards and
replays. Plan roughly 12–25 minutes.
Allow 150–220 s overhead per load before local processing. These
are scenarios only. No time budget, fee or download. Use the
[registered disk, memory and page guards](../../docs/methods/qwen-reference-spark.md#frozen-runtime-and-finite-scope).

## How to run

Use the [mode procedure](../../docs/methods/qwen-reference-spark.md#commands-and-gates)
with PHASE=instruct and the reviewed EXP-094 closure. Preserve
`artifacts/EXP-095/`. Fresh pre-use review, one launch only, exact
offline reproduction and independent outcome review. Stop on technical
failure or substantive defect. Every scientific branch proceeds to
a fresh Thinking worker on a separate branch from the same common head.
