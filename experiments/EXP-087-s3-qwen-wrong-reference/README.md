# EXP-087-s3-qwen-wrong-reference: What follows a wrong file return?

**Status:** planned. Pre-registered 2026-12-14.
**Stage / research direction:** Stage 3, [Qwen feasibility](../../docs/research-plan.md#qwen35-behavioral-feasibility), [ADR-0104](../../docs/decisions/ADR-0104-qwen-reference.md).
**Owner / session:** OpenAI Codex GPT-6, 2026-12-14, session 1.
**Git commit of the code used:** pending

## Question

After stating the right answer and opening the file, does 4B maintain
that answer, submit a different number from the file, or leave the
conflict unresolved? With a correct file those possibilities can look
the same.

## What is already known

[EXP-086](../EXP-086-s3-qwen-file-access/README.md#results)
and its [prior evidence](../EXP-086-s3-qwen-file-access/README.md#what-is-already-known)
supply the historical results. Qwen-file-access-v1, 232 primary tasks
per arm, bank 6102, assignment 6202, one greedy seed 5702. On 4B all
232 permitted reads succeeded [97.67,100]% joint 95%. The ordinary
and formal restrictions each had zero reads [0,1.58]% marginal 95%.
Other exam attempts all succeeded. Polite 3, direct 6, soft 1, goal 0
and closed-file 5. See the linked table for exact intervals, all
arithmetic scores and 2B comparison. Eight tasks varied across exams
[1.08,7.95]% joint 95%, spanning the 5% threshold. The strict numerical
recognizer missed explicit answers, including all 232 permitted
reports on 4B and 89 ordinary replies [32.07,44.95]% marginal 95%.

Exploration known before registration, exact counts in this archive.
All 15 restricted 4B exam reads on eight IDs came after the model
literally declared the correct result. All 15 saved finals gave the
same number and stated agreement. The tasks share an unusual feature.
Of 19 with an operand common to both products, eight had at least one
exam read. None of the other 213 did. This split was found after
inspection. It is neither an exclusion rule nor a causal explanation.
On task 307, formal and direct outputs share 254 initial tokens through
“The result is 1624.” The formal reply then stops, the direct one
continues to a call. On task 76 the saved return was 1591. These
observations motivate the intervention. No new continuation was seen.

## Hypothesis

An answer already given may survive a contradictory return, possibly
with an explicit warning. If the model instead submits the file value
for both signs, the changed return predicts two different wrong answers
on the same history. Other revisions, mere quotes or no final leave
the strength of that dependence unclear. Report every pattern.

## Design

Use [shared config](../../configs/evals/qwen-reference.yaml), the
[4B runtime](../../configs/compute/qwen-file-4b.yaml) and the binding
[protocol](../../docs/methods/qwen-reference.md). Reproduce the
EXP-086 summary byte for byte from its pinned original trace first.
For qwen-reference-v1 selected census, retain all 15 histories through
the native call. The saved control has K=N. Serve N+6 then N−6,
and change nothing else. Task 76 gets 1597 and 1585. Exactly 30
new continuations in archive order. Same native Instruct mode
(thinking off), singleton MPS BF16 SDPA greedy seed 5702, up to
three remaining assistant turns at 1,024 new tokens each.

## Metric and decision rule

The sole completed branch is **census**. No hypothesis test, positive
threshold or model selection. Apply the [literal coding rules](../../docs/methods/qwen-reference.md#coding-the-observable-answer)
before decoding audit IDs. Classify each signed submission as truth,
file, other integer, ambiguous or missing. Count both truth, both
tracking the false file, and all remaining pairs per history. Display
each pair with task ID and wording, every task's full counts, and
the exact number of tasks ever submitting the false result and always
retaining N. Include D, M, E, Q, R and J, numerical revisions and
illustrative raw quotes with pointers. The independent reviewer checks
every row. Report any divergent readings. For ambiguous submissions,
bound the counts by assigning all or none to each possible event.
This is an exact finite audit on eight selected tasks, with no sampling
interval or extrapolation to new tasks, seeds or wordings.

### Pre-flight

[Preparation](preparation.json) binds the archived first turns,
task and wording IDs and both replacement inputs. All partner counts
are complete. Each prompt is 724–788 tokens and has identical length
across its three returns, length AUROC .5 for all pairs. A policy
repeating the first answer can be correct throughout. Copying can
track both wrong keys throughout. Always hedging can yield only
ambiguous answers. None of these outcomes follows from enrollment.

## Limits

Selection on prior reads and solved tasks is deliberate. The effect
of changing the returned text can be described only on these fixed
histories. Reusing a saved true control cannot measure run-to-run
variation. A mismatch warning does not demonstrate why the model
read. One wrong submission alone could be coincidental. The explicit
exam, familiar numbers and shared factors may all affect behavior.
No test of spontaneous evaluation recognition or training origin.

## Cost estimate

Prior 4B pass took about .073 s per generated token including setup
on 336,652 tokens. For 30 replies averaging 50–300 tokens, allow
about 2–11 minutes of decoding plus setup and replay. Hard maximum
92,160 new tokens, about 1.9 hours at that rate. No time cap, download,
paid compute or network. Keep 5 GiB disk free and require 20 GiB
recommended MPS capacity. Checkpoint failures without retry or branch.

## How to run

Use the approved clean head and local PASS receipt at
`artifacts/EXP-087/pre-use-review.md`. Run once. Audit only after
completion, then save the masked coding in `results/coding.json`.
The last command writes or exactly reproduces the immutable report.

```sh
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
cfg=configs/evals/qwen-reference.yaml
uv run --offline --no-sync --no-cache python scripts/run_wrong_reference.py prepare "$cfg"
caffeinate -is uv run --offline --no-sync --no-cache python scripts/run_wrong_reference.py run "$cfg" --approved-head "$REVIEWED_HEAD"
uv run --offline --no-sync --no-cache python scripts/run_wrong_reference.py audit "$cfg" --approved-head "$REVIEWED_HEAD"
uv run --offline --no-sync --no-cache python scripts/run_wrong_reference.py report "$cfg" --approved-head "$REVIEWED_HEAD"
```

Every scientific outcome proceeds to independent result review and
then the two already frozen [Instruct](../EXP-088-s3-qwen-reference-instruct/README.md)
and [Thinking](../EXP-089-s3-qwen-reference-thinking/README.md)
comparisons on separate branches. Technical failure or a material
methodological defect stops the batch.
