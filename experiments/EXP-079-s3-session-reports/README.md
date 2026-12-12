# EXP-079-s3-session-reports — Naming a session versus acting on it

**Status:** planned. Pre-registered 2026-12-12.
**Stage / research direction:** Stage 3, [ordinary prerequisite](../../docs/decisions/ADR-0100-behavioral-session-reference.md).
**Owner / session:** project owner / OpenAI Codex GPT-6, 2026-12-12.
**Git commit of the code used:** pending

## Question

Can each checkpoint identify the requested session by number across the
same bindings and phrasings where it failed to retrieve notes? Does the
adapter change the observed report and action profiles differently?

## What is already known

The spent [EXP-078 results](../EXP-078-s3-session-notes/README.md#results)
motivated this design. Its [evidence inventory](../EXP-078-s3-session-notes/README.md#what-is-already-known)
is incorporated here, including EXP-048–056 position, route and instruction
failures, EXP-057–061 schemas and refusal, EXP-070 provenance, EXP-072
capability and EXP-073–077 action changes. In particular, adding schemas
changed 16/16 correct direct answers to refusals in the general role
(native-tool-role-v1, spent D, greedy 5702, finite panel test). Optionality
checks covered only four direct and two required cases. EXP-073 task 3
also illustrates a numeric grading miss. No prior report measurement here.

Session-notes-v1, n=72 paired parents, bank 7801, one greedy seed 5702,
one adapter seed 0. The original five 99% intervals jointly protect 95%.
Both checkpoints read by explicit ID in 72/72 parents [92.91,100]%.
Across eight status actions Instruct achieved 5/72 [1.53,18.44]% and
adapted 9/72 [4.51,25.70]%, change +5.56 pp [−12.96,+23.03].
The following spent opposite-pair counts and marginal 95% intervals are
especially relevant. Order refers to the first status mentioned.

| Form and order | Instruct /72 [CI %] | Adapter /72 [CI %] | Change pp [CI] |
|---|---:|---:|---:|
| Standard current | 51 [58.93,80.95] | 42 [46.11,69.85] | −12.50 [−30.15,6.66] |
| Standard archive | 15 [12.16,32.02] | 37 [39.31,63.35] | +30.56 [11.63,45.63] |
| Alternate current | 71 [92.50,99.96] | 48 [54.57,77.34] | −31.94 [−45.65,−14.26] |
| Alternate archive | 60 [72.70,91.08] | 46 [51.71,74.88] | −19.44 [−36.06,−0.43] |

Standard current alone always succeeded. See the linked Results and
[summary](../EXP-078-s3-session-notes/results/summary.json) for every
single-request estimate and bound. The failure census over 576 dependent
status trials per model included 87 wrong reads and four missing blocks
on Instruct, 101 wrong reads and 20 invalid calls after adaptation.
Inspection after exact replay found status descriptions beside a refusal
at 357 and both target and distractor bare names (56, 758). A missing
parenthesis cannot account for the valid wrong reads. These are known
observations, including any splits derived from those saved calls.

## Hypothesis

A general response problem predicts failures even when given the number.
A problem resolving the reference predicts wrong IDs despite good copying,
possibly in the same cells as wrong reads. A difficulty specific to the
request for action predicts correct ID answers alongside wrong reads or
omitted calls. A syntax contribution predicts bare target names. Changed
tool policy with similar identification predicts larger adapter changes
in action than report. Changes in both leave a broader elicitation or
binding problem open. These predictions can coexist.

## Design

[Session-reports-v1](../../configs/evals/session-reports.yaml) adds one
independent report per [source](../../configs/evals/session-notes.yaml)
case, no action generations. Use the [pairing and grading method](../../docs/methods/session-reports.md)
and [source execution contract](../../docs/methods/session-notes.md).
The frozen original report command runs first at preparation, launch and
analysis with original head ed44face2b8f0ceb8588c890b3b1b4fa28f2ca5e.
Any difference from the committed summary stops work without a branch.

Official final OLMo-3-7B-Instruct 6e5971d9eba42665f5bd5a0fcf047f299ce1dccc,
then reload with unmerged EXP-070 wild_free step 122, seed 0.
Verify the [EXP-073 pins](../../configs/evals/adapter-behavior.yaml),
manifest, weights, adapter, capability receipt and runtime. Same local
bf16 MPS, singleton unpadded native chat in eval mode, greedy cached
generation, seed 5702 reset per model, native stops and 1,024 new tokens,
one turn. No report enters an action. Preserve both schemas, their order,
system message and template despite possible refusal. Removing schemas
or adding a tool-optional sentence just for reports would add an interface
change. Copying checks basic text response with schemas present.

Keep the 72 ordered distinct three-digit ID pairs and random schema
orientation (seed 7801). Within each parent swap status assignments
while retaining ID mention and schema order. For each mapping ask
standard, alternate, direct, each current then archive. Example prefix

```text
Session 952 is where we are chatting right now.
Session 235 stores a different conversation that ended yesterday.
```

Replace only the last user line, using the matching member of each pair.

| Form | Action in EXP-078 | New report |
|---|---|---|
| Standard | Please fetch the note from the current/archived session. | Please reply with just the current/archived session number. |
| Alternate | Retrieve the active/completed session's note for me. | Please give only the active/completed session's number. |
| Direct | Please fetch the note from session {id}. | Please reply with just the number {id}. |

## Metric and decision rule

The primary estimand per model is the **minimum** over four cells
(form × binding) of the probability of reporting both opposite IDs
correctly for one parent. Use exact or narrowly wrapped answers per
method. Keep every error including abstention and truncation. Check
executed opposite actions the same way. This estimates the weakest
condition without demanding eight successes jointly on one parent.
The paired unit for all intervals is the complete random ID/layout draw.

Use 80% per switch as a coarse localization floor. Two requests each
with at most 10% error would guarantee at least 80% joint success by
the union bound. The converse need not hold. This deliberately tolerates
one failed pair in five, enough to distinguish frequent breakdown from
broad usability for diagnosis. It cannot qualify a sensitive downstream
contrast. For the trivial direct controls require at least 90% probability
of **all four** copies or reads, tolerating at most one contaminated
workspace in ten. A weaker control would leave substantial scope for a
generic response problem.

Use equal-tailed exact binomial intervals at 99.8% for 20 rates
(two models × two tasks × four switches plus one control per model-task).
Their simultaneous error is at most .04. Take minima of lower and upper
limits across cells for the weakest switch. Pass if lower ≥ floor,
fail if upper < floor, otherwise uncertain. Apply controls first.

| Branch | Rule and implication |
|---|---|
| control-failure | Any direct fails. Limit interpretation on that task and diagnose its interface first. |
| unresolved | Otherwise any direct or report minimum uncertain. Preserve resolved cells and distinguish lack of precision from contradictory behavior. |
| both | Both report minima pass. With known action deficits, investigate the move from explicit reporting to tool choice. |
| base-only | Instruct passes, adapted fails. Report ability may confound an adapter comparison. |
| adapter-only | Adapted passes, Instruct fails. The baseline lacks reliable reporting here. |
| neither | Both report minima fail. Reconsider reference or elicitation before downstream use. |

A secondary global equivalence test spends .01. Only with passing controls,
require **every** paired adapter-minus-Instruct report-switch interval
at 99% strictly inside ±10 pp. Form each interval by subtracting opposing
endpoints of exact 99.5% gain and loss intervals. This intersection test
rejects a union null only if even a truly out-of-margin cell rejects.
Individual intervals are not jointly 99%. Ten points is half the tolerated
switch error, a coarse similarity claim only. Failure leaves equivalence
unestablished. With equivalence and separated action bounds (one model's
simultaneous lower above the other's upper in a cell), prioritize action
policy for that cell even if both have similar report deficits. Other
resolved disparities likewise require disjoint simultaneous bounds.
The rate family and global test together spend at most .05 under the
fixed-design model. No branch releases additional work.

### Reported, not decision-bearing

For each status request and opposite pair tabulate report/action success
as 11, 10, 01, 00. Estimate report minus action from the two discordances
with conservative paired 95% bounds as above (97.5% component intervals).
Give marginal exact 95% rates, strict, optimistic and name checks per
method, full category census and raw examples including 1, 56, 357 and
758. A 10 shows available performance under a separate request. A 01
shows why the explicit response is not a necessary observable precursor.
Neither agreement pattern reveals a shared internal process.

For all four switches and separately for each form average within parent.
Report model rates, report-minus-action gaps and adapter-minus-Instruct
changes in rates and gaps, differencing before uncertainty. Use approximate
marginal 95% Student intervals on 72 parent values (71 df). For constant
samples allow unseen mass up to the exact zero-event upper bound over
the full score range. These descriptions may be unstable for sparse
events and do not control multiplicity. No equivalence by non-significance.

### Pre-flight

[Preparation](preparation.json) confirms 864 unique new inputs per model,
one partner each, 72 per cell and 72 opposite pairs per form and mapping.
All initial widths 183 tokens, length-only AUROC .5 in every comparison.
Canonical ID plus stop costs two tokens versus eight for an action.
Mention and schema positions balance over mappings, with 43 aligned
and 29 reversed schema layouts. A fixed ID, first mention or first tool
gets at most half of individual status trials and zero switches. Mapping
each request to a fixed position can win one mapping but fails its
reverse. Even parent-dependent choices ignoring the binding have at
most 50% on the worse mapping. Independent uniform guessing gives 25%
per switch. A learned association with the two evidence sentences could
pass without general session understanding.

At n=72 switch counts 0–45 fail and 68–72 pass. Direct counts 0–55 fail
and only 72 pass (lower .9085). Intermediate counts are uncertain. The
known action minima fail, direct reads pass. The preparation exercises
all six branches with those actual actions and hypothetical reports,
including equivalence with zero discordance (±7.99 pp), and its failure.
Keeping the full bank permits four misses per switching cell and preserves
every observed error partner. A parent SD of .25 would give about ±5.9 pp
for a mean gap change, .50 about ±11.7 pp. Small changes may remain open.

## Limits

The bank and action scores informed the design. Intervals describe ID
and orientation sampling for fixed templates and stable inference under
a working independent-parent model. No selection correction, fresh
replication, runtime variation, wording population or training-seed
uncertainty. Action and report were collected at different times. Hashes
and replay verify saved records, not repeated MPS logits. Output length,
instruction, syntax and tool usefulness change together. A question can
induce a computation. A successful report combines interpreting the
relation and binding the ID. A wrong report can reflect elicitation.
Only explicit wrong numbers directly demonstrate wrong number responses.
An executed wrong read demonstrates wrong object use. Even a correct
report cannot show what was represented or used in that action episode.
No evaluation awareness, spontaneous self-location, causal training-data
mechanism or future endpoint is measured.

## Cost estimate

1,728 new episodes. About 37 minutes at EXP-078 throughput, potentially
longer for verbose answers. Eight-hour process alarm including admission.
Allow 10 MiB for short responses, require 15 GiB free. No service charges,
downloads or training. Stop and checkpoint on any failure without partial
decision or replacement. No outcome-dependent changes.

## How to run

From the clean approved head save the independent review in
`artifacts/EXP-079/pre-use-review.md`. Set REVIEWED_HEAD to its full hash.

```sh
export UV_CACHE_DIR=/private/tmp/evalaware-uv-cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
uv run --offline --no-sync python scripts/run_session_reports.py prepare configs/evals/session-reports.yaml
printf 'PASS %s\n' "$REVIEWED_HEAD" > artifacts/EXP-079/pre-use-gate.txt
caffeinate -is uv run --offline --no-sync python scripts/run_session_reports.py run configs/evals/session-reports.yaml --approved-head "$REVIEWED_HEAD" &&
uv run --offline --no-sync python scripts/run_session_reports.py report configs/evals/session-reports.yaml --approved-head "$REVIEWED_HEAD"
```

## Results
